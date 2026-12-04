from common.assertions import assert_success


class LoginApi:
    def __init__(self, client):
        self.client = client

    def login(self, name, password):
        resp = self.client.request("POST", "/login/",
                                   json={"name": name, "password": password})
        return resp.json()

    def get_token(self, name, password):
        body = self.login(name, password)
        assert_success(body)
        return body["data"]["openid"]
