from config import config
from common.http_client import HttpClient
import allure


@allure.feature("安全")
@allure.story("越权访问")
def test_unauthorized_access(api, asn_api):
    """越权：第二个账号操作 tester 的单，应被拒绝"""
    # 1. 注册第二个账号
    reg = api("POST", "/register/", json={"name": "attacker1", "password1": "Aa123456", "password2": "Aa123456"})
    assert reg.get("code") == "200", f"注册失败: {reg}"
    attacker_token = reg["data"]["openid"]
    attacker = HttpClient(config.BASE_URL, token=attacker_token, operator="1")
    # 2. tester 建一个入库单
    order = asn_api.create_order(config.DEFAULT_SUPPLIER)
    # 3. 越权者尝试删除 tester 的单
    resp = attacker.request("DELETE", f"/asn/list/{order['id']}/")
    # 4. 应被拒绝：404 未找到 或 not yours
    text = resp.text.lower()
    rejected = (resp.status_code == 404) or ("not yours" in text) or ("未找到" in resp.text)
    assert rejected, f"越权成功！状态 {resp.status_code} 响应 {resp.text[:200]}"

