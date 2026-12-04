import pytest
import allure

MODULES = [
    "/asn/list/", "/dn/list/", "/stock/list/", "/goods/", "/warehouse/",
    "/binset/", "/supplier/", "/customer/", "/cyclecount/", "/scanner/",
]


@pytest.mark.parametrize("path", MODULES)
@allure.feature("冒烟测试")
@allure.story("模块列表冒烟")
def test_module_list_alive(api, path):
    body = api("GET", path)
    assert isinstance(body, (dict, list))
    if isinstance(body, dict):
        assert "results" in body
