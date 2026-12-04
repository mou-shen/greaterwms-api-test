import uuid
import requests
import allure
import pytest

from config import config
from common.assertions import assert_success

GOODS = config.DEFAULT_GOODS_CODE
CUSTOMER = config.DEFAULT_CUSTOMER
SUPPLIER = config.DEFAULT_SUPPLIER


# ============ A. 未覆盖接口的异常 ============

@allure.feature("接口补充")
@allure.story("商品部分更新缺字段")
def test_patch_goods_missing_field(client, api):
    """PATCH /goods/{id} 缺字段 -> 已知 KeyError 500 缺陷"""
    gid = api("GET", "/goods/").get("results", [])[0]["id"]
    resp = client.request("PATCH", f"/goods/{gid}/", json={"goods_desc": "tmp_patch"})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] PATCH /goods/{id} 缺字段 500(KeyError)，应为 400")


@allure.feature("接口补充")
@allure.story("库位部分更新缺字段")
def test_patch_binset_missing_field(client, api):
    bid = api("GET", "/binset/").get("results", [])[0]["id"]
    resp = client.request("PATCH", f"/binset/{bid}/", json={"bin_size": "Small"})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] PATCH /binset/{id} 缺字段 500(KeyError)，应为 400")


@allure.feature("接口补充")
@allure.story("仓库全量更新空body")
def test_put_warehouse_missing_field(client):
    wid = client.request("GET", "/warehouse/").json().get("results", [])[0]["id"]
    resp = client.request("PUT", f"/warehouse/{wid}/", json={})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] PUT /warehouse/{id} 空body 500(KeyError)，应为 400")


@allure.feature("接口补充")
@allure.story("公司全量更新空body")
def test_put_company_missing_field(client):
    cid = client.request("GET", "/company/").json().get("results", [])[0]["id"]
    resp = client.request("PUT", f"/company/{cid}/", json={})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] PUT /company/{id} 空body 500，应为 400")
    assert resp.status_code != 500


@allure.feature("接口补充")
@allure.story("出库明细删除")
def test_delete_dn_detail(client, dn_api):
    order = dn_api.create_order(CUSTOMER)
    dn_code = order["dn_code"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [GOODS], [5]))
    detail = client.request("GET", "/dn/detail/").json()
    rows = detail.get("results", []) if isinstance(detail, dict) else detail
    target = [r for r in rows if r.get("dn_code") == dn_code]
    if not target:
        pytest.skip("没查到明细")
    resp = client.request("DELETE", f"/dn/detail/{target[0]['id']}/")
    assert resp.status_code == 200


@allure.feature("接口补充")
@allure.story("员工删除")
def test_delete_staff(client):
    name = f"AUTO{uuid.uuid4().hex[:8]}"
    created = client.request("POST", "/staff/", json={"staff_name": name, "staff_type": "Manager", "check_code": 1234})
    if "Data exists" in created.text:
        pytest.skip("同名冲突")
    assert created.status_code == 200
    resp = client.request("DELETE", f"/staff/{created.json()['id']}/")
    assert resp.status_code == 200


# ============ B. 安全 / 格式 ============

@allure.feature("接口补充")
@allure.story("伪造token")
def test_forged_token():
    r = requests.get(f"{config.BASE_URL}/goods/", headers={"token": "forged_token_123", "Operator": "1"}, timeout=10)
    assert not (r.status_code == 200 and "results" in r.text), f"伪造 token 返回了数据: {r.text[:120]}"


@allure.feature("接口补充")
@allure.story("数字字段传字符串")
def test_goods_param_type_error(client):
    code = f"AUTO{uuid.uuid4().hex[:8]}"
    resp = client.request("POST", "/goods/", json={
        "goods_code": code, "goods_desc": "auto", "goods_supplier": "Supplier Name-1",
        "goods_weight": "abc", "goods_w": "abc", "goods_d": "abc", "goods_h": "abc", "unit_volume": "abc",
        "goods_unit": "Box", "goods_class": "Smart Home", "goods_brand": "Brand Name-22",
        "goods_color": "Green", "goods_shape": "Cylinder", "goods_specs": "3 x 3", "goods_origin": "suzhou",
        "goods_cost": "abc", "goods_price": "abc", "creater": "tester"})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] goods 数字字段传字符串 500(ValueError)，应为 400")


# ============ C. 边界值 ============

@allure.feature("接口补充")
@allure.story("入库明细零数量")
def test_asn_detail_zero_qty(asn_api, client):
    order = asn_api.create_order(SUPPLIER)
    resp = client.request("POST", "/asn/detail/", json={"asn_code": order["asn_code"], "supplier": SUPPLIER, "goods_code": [GOODS], "goods_qty": [0]})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] 入库明细数量 0 返回 500")
    assert resp.status_code != 500


@allure.feature("接口补充")
@allure.story("入库明细负数量")
def test_asn_detail_negative_qty(asn_api, client):
    order = asn_api.create_order(SUPPLIER)
    resp = client.request("POST", "/asn/detail/", json={"asn_code": order["asn_code"], "supplier": SUPPLIER, "goods_code": [GOODS], "goods_qty": [-5]})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] 入库明细负数 500")
    assert resp.status_code != 500


@allure.feature("接口补充")
@allure.story("出库明细零数量")
def test_dn_detail_zero_qty(dn_api, client):
    order = dn_api.create_order(CUSTOMER)
    resp = client.request("POST", "/dn/detail/", json={"dn_code": order["dn_code"], "customer": CUSTOMER, "goods_code": [GOODS], "goods_qty": [0]})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] 出库明细数量 0 返回 500")
    assert resp.status_code != 500


# ============ D. 空值 / null ============

@allure.feature("接口补充")
@allure.story("商品null字段")
def test_goods_null_field(client):
    code = f"AUTO{uuid.uuid4().hex[:8]}"
    resp = client.request("POST", "/goods/", json={
        "goods_code": code, "goods_desc": None, "goods_supplier": "Supplier Name-1",
        "goods_weight": 1.0, "goods_w": 1.0, "goods_d": 1.0, "goods_h": 1.0, "unit_volume": 1.0,
        "goods_unit": "Box", "goods_class": "Smart Home", "goods_brand": "Brand Name-22",
        "goods_color": "Green", "goods_shape": "Cylinder", "goods_specs": "3 x 3", "goods_origin": "suzhou",
        "goods_cost": 1.0, "goods_price": 2.0, "creater": "tester"})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] goods 传 null 500，应为 400")
    assert resp.status_code != 500


# ============ E. 分页边界 ============

@allure.feature("接口补充")
@allure.story("分页参数0")
def test_pagination_zero(client):
    resp = client.request("GET", "/goods/?page=0")
    assert resp.status_code != 500, f"page=0 返回 500: {resp.text[:120]}"


@allure.feature("接口补充")
@allure.story("分页超大")
def test_pagination_huge(client):
    resp = client.request("GET", "/goods/?page_size=999999")
    assert resp.status_code != 500, f"page_size 超大 500: {resp.text[:120]}"


# ============ F. SQL 注入 ============

@allure.feature("接口补充")
@allure.story("SQL注入尝试")
def test_sql_injection(client):
    resp = client.request("GET", "/goods/?goods_code='; DROP TABLE goods;--")
    assert resp.status_code != 500, f"SQL 注入 500: {resp.text[:120]}"


# ============ G. 上传边界（非破坏性 fileadd） ============

@allure.feature("接口补充")
@allure.story("上传空文件")
def test_uploadfile_add_empty(client):
    client.session.post(f"{config.BASE_URL}/uploadfile/goodslistfileadd/",
                        files={"file": ("empty.xlsx", b"", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")})
    goods_after = client.request("GET", "/goods/").json()
    assert goods_after.get("results") or goods_after.get("count") is not None, "上传空文件后商品被清空！"


@allure.feature("接口补充")
@allure.story("上传错误格式")
def test_uploadfile_add_wrong_format(client):
    client.session.post(f"{config.BASE_URL}/uploadfile/supplierfileadd/",
                        files={"file": ("bad.txt", b"not a table", "text/plain")})
    supplier_after = client.request("GET", "/supplier/").json()
    assert supplier_after.get("results") or supplier_after.get("count") is not None, "上传错误格式后供应商被清空！"


# ============ H. 移库 / 超库存 / 超长字符串 ============

def _inbound(asn_api, goods, qty):
    order = asn_api.create_order(SUPPLIER)
    asn_code, asn_id = order["asn_code"], order["id"]
    assert_success(asn_api.add_detail(asn_code, SUPPLIER, [goods], [qty]))
    assert_success(asn_api.preload(asn_id))
    assert_success(asn_api.presort(asn_id))
    assert_success(asn_api.sorted(asn_id, asn_code, SUPPLIER, [{"goods_code": goods, "goods_actual_qty": qty}]))
    assert_success(asn_api.move_to_bin(asn_code, config.DEFAULT_BIN, [{"goods_code": goods, "qty": qty}]))


@allure.feature("接口补充")
@allure.story("移库到不存在库位")
def test_stock_bin_move_nonexistent_bin(asn_api, client):
    _inbound(asn_api, GOODS, 10)
    body = client.request("GET", "/stock/bin/").json()
    results = body.get("results", []) if isinstance(body, dict) else body
    row = [r for r in results if r.get("goods_code") == GOODS]
    if not row:
        pytest.skip("库存行不存在")
    resp = client.request("POST", f"/stock/bin/{row[0]['id']}/", json={"bin_name": config.DEFAULT_BIN, "move_to_bin": "NONEXISTENT_BIN", "goods_code": GOODS, "move_qty": 3})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] 移库到不存在库位 500，应为 400")


@allure.feature("接口补充")
@allure.story("出库超库存")
def test_dn_over_stock(asn_api, dn_api, client):
    _inbound(asn_api, GOODS, 5)
    order = dn_api.create_order(CUSTOMER)
    dn_code, dn_id = order["dn_code"], order["id"]
    resp = client.request("POST", "/dn/detail/", json={"dn_code": dn_code, "customer": CUSTOMER, "goods_code": [GOODS], "goods_qty": [100]})
    # 出库 100 但库存只有 5：要么被拒，要么后续释放时报错；关键不 500 崩溃
    assert resp.status_code != 500, f"出库超库存明细 500: {resp.text[:150]}"


@allure.feature("接口补充")
@allure.story("超长字符串")
def test_goods_long_string(client):
    code = f"AUTO{uuid.uuid4().hex[:8]}"
    long_desc = "A" * 10000
    resp = client.request("POST", "/goods/", json={
        "goods_code": code, "goods_desc": long_desc, "goods_supplier": "Supplier Name-1",
        "goods_weight": 1.0, "goods_w": 1.0, "goods_d": 1.0, "goods_h": 1.0, "unit_volume": 1.0,
        "goods_unit": "Box", "goods_class": "Smart Home", "goods_brand": "Brand Name-22",
        "goods_color": "Green", "goods_shape": "Cylinder", "goods_specs": "3 x 3", "goods_origin": "suzhou",
        "goods_cost": 1.0, "goods_price": 2.0, "creater": "tester"})
    if resp.status_code == 500:
        pytest.xfail("[缺陷] goods 超长字符串 500，应为 400")
    assert resp.status_code != 500
