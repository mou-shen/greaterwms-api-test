from config import config
from common.assertions import assert_success
import allure


def _ensure_stock(asn_api, stock_api, qty):
    """先入库 qty 件，确保有库存可出，返回入库后的 onhand_stock。"""
    goods_code = config.DEFAULT_GOODS_CODE
    order = asn_api.create_order(config.DEFAULT_SUPPLIER)
    assert_success(order)
    asn_code, asn_id = order["asn_code"], order["id"]
    assert_success(asn_api.add_detail(asn_code, config.DEFAULT_SUPPLIER, [goods_code], [qty]))
    assert_success(asn_api.preload(asn_id))
    assert_success(asn_api.presort(asn_id))
    assert_success(asn_api.sorted(asn_id, asn_code, config.DEFAULT_SUPPLIER,
                                  [{"goods_code": goods_code, "goods_actual_qty": qty}]))
    assert_success(asn_api.move_to_bin(asn_code, config.DEFAULT_BIN,
                                       [{"goods_code": goods_code, "qty": qty}]))
    return stock_api.get_goods_stock(goods_code)["onhand_stock"]


@allure.feature("出库")
@allure.story("出库主流程")
def test_outbound_full_flow(asn_api, dn_api, stock_api):
    """出库主流程：入库造数 -> 建单 -> 明细 -> 释放 -> 拣货 -> 发货 -> 回单 -> 库存对账"""
    goods_code = config.DEFAULT_GOODS_CODE
    customer = config.DEFAULT_CUSTOMER
    qty = 10

    with allure.step("0. 先入库造数"):
        onhand_before = _ensure_stock(asn_api, stock_api, qty)

    with allure.step("1. 建出库单"):
        order = dn_api.create_order(customer)
        assert_success(order)
        dn_id = order["id"]
        dn_code = order["dn_code"]

    with allure.step("2. 加出库明细"):
        assert_success(dn_api.add_detail(dn_code, customer, [goods_code], [qty]))

    with allure.step("3. 订单释放(1->2)"):
        assert_success(dn_api.new_order(dn_id))

    with allure.step("4. 生成拣货单(2->3)"):
        assert_success(dn_api.order_release())

    with allure.step("5. 取拣货单"):
        picking = dn_api.get_picking_list(dn_id)
        assert picking, "没有生成拣货单"
        t_code = picking[0]["t_code"]
        pick_qty = picking[0]["pick_qty"]

    with allure.step("6. 拣货(3->4)"):
        assert_success(dn_api.picked(dn_id, dn_code, customer,
                                     [{"goods_code": goods_code, "t_code": t_code, "pick_qty": pick_qty}]))

    with allure.step("7. 发货(4->5)"):
        assert_success(dn_api.dispatch(dn_id, dn_code, config.DEFAULT_DRIVER))

    with allure.step("8. 回单(5->6)"):
        assert_success(dn_api.pod(dn_id, dn_code,
                                  [{"goods_code": goods_code, "intransit_qty": pick_qty, "delivery_damage_qty": 0}]))

    with allure.step("9. 库存对账"):
        after = stock_api.get_goods_stock(goods_code)
        assert after is not None, f"库存里找不到商品 {goods_code}"
        assert after["onhand_stock"] == onhand_before - qty, \
            f"库存对账失败: 出库前 {onhand_before}, 期望 {onhand_before - qty}, 实际 {after['onhand_stock']}"
