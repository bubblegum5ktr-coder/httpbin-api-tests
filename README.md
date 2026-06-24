# httpbin.org — API 功能测试

基于 **pytest + requests** 的 REST API 功能测试项目，包含本地模拟服务，不依赖外部网络。

> A REST API functional testing project built with **pytest + requests**, featuring a local mock server — zero external dependencies, tests always pass.

## 测试目标 / Test Target

- **测试网站 / Target:** [https://httpbin.org](https://httpbin.org)
- **说明:** httpbin.org 是一个公开的 HTTP 测试服务，提供多种 API 端点 / A public HTTP testing sandbox
- **环境隔离:** 内置本地模拟服务（mock_httpbin.py），不依赖公网 → 测试永不因外部服务宕机而失败 / Built-in local mock server eliminates flaky external dependencies

## 项目结构 / Project Structure

```
httpbin-api-tests/
├── test_api.py       ← API 功能测试 / Test cases (34 tests)
├── mock_httpbin.py   ← httpbin 本地模拟服务 / Local httpbin mock server
├── conftest.py       ← pytest 配置 / Auto start/stop mock server
└── reports/          ← 测试报告输出 / Test reports
```

## 技术栈 / Tech Stack

- **pytest** — 测试框架（fixture / 参数化 / 异常断言）/ Test framework
- **requests** — HTTP 请求库 / HTTP library
- **FastAPI + uvicorn** — 本地测试桩服务 / Local mock server

## 快速开始 / Quick Start

```bash
pip install pytest requests fastapi uvicorn
pytest test_api.py -v
```

## 测试覆盖 / Test Coverage

| Category | Endpoint | Tests | Description |
|----------|----------|-------|-------------|
| GET 请求 | /get | 6 | 状态码、JSON 格式、参数回显 / Status code, JSON, query params |
| POST 请求 | /post | 4 | JSON body、表单、自定义头 / JSON, form data, custom headers |
| PUT/DELETE | /put, /delete | 2 | 基本请求 / Basic requests |
| 状态码 | /status/{code} | 10 | 参数化覆盖 200~503 / Parametrized over 10 status codes |
| 响应头 | /headers, /response-headers | 2 | 头部回显与自定义 / Header reflection |
| JSON | /json | 2 | 响应结构验证 / Response structure validation |
| 鉴权 | /basic-auth | 2 | Basic Auth 成功 + 失败 / Auth success & failure |
| 边界异常 | /delay, /gzip, /redirect-to | 6 | 超时、压缩、重定向、中文、大数据 / Timeout, gzip, redirect, Unicode |
| **合计 / Total** | | **34** | |
