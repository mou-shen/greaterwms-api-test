import pytest
import allure


# CSV 导出接口：断言 200 + text/csv
FILE_ENDPOINTS = [
    "/asn/filelist/", "/asn/filedetail/",
    "/dn/filelist/", "/dn/filedetail/",
    "/stock/filelist/", "/stock/filebinlist/",
    "/cyclecount/filecyclecountday/", "/cyclecount/filecyclecountall/", "/cyclecount/manualfilecyclecount/",
    "/supplier/file/", "/customer/file/", "/capital/file/", "/driver/file/", "/staff/file/",
    "/binset/file/", "/binsize/file/", "/goods/file/", "/payment/freightfile/",
]


@pytest.mark.parametrize("path", FILE_ENDPOINTS)
@allure.feature("文件导出")
@allure.story("CSV导出")
def test_file_export(client, path):
    resp = client.request("GET", path)
    assert resp.status_code == 200, f"{path} 返回 {resp.status_code}: {resp.text[:200]}"
    assert "text/csv" in resp.headers.get("Content-Type", ""), f"{path} 不是 CSV: {resp.headers.get('Content-Type')}"

