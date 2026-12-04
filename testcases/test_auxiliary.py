import pytest

from common.assertions import assert_success, assert_failure
import allure


def _is_error_body(body):
    """判断 body 是否为错误响应。"""
    if not isinstance(body, dict):
        return False  # list 等数据不算错误
    if body.get("status_code") and body.get("status_code") != 200:
        return True
    if body.get("code") and body.get("code") != "200":
        return True
    if "detail" in body and body.get("detail") != "success":
        return True
    return False


# 盘点 / 扫码 / 看板 等辅助模块的 list 接口
LIST_PATHS = [
    "/cyclecount/cyclecountrecorder/",
    "/cyclecount/manualcyclecount/",
    "/cyclecount/qtyrecorviewset/",
    "/cyclecount/getgoodscyclecount/?goods_code=A00001",
    "/dashboard/receipts/",
    "/dashboard/sales/",
    "/scanner/sanerpicking/",
]


@pytest.mark.parametrize("path", LIST_PATHS)
@allure.feature("辅助模块")
@allure.story("辅助模块列表")
def test_aux_list(api, path):
    body = api("GET", path)
    # 不能只判 isinstance（错误 dict 也会过），要排除错误响应
    assert not _is_error_body(body), f"{path} 返回了错误响应: {body}"


@allure.feature("辅助模块")
@allure.story("扫码创建")
def test_scanner_create(api):
    """扫码：创建扫码记录（process=ASN），返回 bar_code"""
    body = api("POST", "/scanner/", json={"process": "ASN"})
    assert "bar_code" in body


@allure.feature("辅助模块")
@allure.story("扫码缺参数")
def test_scanner_create_no_process(api):
    """扫码：缺 process -> 失败"""
    body = api("POST", "/scanner/", json={})
    assert_failure(body)


@allure.feature("辅助模块")
@allure.story("盘点空提交")
def test_cyclecount_create_empty(api):
    """盘点：空数组提交（无数据可盘，应正常返回）"""
    body = api("POST", "/cyclecount/", json=[])
    assert_success(body)
