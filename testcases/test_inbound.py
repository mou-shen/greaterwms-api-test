from config import config
from common.assertions import assert_success
import allure


@allure.feature("入库")
@allure.story("入库主流程")
def test_inbound_full_flow(asn_api, stock_api):
    """入库主流程：建单 -> 明细 -> 预到货 -> 分拣 -> 确认分拣 -> 上架 -> 库存对账"""
    goods_code = config.DEFAULT_GOODS_CODE
    supplier = config.DEFAULT_SUPPLIER
    qty = 10

    with allure.step("记录入库前库存"):
        before = stock_api.get_goods_stock(goods_code)
        before_onhand = before["onhand_stock"] if before else 0

    with allure.step("1. 建入库单"):
        order = asn_api.create_order(supplier)
        assert_success(order)
        asn_id = order["id"]
        asn_code = order["asn_code"]

    with allure.step("2. 加入库明细"):
        assert_success(asn_api.add_detail(asn_code, supplier, [goods_code], [qty]))

    with allure.step("3. 预到货(1->2)"):
        assert_success(asn_api.preload(asn_id))

    with allure.step("4. 分拣(2->3)"):
        assert_success(asn_api.presort(asn_id))

    with allure.step("5. 确认分拣数量(3->4)"):
        assert_success(asn_api.sorted(asn_id, asn_code, supplier,
                                      [{"goods_code": goods_code, "goods_actual_qty": qty}]))

    with allure.step("6. 上架到库位(4->5)"):
        assert_success(asn_api.move_to_bin(asn_code, config.DEFAULT_BIN,
                                           [{"goods_code": goods_code, "qty": qty}]))

    with allure.step("7. 库存对账"):
        after = stock_api.get_goods_stock(goods_code)
        assert after is not None, f"库存里找不到商品 {goods_code}"
        assert after["onhand_stock"] == before_onhand + qty,             f"库存对账失败: 入库前 {before_onhand}, 期望 {before_onhand+qty}, 实际 {after['onhand_stock']}"
