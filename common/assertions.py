"""业务断言封装。

本项目错误也返回 HTTP 200（自定义异常处理器把状态码塞进 body 的 status_code），
所以断言要看 body，不能只看 HTTP 状态码。
失败时会把响应体附加到 allure 报告，方便定位。
"""
import allure


def _attach(body):
    allure.attach(str(body), name="响应体", attachment_type=allure.attachment_type.TEXT)


def assert_success(body):
    """校验业务成功响应（兼容多种成功结构）。"""
    assert isinstance(body, dict), f"响应不是对象: {body}"
    if body.get("code") == "200":
        return
    if body.get("detail") == "success" or body.get("Detail") == "success":
        return
    if "results" in body:   # DRF 分页列表
        return
    if "status_code" in body and body.get("status_code") != 200:
        _attach(body)
        raise AssertionError(f"业务失败 status_code={body['status_code']}: {body}")
    if "code" in body:
        _attach(body)
        raise AssertionError(f"业务失败 code={body['code']}: {body}")
    if "detail" in body or "Detail" in body:
        _attach(body)
        raise AssertionError(f"业务失败: {body}")
    # 其余 dict（model 数据）视为成功


def assert_failure(body):
    """校验业务失败响应（本项目失败也返回 HTTP 200）。"""
    assert isinstance(body, dict), f"响应不是对象: {body}"
    if "status_code" in body and body.get("status_code") != 200:
        return
    if body.get("code") and body.get("code") != "200":
        return
    if body.get("detail") and body.get("detail") != "success":
        return
    if body.get("Detail") and body.get("Detail") != "success":
        return
    _attach(body)
    raise AssertionError(f"期望业务失败，但实际成功: {body}")


def assert_error_code(body, code):
    assert body.get("code") == code, f"期望 code={code}，实际 {body}"
