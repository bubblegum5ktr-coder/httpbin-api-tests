# httpbin.org — API 功能测试

基于 **pytest + requests** 的 REST API 功能测试项目。

## 测试目标

- **测试网站：** [https://httpbin.org](https://httpbin.org)
- **说明：** httpbin.org 是一个公开的 HTTP 测试服务，提供多种 API 端点
- **环境隔离：** 内置本地模拟服务（mock_httpbin.py），不依赖公网 → 测试永不因外部服务宕机而失败

## 项目结构

```
httpbin-api-tests/
├── test_api.py       ← API 功能测试（34 个用例）
├── mock_httpbin.py   ← httpbin 本地模拟服务
├── conftest.py       ← pytest 配置（自动启停模拟服务）
└── reports/          ← 测试报告输出
```

## 技术栈

- **pytest** — 测试框架（fixture / 参数化 / 异常断言）
- **requests** — HTTP 请求库
- **FastAPI + uvicorn** — 本地测试桩服务

## 快速开始

```bash
pip install pytest requests fastapi uvicorn
pytest test_api.py -v
```

## 测试覆盖

| 分类 | 端点 | 用例数 | 说明 |
|------|------|--------|------|
| GET 请求 | /get | 6 | 状态码、JSON 格式、参数回显 |
| POST 请求 | /post | 4 | JSON body、表单、自定义头 |
| PUT/DELETE | /put, /delete | 2 | 基本请求 |
| 状态码 | /status/{code} | 10 | 参数化覆盖 200~503 |
| 响应头 | /headers, /response-headers | 2 | 头部回显与自定义 |
| JSON | /json | 2 | 响应结构验证 |
| 鉴权 | /basic-auth | 2 | 成功 + 失败场景 |
| 边界异常 | /delay, /gzip, /redirect-to | 6 | 超时、压缩、重定向、中文 |
| **合计** | | **34** | |
