import uuid
import pytest
from common.assertions import assert_success
import allure

# 13 个标准 CRUD 模块：路径 + 字段模板 + 用于唯一化的名字字段
CASES = [
    ("supplier", "/supplier/", {"supplier_city": "suzhou", "supplier_address": "a", "supplier_contact": "13800000000", "supplier_manager": "m", "supplier_level": 1, "creater": "tester"}, "supplier_name"),
    ("customer", "/customer/", {"customer_city": "suzhou", "customer_address": "a", "customer_contact": "13800000000", "customer_manager": "m", "customer_level": 1, "creater": "tester"}, "customer_name"),
    ("driver", "/driver/", {"license_plate": "888888", "contact": "13800000000", "creater": "tester"}, "driver_name"),
    ("capital", "/capital/", {"capital_qty": 100, "capital_cost": 1.5, "creater": "tester"}, "capital_name"),
    ("binsize", "/binsize/", {"bin_size_w": 1.0, "bin_size_d": 2.0, "bin_size_h": 3.0, "creater": "tester"}, "bin_size"),
    ("goodsunit", "/goodsunit/", {"creater": "tester"}, "goods_unit"),
    ("goodsclass", "/goodsclass/", {"creater": "tester"}, "goods_class"),
    ("goodscolor", "/goodscolor/", {"creater": "tester"}, "goods_color"),
    ("goodsbrand", "/goodsbrand/", {"creater": "tester"}, "goods_brand"),
    ("goodsshape", "/goodsshape/", {"creater": "tester"}, "goods_shape"),
    ("goodsspecs", "/goodsspecs/", {"creater": "tester"}, "goods_specs"),
    ("goodsorigin", "/goodsorigin/", {"creater": "tester"}, "goods_origin"),
    ("payment", "/payment/freight/", {"send_city": "suzhou", "receiver_city": "chongqing", "weight_fee": 1.0, "volume_fee": 2.0, "creater": "tester"}, "transportation_supplier"),
]


@pytest.mark.parametrize("name,path,fields,name_field", CASES, ids=[c[0] for c in CASES])
@allure.feature("主数据CRUD")
@allure.story("完整CRUD")
def test_crud_full_cycle(api, name, path, fields, name_field):
    """完整 CRUD：create -> retrieve -> update -> partial_update -> delete"""
    u = uuid.uuid4().hex[:8]
    data = dict(fields)
    data[name_field] = f"AUTO_{u}"
    # 1. create
    created = api("POST", path, json=data)
    assert_success(created)
    rid = created["id"]
    # 2. retrieve（查单条）
    assert_success(api("GET", f"{path}{rid}/"))
    # 3. update（全量改，用新值；goodsorigin 的 update 有缺陷：保存原值会误报 Data exists）
    updated = dict(data)
    updated[name_field] = f"{data[name_field]}_upd"
    assert_success(api("PUT", f"{path}{rid}/", json=updated))
    # 4. partial_update（部分改）
    assert_success(api("PATCH", f"{path}{rid}/", json={name_field: data[name_field]}))
    # 5. delete（删）
    resp = api("DELETE", f"{path}{rid}/")
    assert_success(resp)

