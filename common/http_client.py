"""统一请求封装：负责 base_url、token 头、Operator 头、超时、日志。

用例层和业务层（api/）都不应该自己拼 URL、加 header，全部走这里。
"""
import logging
import requests

# 配置日志输出（否则 logger.info 是静默的）
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("http_client")


class HttpClient:
    def __init__(self, base_url, token=None, operator=None, timeout=15):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        headers = {}
        if token:
            headers["token"] = token          # 业务接口认证（openid）
        if operator:
            headers["Operator"] = operator    # 写接口需要的操作人 staff id
        self.session.headers.update(headers)
        self.timeout = timeout

    def request(self, method, path, **kwargs):
        kwargs.setdefault("timeout", self.timeout)
        url = f"{self.base_url}{path}"
        logger.info(">>> %s %s", method, url)
        resp = self.session.request(method, url, **kwargs)
        logger.info("<<< %s %s -> HTTP %s", method, path, resp.status_code)
        # 失败时打印响应体，方便定位（本项目失败也常返回 HTTP 200，所以额外打 body）
        if resp.status_code >= 400:
            logger.error("    响应体: %s", resp.text[:500])
        return resp
