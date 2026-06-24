"""
httpbin.org 的本地模拟服务
=========================
模拟 httpbin.org 的关键接口，用于测试环境隔离。
不再依赖公网 httpbin.org，测试永不因外部服务宕机而失败。

启动: uvicorn mock_httpbin:app --port 8765
"""
import base64
import json
import time
from urllib.parse import parse_qs

from fastapi import FastAPI, Request, Response
from fastapi.responses import RedirectResponse

app = FastAPI()


def _echo_headers(headers) -> dict:
    """将 ASGI 小写头部转成 HTTP 常规大小写，模拟 httpbin 的回显行为"""
    result = {}
    for k, v in headers.items():
        formatted = "-".join(part.capitalize() for part in k.split("-"))
        result[formatted] = v
    return result


def _client_ip(request: Request) -> str:
    if request.client:
        return request.client.host
    return "127.0.0.1"


# ── GET /get ──────────────────────────────────────────
@app.get("/get")
async def get(request: Request):
    return {
        "args": dict(request.query_params),
        "headers": _echo_headers(request.headers),
        "origin": _client_ip(request),
        "url": str(request.url),
    }


# ── POST /post ────────────────────────────────────────
@app.post("/post")
async def post(request: Request):
    body = await request.body()
    raw_body = body.decode() if body else ""

    json_data = None
    form_data = {}

    content_type = request.headers.get("content-type", "")

    if "application/json" in content_type and raw_body:
        try:
            json_data = json.loads(raw_body)
        except Exception:
            pass

    if raw_body:
        try:
            parsed = parse_qs(raw_body)
            form_data = {k: v[0] for k, v in parsed.items()}
        except Exception:
            pass

    return {
        "args": dict(request.query_params),
        "data": raw_body,
        "files": {},
        "form": form_data,
        "headers": _echo_headers(request.headers),
        "json": json_data,
        "origin": _client_ip(request),
        "url": str(request.url),
    }


# ── PUT /put ──────────────────────────────────────────
@app.put("/put")
async def put(request: Request):
    body = await request.body()
    raw_body = body.decode() if body else ""

    json_data = None
    if raw_body:
        try:
            json_data = json.loads(raw_body)
        except Exception:
            pass

    return {
        "args": dict(request.query_params),
        "data": raw_body,
        "files": {},
        "form": {},
        "headers": _echo_headers(request.headers),
        "json": json_data,
        "origin": _client_ip(request),
        "url": str(request.url),
    }


# ── DELETE /delete ────────────────────────────────────
@app.delete("/delete")
async def delete():
    return {}


# ── /status/{code} ────────────────────────────────────
@app.get("/status/{code}")
async def status_code(code: int, response: Response):
    response.status_code = code
    return {}


# ── /headers ──────────────────────────────────────────
@app.get("/headers")
async def headers(request: Request):
    return {"headers": _echo_headers(request.headers)}


# ── /response-headers ────────────────────────────────
@app.get("/response-headers")
async def response_headers(request: Request, response: Response):
    for key, value in request.query_params.items():
        response.headers[key] = value
    return {}


# ── /json ─────────────────────────────────────────────
@app.get("/json")
async def json_endpoint():
    return {"slideshow": {"title": "Slide Show"}}


# ── /basic-auth/{user}/{passwd} ───────────────────────
@app.get("/basic-auth/{user}/{passwd}")
async def basic_auth(user: str, passwd: str, request: Request, response: Response):
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Basic "):
        try:
            decoded = base64.b64decode(auth[6:]).decode()
            u, p = decoded.split(":", 1)
            if u == user and p == passwd:
                return {"authenticated": True, "user": user}
        except Exception:
            pass
    response.status_code = 401
    return {}


# ── /delay/{n} ────────────────────────────────────────
@app.get("/delay/{n}")
async def delay(n: int):
    time.sleep(n)
    return {"delay": n}


# ── /gzip ─────────────────────────────────────────────
@app.get("/gzip")
async def gzip():
    return {"gzipped": True, "headers": {}}


# ── /redirect-to ──────────────────────────────────────
@app.get("/redirect-to")
async def redirect_to(url: str = ""):
    if url:
        return RedirectResponse(url=url)
    return Response(status_code=400)
