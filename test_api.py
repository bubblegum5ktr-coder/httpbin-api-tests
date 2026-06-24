"""
pytest + requests API 功能测试 —— httpbin.org
==============================================
测试公开 REST API 的各类端点的功能正确性。

运行方式：
    pytest test_api.py -v
"""

import os

import pytest
import requests
import time

BASE_URL = os.environ.get("HTTPBIN_URL", "https://httpbin.org")


# =================================================================
#  1. GET 请求
# =================================================================
class TestGet:
    """验证 GET 请求的基本功能"""

    def test_status_200(self):
        """GET /get 应返回 200"""
        resp = requests.get(f"{BASE_URL}/get")
        assert resp.status_code == 200

    def test_response_is_json(self):
        """返回体应为 JSON"""
        resp = requests.get(f"{BASE_URL}/get")
        assert resp.headers["Content-Type"].startswith("application/json")

    def test_contains_origin(self):
        """响应应包含请求来源 IP"""
        resp = requests.get(f"{BASE_URL}/get")
        data = resp.json()
        assert "origin" in data

    def test_contains_url(self):
        """响应应包含请求 URL"""
        resp = requests.get(f"{BASE_URL}/get")
        data = resp.json()
        assert data["url"] == f"{BASE_URL}/get"

    def test_contains_headers(self):
        """响应应回显请求头"""
        resp = requests.get(f"{BASE_URL}/get")
        data = resp.json()
        assert "headers" in data
        assert "Host" in data["headers"]

    def test_query_params_reflected(self):
        """GET 查询参数应在 args 字段中回显"""
        resp = requests.get(f"{BASE_URL}/get", params={"name": "test", "page": "1"})
        data = resp.json()
        assert data["args"]["name"] == "test"
        assert data["args"]["page"] == "1"


# =================================================================
#  2. POST 请求
# =================================================================
class TestPost:
    """验证 POST 请求的功能"""

    def test_post_json_body(self):
        """POST JSON 数据应在 json 字段中回显"""
        payload = {"username": "测试用户", "score": 95}
        resp = requests.post(f"{BASE_URL}/post", json=payload)
        data = resp.json()
        assert resp.status_code == 200
        assert data["json"] == payload

    def test_post_form_data(self):
        """POST 表单数据应在 form 字段中回显"""
        form_data = {"login": "admin", "password": "secret"}
        resp = requests.post(f"{BASE_URL}/post", data=form_data)
        data = resp.json()
        assert resp.status_code == 200
        assert data["form"]["login"] == "admin"
        assert data["form"]["password"] == "secret"

    def test_post_empty_body(self):
        """POST 空 body 也应正常返回"""
        resp = requests.post(f"{BASE_URL}/post")
        assert resp.status_code == 200
        assert resp.json()["json"] is None

    def test_post_with_headers(self):
        """POST 自定义请求头应被回显"""
        custom_header = {"X-Custom-Token": "abc123"}
        resp = requests.post(f"{BASE_URL}/post", headers=custom_header)
        data = resp.json()
        assert "X-Custom-Token" in data["headers"]
        assert data["headers"]["X-Custom-Token"] == "abc123"


# =================================================================
#  3. PUT / DELETE 请求
# =================================================================
class TestPutDelete:
    """验证 PUT 和 DELETE 请求"""

    def test_put_status_200(self):
        """PUT /put 应返回 200"""
        resp = requests.put(f"{BASE_URL}/put", json={"updated": True})
        assert resp.status_code == 200
        assert resp.json()["json"]["updated"] is True

    def test_delete_status_200(self):
        """DELETE /delete 应返回 200"""
        resp = requests.delete(f"{BASE_URL}/delete")
        assert resp.status_code == 200


# =================================================================
#  4. 状态码测试
# =================================================================
class TestStatusCodes:
    """验证 /status/{code} 端点返回指定的 HTTP 状态码"""

    @pytest.mark.parametrize("code", [200, 201, 204, 301, 400, 401, 403, 404, 500, 503])
    def test_custom_status_code(self, code):
        """请求 /status/{code} 应返回对应的状态码"""
        resp = requests.get(f"{BASE_URL}/status/{code}", allow_redirects=False)
        assert resp.status_code == code


# =================================================================
#  5. 响应头测试
# =================================================================
class TestHeaders:
    """验证头部相关端点"""

    def test_header_reflection(self):
        """自定义请求头应在 /headers 中回显"""
        resp = requests.get(
            f"{BASE_URL}/headers",
            headers={"X-Test-Header": "hello-world"}
        )
        data = resp.json()
        assert "X-Test-Header" in data["headers"]
        assert data["headers"]["X-Test-Header"] == "hello-world"

    def test_response_headers_custom(self):
        """使用 /response-headers 自定义响应头"""
        resp = requests.get(f"{BASE_URL}/response-headers", params={"X-Custom": "bar"})
        assert resp.headers["X-Custom"] == "bar"


# =================================================================
#  6. JSON 响应测试
# =================================================================
class TestJsonEndpoint:
    """验证 /json 端点"""

    def test_json_returns_valid_structure(self):
        """GET /json 应返回预设的 JSON 结构"""
        resp = requests.get(f"{BASE_URL}/json")
        data = resp.json()
        assert "slideshow" in data
        assert "title" in data["slideshow"]

    def test_json_content_type(self):
        """GET /json 的 Content-Type 应为 application/json"""
        resp = requests.get(f"{BASE_URL}/json")
        assert "application/json" in resp.headers["Content-Type"]


# =================================================================
#  7. 鉴权测试
# =================================================================
class TestAuth:
    """验证 Basic Auth 端点"""

    def test_basic_auth_success(self):
        """正确的用户名密码应返回 200"""
        resp = requests.get(
            f"{BASE_URL}/basic-auth/user/passwd",
            auth=("user", "passwd")
        )
        assert resp.status_code == 200
        assert resp.json()["authenticated"] is True
        assert resp.json()["user"] == "user"

    def test_basic_auth_fail(self):
        """错误的密码应返回 401"""
        resp = requests.get(
            f"{BASE_URL}/basic-auth/user/passwd",
            auth=("user", "wrong")
        )
        assert resp.status_code == 401


# =================================================================
#  8. 边界 & 异常场景
# =================================================================
class TestEdgeCases:
    """边界和异常场景"""

    def test_timeout_handling(self):
        """请求超时设置有效（/delay/3 延迟 3 秒，timeout=1 应触发超时）"""
        with pytest.raises(requests.exceptions.Timeout):
            requests.get(f"{BASE_URL}/delay/3", timeout=1)

    def test_delay_with_sufficient_timeout(self):
        """/delay/1 在合理超时内应正常返回"""
        resp = requests.get(f"{BASE_URL}/delay/1", timeout=5)
        assert resp.status_code == 200

    def test_gzip_encoding(self):
        """应正确处理 gzip 压缩响应"""
        resp = requests.get(f"{BASE_URL}/gzip")
        assert resp.status_code == 200
        data = resp.json()
        assert data["gzipped"] is True

    def test_redirect_handling(self):
        """/redirect-to 重定向到目标 URL"""
        resp = requests.get(f"{BASE_URL}/redirect-to", params={"url": f"{BASE_URL}/get"})
        assert resp.status_code == 200
        assert "origin" in resp.json()  # 最终到达 /get

    def test_large_payload(self):
        """POST 较大数据不应报错"""
        large_data = {"key": "x" * 1000, "nested": {"arr": list(range(100))}}
        resp = requests.post(f"{BASE_URL}/post", json=large_data)
        assert resp.status_code == 200

    def test_unicode_text(self):
        """包含中文 / Unicode 的数据应正常处理"""
        payload = {"message": "你好世界 🌍", "author": "测试员"}
        resp = requests.post(f"{BASE_URL}/post", json=payload)
        data = resp.json()
        assert data["json"]["message"] == "你好世界 🌍"
        assert data["json"]["author"] == "测试员"


# =================================================================
#  直接运行入口
# =================================================================
if __name__ == "__main__":
    import sys
    print("=" * 60)
    print("  httpbin.org — API 功能测试")
    print("=" * 60)
    exit_code = pytest.main([__file__, "-v", "--tb=short"])
    sys.exit(exit_code)
