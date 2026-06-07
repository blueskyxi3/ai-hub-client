# AI Hub Client 透传路由实现方案

## Summary

实现一个本地 `aihub-cli` 代理服务。客户端请求本地 `/v1/...` 接口后，服务先做本地鉴权，再通过火山 Ark SDK 调用配置的火山地址或火山代理地址。

因为火山应用层加密依赖 Ark SDK，所以第一版不使用纯 HTTP 透传实现加密请求。

## Key Changes

- 本地服务校验 `Authorization: Bearer <local_api_key>`。
- `/v1/chat/completions` 调用 `client.chat.completions.create(**payload)`。
- `/v1/completions` 调用 `client.completions.create(**payload)`。
- `/v1/responses` 调用 `client.responses.create(**payload)`。
- 请求 JSON body 作为 SDK 参数传入，不做 `messages`、`input` 等字段转换。
- 默认给 SDK 请求追加 `extra_headers={"x-is-encrypted": "true"}`。
- 支持普通响应和 SDK 流式响应。

## Configuration

- `AIHUB_API_KEY`：本地服务鉴权密钥。
- `ARK_BASE_URL`：火山 Ark 或火山代理地址，例如 `http://<your-ark-host>:3000/v1`。
- `ARK_API_KEY`：火山 Ark API Key。
- `ARK_ENCRYPTED`：是否追加 `x-is-encrypted=true`，默认 `true`。
- `AIHUB_CONFIG`：可选，`config.yaml` 配置文件路径。
- CLI 参数可覆盖配置文件和环境变量：`--config`、`--api-key`、`--ark-base-url`、`--ark-api-key`、`--host`、`--port`。
- 配置优先级：命令行参数 > `config.yaml` > 环境变量 > 默认值。

## Deployment

全局命令方式：

```bash
npm install -g @zouwei/aihub-cli
aihub-cli start --config config.yaml
```

Docker 方式：

```bash
docker build -t aihub-cli .
docker run -p 8080:8080 \
  -v $(pwd)/config.yaml:/app/config.yaml \
  -e AIHUB_CONFIG=/app/config.yaml \
  aihub-cli
```

容器内默认监听 `0.0.0.0:8080`。

## Test Plan

- 无本地 API Key 返回 `401`。
- 错误本地 API Key 返回 `401`。
- 正确本地 API Key 才会透传请求。
- `/v1/chat/completions`、`/v1/completions`、`/v1/responses` 请求体作为 SDK 参数传入。
- SDK 请求默认包含 `x-is-encrypted=true`。
- SDK 流式响应能转换为 SSE 返回给客户端。
- 全局命令和 Docker 两种部署方式都能启动服务。

## Assumptions

- 第一版只支持火山 Ark SDK，不做多渠道调度。
- 火山地址或火山代理地址通过 `ARK_BASE_URL` 配置。
- 本地 API Key 只用于保护本地代理；上游火山鉴权使用独立的 `ARK_API_KEY`。
