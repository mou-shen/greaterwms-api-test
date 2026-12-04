from config import config
from common.assertions import assert_failure
import allure


@allure.feature("业务异常")
@allure.story("供应商不存在")
def test_asn_detail_bad_supplier(asn_api):
    """入库明细：供应商不存在 -> 失败"""
    order = asn_api.create_order(config.DEFAULT_SUPPLIER)
    body = asn_api.add_detail(order["asn_code"], "NO_SUCH_SUPPLIER",
                              [config.DEFAULT_GOODS_CODE], [10])
    assert_failure(body)


@allure.feature("业务异常")
@allure.story("单号不存在")
def test_asn_detail_bad_asn_code(asn_api):
    """入库明细：入库单号不存在 -> 失败"""
    body = asn_api.add_detail("ASN_NOT_EXIST", config.DEFAULT_SUPPLIER,
                              [config.DEFAULT_GOODS_CODE], [10])
    assert_failure(body)


@allure.feature("业务异常")
@allure.story("重复预到货")
def test_asn_double_preload(asn_api):
    """入库：重复预到货（状态机乱序）-> 失败"""
    order = asn_api.create_order(config.DEFAULT_SUPPLIER)
    asn_api.add_detail(order["asn_code"], config.DEFAULT_SUPPLIER,
                       [config.DEFAULT_GOODS_CODE], [10])
    asn_api.preload(order["id"])           # 1 -> 2 成功
    body = asn_api.preload(order["id"])    # 已是 2，再预到货应失败
    assert_failure(body)


@allure.feature("业务异常")
@allure.story("无明细释放")
def test_dn_neworder_without_detail(dn_api):
    """出库：无明细直接释放 -> 失败"""
    order = dn_api.create_order(config.DEFAULT_CUSTOMER)
    body = dn_api.new_order(order["id"])
    assert_failure(body)


@allure.feature("业务异常")
@allure.story("客户不存在")
def test_dn_detail_bad_customer(dn_api):
    """出库明细：客户不存在 -> 失败"""
    order = dn_api.create_order(config.DEFAULT_CUSTOMER)
    body = dn_api.add_detail(order["dn_code"], "NO_SUCH_CUSTOMER",
                             [config.DEFAULT_GOODS_CODE], [10])
    assert_failure(body)
