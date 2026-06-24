"""
pytest 配置：在跑测试前自动启动本地 httpbin 模拟服务。
测试结束后自动关闭，无需手动干预。
"""
import os
import socket
import threading
import time

import pytest
import uvicorn


def _free_port():
    """获取一个可用的端口号"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def _wait_for_server(url: str, timeout: float = 10.0):
    """轮询等待服务就绪"""
    import requests
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            resp = requests.get(f"{url}/get", timeout=0.5)
            if resp.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.2)
    return False


def pytest_configure(config):
    port = _free_port()
    mock_url = f"http://127.0.0.1:{port}"
    os.environ["HTTPBIN_URL"] = mock_url

    def _run():
        uvicorn.run("mock_httpbin:app", host="127.0.0.1", port=port, log_level="error")

    t = threading.Thread(target=_run, daemon=True)
    t.start()

    if not _wait_for_server(mock_url):
        raise RuntimeError(f"本地 httpbin 模拟服务启动超时（端口 {port}）")
