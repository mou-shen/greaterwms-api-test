import time
import uuid
import pytest
from config import config
from common.assertions import assert_success
import allure

SUPPLIER = config.DEFAULT_SUPPLIER
CUSTOMER = config.DEFAULT_CUSTOMER
BIN = config.DEFAULT_BIN

def _create_goods(api, code):
    assert_success(api("POST", "/goods/", json={
        "goods_code": code, "goods_desc": "auto",
        "goods_supplier": "Supplier Name-1",
        "goods_weight": 1.0, "goods_w": 1.0, "goods_d": 1.0, "goods_h": 1.0, "unit_volume": 1.0,
        "goods_unit": "Box", "goods_class": "Smart Home", "goods_brand": "Brand Name-22",
        "goods_color": "Green", "goods_shape": "Cylinder", "goods_specs": "3 x 3", "goods_origin": "suzhou",
        "goods_cost": 1.0, "goods_price": 2.0, "creater": "tester",
    }))

@pytest.fixture
def goods_code(api):
    code = f"AUTO{uuid.uuid4().hex[:10]}"
    _create_goods(api, code)
    return code

def _do_full_inbound(asn_api, goods, qty):
    order = asn_api.create_order(SUPPLIER)
    assert_success(order)
    asn_id, asn_code = order["id"], order["asn_code"]
    assert_success(asn_api.add_detail(asn_code, SUPPLIER, [goods], [qty]))
    assert_success(asn_api.preload(asn_id))
    assert_success(asn_api.presort(asn_id))
    assert_success(asn_api.sorted(asn_id, asn_code, SUPPLIER, [{"goods_code": goods, "goods_actual_qty": qty}]))
    assert_success(asn_api.move_to_bin(asn_code, BIN, [{"goods_code": goods, "qty": qty}]))

def _do_full_outbound(dn_api, goods, qty):
    order = dn_api.create_order(CUSTOMER)
    assert_success(order)
    dn_id, dn_code = order["id"], order["dn_code"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [goods], [qty]))
    assert_success(dn_api.new_order(dn_id))
    assert_success(dn_api.order_release())
    picking = dn_api.get_picking_list(dn_id)
    assert picking
    assert_success(dn_api.picked(dn_id, dn_code, CUSTOMER,
                                 [{"goods_code": goods, "t_code": picking[0]["t_code"], "pick_qty": qty}]))
    assert_success(dn_api.dispatch(dn_id, dn_code, config.DEFAULT_DRIVER))
    assert_success(dn_api.pod(dn_id, dn_code, [{"goods_code": goods, "intransit_qty": qty, "delivery_damage_qty": 0}]))

@allure.feature("对账")
@allure.story("全链路对账")
def test_full_cycle_reconciliation(asn_api, dn_api, stock_api, goods_code):
    """全链路对账：入库10 -> 出库10 -> 库存无残留（15字段归零，行被删）"""
    _do_full_inbound(asn_api, goods_code, 10)
    assert stock_api.get_goods_stock(goods_code) is not None
    _do_full_outbound(dn_api, goods_code, 10)
    after = stock_api.get_goods_stock(goods_code)
    assert after is None, f"全链路对账失败：库存有残留 {after}"

@allure.feature("对账")
@allure.story("流水对账")
def test_qtyrecorder_reconciliation(api, asn_api, dn_api, goods_code):
    """流水对账：qtyrecorder 入库正数+出库负数的净额 = 库存变化(0)"""
    _do_full_inbound(asn_api, goods_code, 10)
    _do_full_outbound(dn_api, goods_code, 10)
    body = api("GET", f"/cyclecount/qtyrecorviewset/?goods_code={goods_code}")
    total = sum(r["goods_qty"] for r in body.get("results", []))
    assert total == 0, f"流水对账失败：qtyrecorder 净额 {total}"


@allure.feature("对账")
@allure.story("盘点闭环")
def test_cyclecount_flow(asn_api, api, goods_code):
    """盘点闭环：入库 -> 拿 t_code/账面 -> 实盘 8 -> difference = -2"""
    _do_full_inbound(asn_api, goods_code, 10)
    rows = api("GET", "/cyclecount/")
    if isinstance(rows, dict):
        rows = rows.get("results", [])
    target = [r for r in rows if r.get("goods_code") == goods_code]
    assert target, "cyclecount 里没有该商品的行"
    row = target[0]
    t_code = row["t_code"]
    book_qty = row["goods_qty"]
    assert_success(api("POST", "/cyclecount/",
                       json=[{"t_code": t_code, "goods_qty": book_qty, "physical_inventory": 8}]))
    # 盘点后行进入已完成状态(status=1)，从 /cyclecount/ 消失，用 recorder 查全部
    rows2 = api("GET", "/cyclecount/cyclecountrecorder/")
    if isinstance(rows2, dict):
        rows2 = rows2.get("results", [])
    row2 = [r for r in rows2 if r.get("t_code") == t_code]
    assert row2, "recorder 里没找到该 t_code"
    assert row2[0]["difference"] == 8 - book_qty
