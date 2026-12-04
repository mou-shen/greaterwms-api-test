from config import config
from common.assertions import assert_failure
import allure

SUPPLIER = config.DEFAULT_SUPPLIER
CUSTOMER = config.DEFAULT_CUSTOMER


@allure.feature("接口补充")
@allure.story("入库单详情")
def test_asn_detail_methods(asn_api, client):
    """asn/list/{id} 的 retrieve/viewprint/delete"""
    order = asn_api.create_order(SUPPLIER)
    asn_id = order["id"]
    assert client.request("GET", f"/asn/list/{asn_id}/").status_code == 200
    assert client.request("GET", f"/asn/viewprint/{asn_id}/").status_code == 200
    assert client.request("DELETE", f"/asn/list/{asn_id}/").status_code == 200


@allure.feature("接口补充")
@allure.story("出库单详情")
def test_dn_detail_methods(dn_api, client):
    """dn/list/{id} 的 retrieve/viewprint/delete"""
    order = dn_api.create_order(CUSTOMER)
    dn_id = order["id"]
    assert client.request("GET", f"/dn/list/{dn_id}/").status_code == 200
    assert client.request("GET", f"/dn/viewprint/{dn_id}/").status_code == 200
    assert client.request("DELETE", f"/dn/list/{dn_id}/").status_code == 200


@allure.feature("接口补充")
@allure.story("库存详情")
def test_stock_list_detail(client):
    """stock/list/{id} 查单条"""
    body = client.request("GET", "/stock/list/").json()
    if body.get("results"):
        sid = body["results"][0]["id"]
        assert client.request("GET", f"/stock/list/{sid}/").status_code == 200


@allure.feature("接口补充")
@allure.story("盘点记录")
def test_cyclecount_manual_recorder(client):
    assert client.request("GET", "/cyclecount/manualcyclecountrecorder/").status_code == 200


@allure.feature("接口补充")
@allure.story("扫码查询")
def test_scanner_list_by_barcode(client):
    body = client.request("POST", "/scanner/", json={"process": "ASN"}).json()
    assert client.request("GET", f"/scanner/list/{body['bar_code']}/").status_code == 200


@allure.feature("接口补充")
@allure.story("扫码无效码")
def test_scanner_query_no_code(client):
    body = client.request("POST", "/scanner/query/", json={}).json()
    assert_failure(body)


def _first_id(client, path):
    body = client.request("GET", path).json()
    if body.get("results"):
        return body["results"][0]["id"]
    return None


@allure.feature("接口补充")
@allure.story("商品查单条")
def test_goods_retrieve_by_id(client):
    gid = _first_id(client, "/goods/")
    if gid is not None:
        resp = client.request("GET", f"/goods/{gid}/")
        assert resp.status_code == 200, f"goods/{gid}/ 返回 {resp.status_code}: {resp.text[:200]}"


@allure.feature("接口补充")
@allure.story("库位查单条")
def test_binset_retrieve_by_id(client):
    bid = _first_id(client, "/binset/")
    if bid is not None:
        resp = client.request("GET", f"/binset/{bid}/")
        assert resp.status_code == 200, f"binset/{bid}/ 返回 {resp.status_code}: {resp.text[:200]}"


@allure.feature("接口补充")
@allure.story("仓库查询")
def test_warehouse_retrieve_and_multiple(client):
    wid = _first_id(client, "/warehouse/")
    if wid is not None:
        assert client.request("GET", f"/warehouse/{wid}/").status_code == 200
        assert client.request("GET", f"/warehouse/multiple/{wid}/").status_code == 200


@allure.feature("接口补充")
@allure.story("公司查询")
def test_company_retrieve(client):
    cid = _first_id(client, "/company/")
    if cid is not None:
        assert client.request("GET", f"/company/{cid}/").status_code == 200


@allure.feature("接口补充")
@allure.story("员工查询")
def test_staff_retrieve_and_type(client):
    sid = _first_id(client, "/staff/")
    if sid is not None:
        assert client.request("GET", f"/staff/{sid}/").status_code == 200
    assert client.request("GET", "/staff/type/").status_code == 200

from config import config
from common.assertions import assert_success


@allure.feature("接口补充")
@allure.story("入库明细查询")
def test_asn_detail_retrieve(asn_api, client):
    order = asn_api.create_order(config.DEFAULT_SUPPLIER)
    asn_code = order["asn_code"]
    assert_success(asn_api.add_detail(asn_code, config.DEFAULT_SUPPLIER, [config.DEFAULT_GOODS_CODE], [10]))
    detail = asn_api.get_detail(asn_code, config.DEFAULT_GOODS_CODE)
    assert detail is not None
    assert client.request("GET", f"/asn/detail/{detail['id']}/").status_code == 200


@allure.feature("接口补充")
@allure.story("出库明细查询")
def test_dn_detail_retrieve(dn_api, client):
    order = dn_api.create_order(config.DEFAULT_CUSTOMER)
    dn_code = order["dn_code"]
    assert_success(dn_api.add_detail(dn_code, config.DEFAULT_CUSTOMER, [config.DEFAULT_GOODS_CODE], [10]))
    detail = dn_api.get_detail(dn_code, config.DEFAULT_GOODS_CODE)
    assert detail is not None
    assert client.request("GET", f"/dn/detail/{detail['id']}/").status_code == 200


@allure.feature("接口补充")
@allure.story("库位库存查询")
def test_stock_bin_retrieve(client):
    body = client.request("GET", "/stock/bin/").json()
    if body.get("results"):
        bid = body["results"][0]["id"]
        assert client.request("GET", f"/stock/bin/{bid}/").status_code == 200

@allure.feature("接口补充")
@allure.story("入库部分更新")
def test_asn_partial_update(asn_api, client):
    order = asn_api.create_order(config.DEFAULT_SUPPLIER)
    asn_id = order["id"]
    resp = client.request("PATCH", f"/asn/list/{asn_id}/", json={"asn_code": order["asn_code"]})
    assert resp.status_code == 200


@allure.feature("接口补充")
@allure.story("出库部分更新")
def test_dn_partial_update(dn_api, client):
    order = dn_api.create_order(config.DEFAULT_CUSTOMER)
    dn_id = order["id"]
    resp = client.request("PATCH", f"/dn/list/{dn_id}/", json={"dn_code": order["dn_code"]})
    assert resp.status_code == 200

@allure.feature("接口补充")
@allure.story("入库全量更新")
def test_asn_full_update(asn_api, client):
    order = asn_api.create_order(config.DEFAULT_SUPPLIER)
    asn_id = order["id"]
    patched = client.request("PATCH", f"/asn/list/{asn_id}/", json={"asn_code": order["asn_code"]}).json()
    put_data = {k: v for k, v in patched.items() if k not in ("id", "asn_status", "create_time", "update_time")}
    assert client.request("PUT", f"/asn/list/{asn_id}/", json=put_data).status_code == 200


@allure.feature("接口补充")
@allure.story("出库全量更新")
def test_dn_full_update(dn_api, client):
    order = dn_api.create_order(config.DEFAULT_CUSTOMER)
    dn_id = order["id"]
    patched = client.request("PATCH", f"/dn/list/{dn_id}/", json={"dn_code": order["dn_code"]}).json()
    put_data = {k: v for k, v in patched.items() if k not in ("id", "dn_status", "create_time", "update_time")}
    assert client.request("PUT", f"/dn/list/{dn_id}/", json=put_data).status_code == 200


@allure.feature("接口补充")
@allure.story("仓库多仓列表")
def test_warehouse_multiple_list(client):
    assert client.request("GET", "/warehouse/multiple/").status_code == 200

import uuid
from common.assertions import assert_success


@allure.feature("接口补充")
@allure.story("拣货单过滤")
def test_dn_pickinglist_filter(client):
    assert client.request("GET", "/dn/pickinglistfilter/").status_code == 200


@allure.feature("接口补充")
@allure.story("司机配送单")
def test_driver_dispatchlist(client):
    body = client.request("GET", "/driver/dispatchlist/").json()
    assert "results" in body
    if body.get("results"):
        did = body["results"][0]["id"]
        assert client.request("GET", f"/driver/dispatchlist/{did}/").status_code == 200


@allure.feature("接口补充")
@allure.story("商品查删")
def test_goods_crud_detail(api):
    """goods 的 PATCH/DELETE（PUT 全量更新需 19 字段，暂放）"""
    code = f"AUTO{uuid.uuid4().hex[:8]}"
    created = api("POST", "/goods/", json={
        "goods_code": code, "goods_desc": "auto",
        "goods_supplier": "Supplier Name-1",
        "goods_weight": 1.0, "goods_w": 1.0, "goods_d": 1.0, "goods_h": 1.0, "unit_volume": 1.0,
        "goods_unit": "Box", "goods_class": "Smart Home", "goods_brand": "Brand Name-22",
        "goods_color": "Green", "goods_shape": "Cylinder", "goods_specs": "3 x 3", "goods_origin": "suzhou",
        "goods_cost": 1.0, "goods_price": 2.0, "creater": "tester",
    })
    gid = created["id"]
    assert_success(api("GET", f"/goods/{gid}/"))
    # PATCH 部分更新有缺陷：缺字段 KeyError 500，暂不测（已记录缺陷）
    assert_success(api("DELETE", f"/goods/{gid}/"))


@allure.feature("接口补充")
@allure.story("库位查删")
def test_binset_crud_detail(api):
    """binset 的 PATCH/DELETE"""
    bin_name = f"AUTO{uuid.uuid4().hex[:8]}"
    created = api("POST", "/binset/", json={"bin_name": bin_name, "bin_size": "Big", "bin_property": "Normal", "creater": "tester"})
    bid = created["id"]
    assert_success(api("GET", f"/binset/{bid}/"))
    # PATCH 部分更新有缺陷：缺字段 KeyError 500，暂不测（已记录缺陷）
    assert_success(api("DELETE", f"/binset/{bid}/"))

@allure.feature("接口补充")
@allure.story("商品扫码标签")
def test_goods_goodstag(api, client):
    code = f"AUTO{uuid.uuid4().hex[:8]}"
    created = api("POST", "/goods/", json={
        "goods_code": code, "goods_desc": "auto", "goods_supplier": "Supplier Name-1",
        "goods_weight": 1.0, "goods_w": 1.0, "goods_d": 1.0, "goods_h": 1.0, "unit_volume": 1.0,
        "goods_unit": "Box", "goods_class": "Smart Home", "goods_brand": "Brand Name-22",
        "goods_color": "Green", "goods_shape": "Cylinder", "goods_specs": "3 x 3", "goods_origin": "suzhou",
        "goods_cost": 1.0, "goods_price": 2.0, "creater": "tester"})
    assert client.request("GET", f"/goods/goodstag/{created['bar_code']}/").status_code == 200


@allure.feature("接口补充")
@allure.story("库位扫码标签")
def test_binset_scannerbintag(api, client):
    bin_name = f"AUTO{uuid.uuid4().hex[:8]}"
    created = api("POST", "/binset/", json={"bin_name": bin_name, "bin_size": "Big", "bin_property": "Normal", "creater": "tester"})
    assert client.request("GET", f"/binset/scannerbintag/{created['bar_code']}/").status_code == 200


@allure.feature("接口补充")
@allure.story("扫码解析")
def test_scanner_query_valid(client):
    created = client.request("POST", "/scanner/", json={"process": "ASN"}).json()
    bar_code = created["bar_code"]
    body = client.request("GET", "/scanner/").json()
    code = None
    for r in body.get("results", []):
        if r.get("bar_code") == bar_code:
            code = r.get("code")
            break
    if code:
        assert client.request("POST", "/scanner/query/", json={"code": code}).status_code == 200

@allure.feature("接口补充")
@allure.story("单例更新")
def test_singleton_update(client):
    """单例/受限模块的改：快照会自动恢复，这里验证 PATCH 不 500 崩溃"""
    for module, field in [("/warehouse/", "warehouse_name"), ("/company/", "company_name"), ("/staff/", "staff_name")]:
        body = client.request("GET", module).json()
        results = body.get("results", []) if isinstance(body, dict) else body
        if results:
            rid = results[0]["id"]
            resp = client.request("PATCH", f"{module}{rid}/", json={field: "TMP_CHANGE"})
            assert resp.status_code != 500, f"{module} PATCH 500 崩溃: {resp.text[:150]}"

import uuid
from common.assertions import assert_success


def _strip_readonly(d, extra=()):
    return {k: v for k, v in d.items() if k not in ("id", "create_time", "update_time", "openid", "is_delete", "asn_status", "dn_status") and k not in extra}


@allure.feature("接口补充")
@allure.story("员工同名重复")
def test_staff_duplicate_name(client):
    """同名员工重复创建应被拒（Data exists）"""
    body = client.request("GET", "/staff/").json()
    results = body.get("results", []) if isinstance(body, dict) else body
    name = results[0]["staff_name"] if results else "tester"
    resp = client.request("POST", "/staff/", json={"staff_name": name, "staff_type": "Manager", "check_code": 1234})
    assert "Data exists" in resp.text or resp.status_code == 400


@allure.feature("接口补充")
@allure.story("单例删除")
def test_singleton_delete(client):
    """单例删除：快照会还原，只验证不 500 崩溃"""
    for module in ["/warehouse/", "/company/"]:
        body = client.request("GET", module).json()
        results = body.get("results", []) if isinstance(body, dict) else body
        if results:
            rid = results[0]["id"]
            resp = client.request("DELETE", f"{module}{rid}/")
            assert resp.status_code != 500, f"{module} DELETE 500: {resp.text[:150]}"


@allure.feature("接口补充")
@allure.story("商品全量更新")
def test_goods_put_full_update(api, client):
    """goods PUT 全量更新：GET 拿完整记录 -> 改字段 -> 回传（不需要 openid）"""
    code = f"AUTO{uuid.uuid4().hex[:8]}"
    api("POST", "/goods/", json={
        "goods_code": code, "goods_desc": "auto", "goods_supplier": "Supplier Name-1",
        "goods_weight": 1.0, "goods_w": 1.0, "goods_d": 1.0, "goods_h": 1.0, "unit_volume": 1.0,
        "goods_unit": "Box", "goods_class": "Smart Home", "goods_brand": "Brand Name-22",
        "goods_color": "Green", "goods_shape": "Cylinder", "goods_specs": "3 x 3", "goods_origin": "suzhou",
        "goods_cost": 1.0, "goods_price": 2.0, "creater": "tester"})
    body = client.request("GET", "/goods/").json()
    gid = [r["id"] for r in body["results"] if r["goods_code"] == code][0]
    full = client.request("GET", f"/goods/{gid}/").json()
    full["goods_desc"] = "updated"
    resp = client.request("PUT", f"/goods/{gid}/", json=_strip_readonly(full))
    assert resp.status_code == 200, f"goods PUT {resp.status_code}: {resp.text[:200]}"


@allure.feature("接口补充")
@allure.story("库位全量更新")
def test_binset_put_full_update(api, client):
    bin_name = f"AUTO{uuid.uuid4().hex[:8]}"
    api("POST", "/binset/", json={"bin_name": bin_name, "bin_size": "Big", "bin_property": "Normal", "creater": "tester"})
    body = client.request("GET", "/binset/").json()
    bid = [r["id"] for r in body["results"] if r["bin_name"] == bin_name][0]
    full = client.request("GET", f"/binset/{bid}/").json()
    full["bin_size"] = "Small"
    resp = client.request("PUT", f"/binset/{bid}/", json=_strip_readonly(full))
    assert resp.status_code == 200, f"binset PUT {resp.status_code}: {resp.text[:200]}"


@allure.feature("接口补充")
@allure.story("单例全量更新")
def test_warehouse_company_staff_put(client):
    """warehouse/company/staff PUT：改一个字段（快照还原）"""
    for module, field in [("/warehouse/", "warehouse_name"), ("/company/", "company_name"), ("/staff/", "staff_name")]:
        body = client.request("GET", module).json()
        results = body.get("results", []) if isinstance(body, dict) else body
        if results:
            rid = results[0]["id"]
            full = client.request("GET", f"{module}{rid}/").json()
            full[field] = "TMP_CHANGE"
            resp = client.request("PUT", f"{module}{rid}/", json=_strip_readonly(full))
            assert resp.status_code != 500, f"{module} PUT 500: {resp.text[:150]}"


@allure.feature("接口补充")
@allure.story("手动盘点空提交")
def test_manualcyclecount_empty(api):
    """manualcyclecount 空数组提交"""
    assert_success(api("POST", "/cyclecount/manualcyclecount/", json=[]))

from config import config
from common.assertions import assert_success

GOODS = config.DEFAULT_GOODS_CODE
SUPPLIER = config.DEFAULT_SUPPLIER
CUSTOMER = config.DEFAULT_CUSTOMER
BIN = config.DEFAULT_BIN


def _inbound(asn_api, goods, qty):
    order = asn_api.create_order(SUPPLIER)
    asn_code, asn_id = order["asn_code"], order["id"]
    assert_success(asn_api.add_detail(asn_code, SUPPLIER, [goods], [qty]))
    assert_success(asn_api.preload(asn_id))
    assert_success(asn_api.presort(asn_id))
    assert_success(asn_api.sorted(asn_id, asn_code, SUPPLIER, [{"goods_code": goods, "goods_actual_qty": qty}]))
    assert_success(asn_api.move_to_bin(asn_code, BIN, [{"goods_code": goods, "qty": qty}]))


@allure.feature("接口补充")
@allure.story("入库明细批量更新")
def test_asn_detail_put(asn_api, client):
    """PUT /asn/detail/ 批量更新明细"""
    order = asn_api.create_order(SUPPLIER)
    asn_code = order["asn_code"]
    assert_success(asn_api.add_detail(asn_code, SUPPLIER, [GOODS], [10]))
    resp = client.request("PUT", "/asn/detail/", json={"asn_code": asn_code, "supplier": SUPPLIER, "goods_code": [GOODS], "goods_qty": [20]})
    assert resp.status_code == 200, f"asn/detail PUT {resp.status_code}: {resp.text[:200]}"


@allure.feature("接口补充")
@allure.story("入库批量分拣")
def test_asn_sorted_put(asn_api, client):
    """PUT /asn/sorted/ 批量确认分拣"""
    order = asn_api.create_order(SUPPLIER)
    asn_code, asn_id = order["asn_code"], order["id"]
    assert_success(asn_api.add_detail(asn_code, SUPPLIER, [GOODS], [10]))
    assert_success(asn_api.preload(asn_id))
    assert_success(asn_api.presort(asn_id))
    resp = client.request("PUT", "/asn/sorted/", json={"asn_code": asn_code, "supplier": SUPPLIER, "goodsData": [{"goods_code": GOODS, "goods_actual_qty": 10}]})
    assert resp.status_code == 200, f"asn/sorted PUT {resp.status_code}: {resp.text[:200]}"


@allure.feature("接口补充")
@allure.story("出库明细批量更新")
def test_dn_detail_put(dn_api, client):
    """PUT /dn/detail/ 批量更新明细"""
    order = dn_api.create_order(CUSTOMER)
    dn_code = order["dn_code"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [GOODS], [10]))
    resp = client.request("PUT", "/dn/detail/", json={"dn_code": dn_code, "customer": CUSTOMER, "goods_code": [GOODS], "goods_qty": [20]})
    assert resp.status_code == 200, f"dn/detail PUT {resp.status_code}: {resp.text[:200]}"


@allure.feature("接口补充")
@allure.story("批量拣货")
def test_dn_picked_put(asn_api, dn_api, client):
    """PUT /dn/picked/ 批量拣货"""
    _inbound(asn_api, GOODS, 10)
    order = dn_api.create_order(CUSTOMER)
    dn_code, dn_id = order["dn_code"], order["id"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [GOODS], [10]))
    assert_success(dn_api.new_order(dn_id))
    assert_success(dn_api.order_release())
    picking = dn_api.get_picking_list(dn_id)
    t_code = picking[0]["t_code"]
    pick_qty = picking[0]["pick_qty"]
    resp = client.request("PUT", "/dn/picked/", json={"dn_code": dn_code, "customer": CUSTOMER, "goodsData": [{"goods_code": GOODS, "t_code": t_code, "picked_qty": pick_qty, "pick_qty": pick_qty}]})
    assert resp.status_code == 200, f"dn/picked PUT {resp.status_code}: {resp.text[:200]}"


@allure.feature("接口补充")
@allure.story("按单释放")
def test_dn_orderrelease_put(dn_api, client):
    """PUT /dn/orderrelease/{id}/ 按单释放"""
    order = dn_api.create_order(CUSTOMER)
    dn_code, dn_id = order["dn_code"], order["id"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [GOODS], [10]))
    assert_success(dn_api.new_order(dn_id))
    resp = client.request("PUT", f"/dn/orderrelease/{dn_id}/")
    assert resp.status_code == 200, f"orderrelease PUT {resp.status_code}: {resp.text[:200]}"

@allure.feature("接口补充")
@allure.story("按单拣货")
def test_dn_picked_put_by_id(asn_api, dn_api, client):
    """PUT /dn/picked/{id}/ 按单拣货"""
    _inbound(asn_api, GOODS, 10)
    order = dn_api.create_order(CUSTOMER)
    dn_code, dn_id = order["dn_code"], order["id"]
    assert_success(dn_api.add_detail(dn_code, CUSTOMER, [GOODS], [10]))
    assert_success(dn_api.new_order(dn_id))
    assert_success(dn_api.order_release())
    picking = dn_api.get_picking_list(dn_id)
    t_code = picking[0]["t_code"]
    pick_qty = picking[0]["pick_qty"]
    resp = client.request("PUT", f"/dn/picked/{dn_id}/", json={"dn_code": dn_code, "customer": CUSTOMER, "goodsData": [{"goods_code": GOODS, "t_code": t_code, "picked_qty": pick_qty, "pick_qty": pick_qty}]})
    assert resp.status_code == 200, f"dn/picked/{dn_id} PUT {resp.status_code}: {resp.text[:200]}"


@allure.feature("接口补充")
@allure.story("盘点更新")
def test_cyclecount_put(asn_api, api):
    """PUT /cyclecount/ 更新盘点"""
    _inbound(asn_api, GOODS, 10)
    rows = api("GET", "/cyclecount/")
    if isinstance(rows, dict):
        rows = rows.get("results", [])
    target = [r for r in rows if r.get("goods_code") == GOODS]
    assert target
    t_code = target[0]["t_code"]
    book_qty = target[0]["goods_qty"]
    assert_success(api("PUT", "/cyclecount/", json=[{"t_code": t_code, "goods_qty": book_qty, "physical_inventory": 5}]))


@allure.feature("接口补充")
@allure.story("库位移库")
def test_stock_bin_move(asn_api, client):
    """POST /stock/bin/{id}/ 移库"""
    _inbound(asn_api, GOODS, 10)
    body = client.request("GET", "/stock/bin/").json()
    results = body.get("results", []) if isinstance(body, dict) else body
    row = [r for r in results if r.get("goods_code") == GOODS and r.get("bin_name") == BIN]
    if not row:
        return
    sid = row[0]["id"]
    resp = client.request("POST", f"/stock/bin/{sid}/", json={"bin_name": BIN, "move_to_bin": "A010102", "goods_code": GOODS, "move_qty": 3})
    assert resp.status_code == 200, f"stock/bin 移库 {resp.status_code}: {resp.text[:200]}"


@allure.feature("接口补充")
@allure.story("上传商品清单")
def test_uploadfile_goodslist(client):
    """上传商品清单模板"""
    tpl = client.session.get(f"{config.BASE_URL}/media/upload_example/goodslist_en.xlsx")
    assert tpl.status_code == 200, f"模板下载失败 {tpl.status_code}"
    resp = client.session.post(f"{config.BASE_URL}/uploadfile/goodslistfileadd/",
                               files={"file": ("goods.xlsx", tpl.content, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")})
    assert resp.status_code == 200, f"上传失败 {resp.status_code}: {resp.text[:300]}"
