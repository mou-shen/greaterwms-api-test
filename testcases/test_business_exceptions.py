import time

import pytest
import allure

from config import config
from common.assertions import assert_success, assert_failure


SUPPLIER = config.DEFAULT_SUPPLIER
CUSTOMER = config.DEFAULT_CUSTOMER
BIN = config.DEFAULT_BIN
DAMAGE_BIN = "B030101"   # 破损库位

_counter = 0


def _create_goods(api, code):
    """建一个独立的新商品（避免被种子数据干扰）。"""
    assert_success(api("POST", "/goods/", json={
        "goods_code": code, "goods_desc": "auto goods",
        "goods_supplier": "Supplier Name-1",
        "goods_weight": 1.0, "goods_w": 1.0, "goods_d": 1.0, "goods_h": 1.0, "unit_volume": 1.0,
        "goods_unit": "Box", "goods_class": "Smart Home", "goods_brand": "Brand Name-22",
        "goods_color": "Green", "goods_shape": "Cylinder", "goods_specs": "3 x 3", "goods_origin": "suzhou",
        "goods_cost": 1.0, "goods_price": 2.0, "creater": "tester",
    }))


@pytest.fixture
def goods_code(api):
    """每个用例一个独立商品编码。"""
    global _counter
    _counter += 1
    code = f"AUTO{int(time.time())}{_counter}"
    _create_goods(api, code)
    return code


def _inbound_to_sorted(asn_api, goods, qty):
    """入库到'已分拣前'(status 3)，返回 (asn_code, asn_id)。"""
    order = asn_api.create_order(SUPPLIER)
    assert_success(order)
    asn_id = order["id"]
    asn_code = order["asn_code"]
    assert_success(asn_api.add_detail(asn_code, SUPPLIER, [goods], [qty]))
    assert_success(asn_api.preload(asn_id))
    assert_success(asn_api.presort(asn_id))
    return asn_code, asn_id


def _do_full_inbound(asn_api, goods, qty, bin_name=BIN):
    """完整入库（含上架），返回 (asn_code, asn_id)。"""
    asn_code, asn_id = _inbound_to_sorted(asn_api, goods, qty)
    assert_success(asn_api.sorted(asn_id, asn_code, SUPPLIER,
                                  [{"goods_code": goods, "goods_actual_qty": qty}]))
    assert_success(asn_api.move_to_bin(asn_code, bin_name, [{"goods_code": goods, "qty": qty}]))
    return asn_code, asn_id


# 1. 入库短少：实际到货 < 订单数量
@allure.feature("业务闭环")
@allure.story("入库短少")
def test_asn_shortage(asn_api, goods_code):
    asn_code, asn_id = _inbound_to_sorted(asn_api, goods_code, 10)
    assert_success(asn_api.sorted(asn_id, asn_code, SUPPLIER,
                                  [{"goods_code": goods_code, "goods_actual_qty": 6}]))
    detail = asn_api.get_detail(asn_code, goods_code)
    assert detail["goods_actual_qty"] == 6
    assert detail["goods_shortage_qty"] == 4   # 10 - 6


# 2. 入库多到货：实际到货 > 订单数量
@allure.feature("业务闭环")
@allure.story("入库多到货")
def test_asn_over_arrival(asn_api, goods_code):
    asn_code, asn_id = _inbound_to_sorted(asn_api, goods_code, 10)
    assert_success(asn_api.sorted(asn_id, asn_code, SUPPLIER,
                                  [{"goods_code": goods_code, "goods_actual_qty": 12}]))
    detail = asn_api.get_detail(asn_code, goods_code)
    assert detail["goods_actual_qty"] == 12
    assert detail["goods_more_qty"] == 2     # 12 - 10


# 3. 欠货自动拆单：出库数量 > 库存
@allure.feature("业务闭环")
@allure.story("欠货拆单")
def test_dn_back_order(asn_api, dn_api, stock_api, goods_code):
    _do_full_inbound(asn_api, goods_code, 5)   # 只入库 5 件
    order = dn_api.create_order(CUSTOMER)
    assert_success(order)
    dn_code, dn_id = order["dn_code"], order["id"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [goods_code], [15]))  # 出 15，超库存
    assert_success(dn_api.new_order(dn_id))
    assert_success(dn_api.order_release())
    stock = stock_api.get_goods_stock(goods_code)
    assert stock["back_order_stock"] == 10    # 15 - 5 欠货


# 4. 分批上架：先上 6 再上 4
@allure.feature("业务闭环")
@allure.story("分批上架")
def test_asn_partial_putaway(asn_api, goods_code):
    asn_code, asn_id = _inbound_to_sorted(asn_api, goods_code, 10)
    assert_success(asn_api.sorted(asn_id, asn_code, SUPPLIER,
                                  [{"goods_code": goods_code, "goods_actual_qty": 10}]))
    assert_success(asn_api.move_to_bin(asn_code, BIN, [{"goods_code": goods_code, "qty": 6}]))
    detail = asn_api.get_detail(asn_code, goods_code)
    assert detail["sorted_qty"] == 6        # 已上架 6
    assert_success(asn_api.move_to_bin(asn_code, BIN, [{"goods_code": goods_code, "qty": 4}]))
    detail = asn_api.get_detail(asn_code, goods_code)
    assert detail["sorted_qty"] == 10       # 累计上架 10


# 5. 少拣退回可售：应拣 10 只拣 6，退 4 件回可售
@allure.feature("业务闭环")
@allure.story("少拣退回")
def test_dn_partial_pick_return(asn_api, dn_api, stock_api, goods_code):
    _do_full_inbound(asn_api, goods_code, 10)
    order = dn_api.create_order(CUSTOMER)
    assert_success(order)
    dn_code, dn_id = order["dn_code"], order["id"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [goods_code], [10]))
    assert_success(dn_api.new_order(dn_id))
    assert_success(dn_api.order_release())
    picking = dn_api.get_picking_list(dn_id)
    assert picking, "没有生成拣货单"
    t_code = picking[0]["t_code"]
    full_pick = picking[0]["pick_qty"]      # 单库位，应拣 = 10

    before = stock_api.get_goods_stock(goods_code)["can_order_stock"]
    assert_success(dn_api.picked(dn_id, dn_code, CUSTOMER,
                                 [{"goods_code": goods_code, "t_code": t_code, "pick_qty": 6}]))
    after = stock_api.get_goods_stock(goods_code)["can_order_stock"]
    assert after == before + (full_pick - 6)  # 退回 4 件可售


# 6. 库位属性分桶：上架到破损库位 -> damage_stock 增加，can_order_stock 不增
@allure.feature("业务闭环")
@allure.story("库位属性分桶")
def test_bin_property_bucketing(asn_api, stock_api, goods_code):
    _do_full_inbound(asn_api, goods_code, 10, bin_name=DAMAGE_BIN)
    stock = stock_api.get_goods_stock(goods_code)
    assert stock["damage_stock"] == 10    # 进了破损库存
    assert stock["can_order_stock"] == 0  # 没进可售库存

# ============ P0 业务闭环 ============

@allure.feature("业务闭环")
@allure.story("欠货补货闭环")
def test_dn_back_order_closure(asn_api, dn_api, stock_api, goods_code):
    """欠货补货闭环：入库5 -> 下单15 -> 欠货10 -> 补货10 -> 重新释放 -> 欠货归零"""
    _do_full_inbound(asn_api, goods_code, 5)
    order = dn_api.create_order(CUSTOMER)
    assert_success(order)
    dn_code, dn_id = order["dn_code"], order["id"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [goods_code], [15]))
    assert_success(dn_api.new_order(dn_id))
    assert_success(dn_api.order_release())
    assert stock_api.get_goods_stock(goods_code)["back_order_stock"] == 10
    _do_full_inbound(asn_api, goods_code, 10)
    assert_success(dn_api.order_release())
    assert stock_api.get_goods_stock(goods_code)["back_order_stock"] == 0

@allure.feature("业务闭环")
@allure.story("上架超量")
def test_movetobin_over_qty(asn_api, goods_code):
    asn_code, asn_id = _inbound_to_sorted(asn_api, goods_code, 10)
    assert_success(asn_api.sorted(asn_id, asn_code, SUPPLIER,
                                  [{"goods_code": goods_code, "goods_actual_qty": 10}]))
    detail = asn_api.get_detail(asn_code, goods_code)
    body = asn_api.move_to_bin_post(detail["id"], asn_code, goods_code, BIN, 11)
    assert_failure(body)

@allure.feature("业务闭环")
@allure.story("上架零数量")
def test_movetobin_zero_qty(asn_api, goods_code):
    asn_code, asn_id = _inbound_to_sorted(asn_api, goods_code, 10)
    assert_success(asn_api.sorted(asn_id, asn_code, SUPPLIER,
                                  [{"goods_code": goods_code, "goods_actual_qty": 10}]))
    detail = asn_api.get_detail(asn_code, goods_code)
    body = asn_api.move_to_bin_post(detail["id"], asn_code, goods_code, BIN, 0)
    assert_failure(body)

@allure.feature("业务闭环")
@allure.story("上架不存在库位")
def test_movetobin_nonexistent_bin(client, asn_api, goods_code):
    asn_code, asn_id = _inbound_to_sorted(asn_api, goods_code, 10)
    assert_success(asn_api.sorted(asn_id, asn_code, SUPPLIER,
                                  [{"goods_code": goods_code, "goods_actual_qty": 10}]))
    resp = client.request("PUT", "/asn/movetobin/", json={
        "asn_code": asn_code, "bin_name": "NO_SUCH_BIN",
        "res_data": [{"goods_code": goods_code, "qty": 10}]})
    if resp.status_code >= 500:
        pytest.xfail("[缺陷] 上架到不存在库位 500 崩溃(NoneType)，应报库位不存在")
    assert_failure(resp.json())

@allure.feature("业务闭环")
@allure.story("签收差异")
def test_dn_pod_discrepancy(asn_api, dn_api, goods_code):
    """签收差异：发货10 -> 实收8 损坏1 -> shortage=2 damage=1"""
    _do_full_inbound(asn_api, goods_code, 10)
    order = dn_api.create_order(CUSTOMER)
    assert_success(order)
    dn_code, dn_id = order["dn_code"], order["id"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [goods_code], [10]))
    assert_success(dn_api.new_order(dn_id))
    assert_success(dn_api.order_release())
    picking = dn_api.get_picking_list(dn_id)
    t_code = picking[0]["t_code"]
    assert_success(dn_api.picked(dn_id, dn_code, CUSTOMER,
                                 [{"goods_code": goods_code, "t_code": t_code, "pick_qty": 10}]))
    assert_success(dn_api.dispatch(dn_id, dn_code, config.DEFAULT_DRIVER))
    assert_success(dn_api.pod(dn_id, dn_code, [{"goods_code": goods_code, "intransit_qty": 8, "delivery_damage_qty": 1}]))
    detail = dn_api.get_detail(dn_code, goods_code)
    assert detail["delivery_shortage_qty"] == 2
    assert detail["delivery_damage_qty"] == 1

def _setup_asn(asn_api, goods, status):
    order = asn_api.create_order(SUPPLIER)
    assert_success(order)
    asn_id = order["id"]
    asn_code = order["asn_code"]
    assert_success(asn_api.add_detail(asn_code, SUPPLIER, [goods], [10]))
    if status >= 2:
        assert_success(asn_api.preload(asn_id))
    if status >= 3:
        assert_success(asn_api.presort(asn_id))
    return asn_code, asn_id

@pytest.mark.parametrize("status,action", [
    (1, "presort"),
    (1, "sorted"),
    (2, "sorted"),
    (2, "preload"),
    (3, "preload"),
])
@allure.feature("业务闭环")
@allure.story("ASN状态机乱序")
def test_asn_status_machine(asn_api, goods_code, status, action):
    asn_code, asn_id = _setup_asn(asn_api, goods_code, status)
    if action == "preload":
        body = asn_api.preload(asn_id)
    elif action == "presort":
        body = asn_api.presort(asn_id)
    else:
        body = asn_api.sorted(asn_id, asn_code, SUPPLIER,
                              [{"goods_code": goods_code, "goods_actual_qty": 10}])
    assert_failure(body)

def _setup_dn(asn_api, dn_api, goods, status):
    _do_full_inbound(asn_api, goods, 10)
    order = dn_api.create_order(CUSTOMER)
    assert_success(order)
    dn_code, dn_id = order["dn_code"], order["id"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [goods], [10]))
    if status >= 2:
        assert_success(dn_api.new_order(dn_id))
    if status >= 3:
        assert_success(dn_api.order_release())
    if status >= 4:
        picking = dn_api.get_picking_list(dn_id)
        assert_success(dn_api.picked(dn_id, dn_code, CUSTOMER,
                                     [{"goods_code": goods, "t_code": picking[0]["t_code"], "pick_qty": 10}]))
    if status >= 5:
        assert_success(dn_api.dispatch(dn_id, dn_code, config.DEFAULT_DRIVER))
    return dn_code, dn_id

@pytest.mark.parametrize("status,action", [
    (2, "new_order"),
    (2, "picked"),
    (3, "dispatch"),
    (4, "pod"),
])
@allure.feature("业务闭环")
@allure.story("DN状态机乱序")
def test_dn_status_machine(asn_api, dn_api, goods_code, status, action):
    dn_code, dn_id = _setup_dn(asn_api, dn_api, goods_code, status)
    if action == "new_order":
        body = dn_api.new_order(dn_id)
    elif action == "picked":
        body = dn_api.picked(dn_id, dn_code, CUSTOMER,
                             [{"goods_code": goods_code, "t_code": "dummy", "pick_qty": 10}])
    elif action == "dispatch":
        body = dn_api.dispatch(dn_id, dn_code, config.DEFAULT_DRIVER)
    else:
        body = dn_api.pod(dn_id, dn_code, [{"goods_code": goods_code, "intransit_qty": 10, "delivery_damage_qty": 0}])
    assert_failure(body)
