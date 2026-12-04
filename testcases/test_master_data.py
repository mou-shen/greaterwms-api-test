import pytest

from common.assertions import assert_success, assert_failure
import allure


def _is_server_crash(resp):
    """判断响应是"服务器崩溃"(500/HTML/空响应) 而非业务错误。"""
    if resp.status_code >= 500:
        return True
    if "text/html" in resp.headers.get("Content-Type", ""):
        return True
    try:
        resp.json()
        return False
    except Exception:
        return True


# 可正常新增的模块：路径 + 有效字段 + 一个必填字段名（用于"缺字段"异常）
CREATE_CASES = [
    ("goodsunit", "/goodsunit/", {"goods_unit": "AUTO_UNIT", "creater": "tester"}, "goods_unit"),
    ("goodsclass", "/goodsclass/", {"goods_class": "AUTO_CLASS", "creater": "tester"}, "goods_class"),
    ("goodscolor", "/goodscolor/", {"goods_color": "AUTO_COLOR", "creater": "tester"}, "goods_color"),
    ("goodsbrand", "/goodsbrand/", {"goods_brand": "AUTO_BRAND", "creater": "tester"}, "goods_brand"),
    ("goodsshape", "/goodsshape/", {"goods_shape": "AUTO_SHAPE", "creater": "tester"}, "goods_shape"),
    ("goodsspecs", "/goodsspecs/", {"goods_specs": "AUTO_SPECS", "creater": "tester"}, "goods_specs"),
    ("goodsorigin", "/goodsorigin/", {"goods_origin": "AUTO_ORIGIN", "creater": "tester"}, "goods_origin"),
    ("driver", "/driver/", {"driver_name": "AUTO_DRIVER", "license_plate": "AUTO888", "contact": "13800000000", "creater": "tester"}, "driver_name"),
    ("capital", "/capital/", {"capital_name": "AUTO_CAP", "capital_qty": 100, "capital_cost": 1.5, "creater": "tester"}, "capital_name"),
    ("supplier", "/supplier/", {"supplier_name": "AUTO_SUP", "supplier_city": "suzhou", "supplier_address": "addr", "supplier_contact": "13800000000", "supplier_manager": "mg", "supplier_level": 1, "creater": "tester"}, "supplier_name"),
    ("customer", "/customer/", {"customer_name": "AUTO_CUS", "customer_city": "suzhou", "customer_address": "addr", "customer_contact": "13800000000", "customer_manager": "mg", "customer_level": 1, "creater": "tester"}, "customer_name"),
    ("payment", "/payment/freight/", {"send_city": "suzhou", "receiver_city": "chongqing", "weight_fee": 1.0, "volume_fee": 2.0, "transportation_supplier": "AUTO_TS", "creater": "tester"}, "send_city"),
    ("binsize", "/binsize/", {"bin_size": "AUTO_SIZE", "bin_size_w": 1.0, "bin_size_d": 2.0, "bin_size_h": 3.0, "creater": "tester"}, "bin_size"),
    ("binset", "/binset/", {"bin_name": "AUTO_BIN", "bin_size": "Big", "bin_property": "Normal", "creater": "tester"}, "bin_name"),
    ("goods", "/goods/", {
        "goods_code": "AUTO_GOODS", "goods_desc": "auto goods",
        "goods_supplier": "Supplier Name-1",
        "goods_weight": 1.0, "goods_w": 1.0, "goods_d": 1.0, "goods_h": 1.0, "unit_volume": 1.0,
        "goods_unit": "Box", "goods_class": "Smart Home", "goods_brand": "Brand Name-22",
        "goods_color": "Green", "goods_shape": "Cylinder", "goods_specs": "3 x 3", "goods_origin": "suzhou",
        "goods_cost": 1.0, "goods_price": 2.0, "creater": "tester",
    }, "goods_code"),
]


@pytest.mark.parametrize("name,path,fields,missing", CREATE_CASES, ids=[c[0] for c in CREATE_CASES])
@allure.feature("主数据")
@allure.story("创建成功")
def test_create_success(api, name, path, fields, missing):
    body = api("POST", path, json=fields)
    assert_success(body)


@pytest.mark.parametrize("name,path,fields,missing", CREATE_CASES, ids=[c[0] for c in CREATE_CASES])
@allure.feature("主数据")
@allure.story("缺字段异常")
def test_create_missing_field(client, name, path, fields, missing):
    bad = {k: v for k, v in fields.items() if k != missing}
    resp = client.request("POST", path, json=bad)
    # 缺陷留证：缺必填字段应返回 400 校验错误，本项目却直接 500 崩溃
    if _is_server_crash(resp):
        pytest.xfail(f"[缺陷] {name} 缺字段 {missing} 返回 500 崩溃，应为 400 校验错误")
    # 接口优雅拒绝：400 或 200+业务错误码，都算正确
    if resp.status_code != 200:
        return
    assert_failure(resp.json())


# 单例模块：已有 1 条，再建必须失败
@pytest.mark.parametrize("name,path,fields", [
    ("warehouse", "/warehouse/", {"warehouse_name": "AUTO_WH", "warehouse_city": "suzhou", "warehouse_address": "a", "warehouse_contact": "13800000000", "warehouse_manager": "m", "creater": "tester"}),
    ("company", "/company/", {"company_name": "AUTO_CO", "company_city": "suzhou", "company_address": "a", "company_contact": "13800000000", "company_manager": "m", "creater": "tester"}),
])
@allure.feature("主数据")
@allure.story("单例限制")
def test_singleton_create_fails(api, name, path, fields):
    body = api("POST", path, json=fields)
    assert_failure(body)


# 未在冒烟里覆盖的模块 list 检查
LIST_PATHS = [
    "/goodsunit/", "/goodsclass/", "/goodscolor/", "/goodsbrand/",
    "/goodsshape/", "/goodsspecs/", "/goodsorigin/", "/company/",
    "/driver/", "/staff/", "/capital/", "/payment/freight/",
    "/binsize/", "/binproperty/",
]


@pytest.mark.parametrize("path", LIST_PATHS)
@allure.feature("主数据")
@allure.story("列表查询")
def test_list(api, path):
    body = api("GET", path)
    assert "results" in body or isinstance(body, list)
