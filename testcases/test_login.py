import requests
from config import config
from common.assertions import assert_success, assert_error_code
import allure


@allure.feature("认证")
@allure.story("登录成功")
def test_login_success():
    resp = requests.post(f"{config.BASE_URL}/login/",
                         json={"name": config.USERNAME, "password": config.PASSWORD})
    assert_success(resp.json())
    body = resp.json()
    assert body["data"]["openid"]
    assert isinstance(body["data"]["user_id"], int)


@allure.feature("认证")
@allure.story("错误密码")
def test_login_wrong_password():
    resp = requests.post(f"{config.BASE_URL}/login/",
                         json={"name": config.USERNAME, "password": "wrong"})
    assert_error_code(resp.json(), "1011")


@allure.feature("认证")
@allure.story("无token访问")
def test_api_without_token():
    resp = requests.get(f"{config.BASE_URL}/stock/list/")
    body = resp.json()
    assert "Please Add Token To Your Request Headers" in body.get("detail", "")
