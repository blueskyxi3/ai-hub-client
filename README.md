# AI Hub Client

`aihub-cli` 是一个本地大模型代理服务。客户端只需要把 `base_url` 指向本地代理，代理会先做本地鉴权，再通过火山 Ark SDK 访问远端 AI 网关或火山 Ark 服务。

它适合解决这类问题：

- 用户侧保持标准 `/v1/*` 调用方式，不直接接触远端网关密钥。
- 本地统一开启火山应用层加密，远端网关看到的是加密后的请求。
- 屏蔽用户侧对不同渠道 SDK 的安装和调用细节。

当前支持：

- `POST /v1/chat/completions`
- `POST /v1/completions`
- `POST /v1/responses`

## 工作流程

```text
用户应用 / SDK
  -> http://localhost:8080/v1
  -> aihub-cli 本地代理
  -> 火山 Ark SDK，自动追加 x-is-encrypted=true
  -> 远端 AI 网关 / 火山 Ark 服务
```

![用户请求本地代理](src/img/user-request.png)

远端网关侧看到的是加密效果：

![远端网关加密效果](src/img/encrypt.png)

## 快速开始

### 1. 准备 config.yaml

在项目目录或任意目录创建 `config.yaml`：

```yaml
api_key: sk-local
ark_base_url: http://localhost:3000/v1
ark_api_key: sk-ark
host: 127.0.0.1
port: 8080
encrypted: true
```

字段说明：

- `api_key`：本地代理的访问密钥，客户端请求本地代理时使用。
- `ark_base_url`：远端 AI 网关或火山 Ark 地址。
- `ark_api_key`：远端 AI 网关或火山 Ark 的访问密钥。
- `host`：本地监听地址。本机调试用 `127.0.0.1`，Docker 中建议用 `0.0.0.0`。
- `port`：本地监听端口。
- `encrypted`：是否开启火山应用层加密，默认建议 `true`。

### 2. 选择一种启动方式

#### 方式 A：全局命令启动

安装：

```bash
npm install -g @zouwei/aihub-cli
```

启动：

```bash
aihub-cli start --config config.yaml
```

全局命令安装时会自动创建包内 Python 虚拟环境，并安装火山 Ark SDK 和 PyYAML。

![全局命令启动](src/img/cli-start.png)

#### 方式 B：Docker 启动

如果 `ark_base_url` 指向宿主机上的服务，例如宿主机 `3000` 端口，Docker 配置中要写：

```yaml
ark_base_url: http://host.docker.internal:3000/v1
host: 0.0.0.0
```

启动：

```bash
docker run -d --name aihub-cli -p 8080:8080 \
  -v $(pwd)/config.yaml:/app/config.yaml \
  -e AIHUB_CONFIG=/app/config.yaml \
  blueskyxi3/aihub-cli:0.0.2
```

查看日志：

```bash
docker logs -f aihub-cli
```

![Docker 启动](src/img/docker-start.png)

## 客户端怎么调用

客户端把 `base_url` 指向本地代理：

```text
http://localhost:8080/v1
```

客户端的 `api_key` 使用 `config.yaml` 里的本地 `api_key`，例如 `sk-local`。

curl 验证：

```bash
curl -i -X POST http://127.0.0.1:8080/v1/chat/completions \
  -H 'Authorization: Bearer sk-local' \
  -H 'Content-Type: application/json' \
  -d '{"model":"doubao-seed-1-8-251228","messages":[{"role":"user","content":"Hello"}],"stream":false}'
```

Python OpenAI SDK 示例：

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8080/v1",
    api_key="sk-local",
)

completion = client.chat.completions.create(
    model="doubao-seed-1-8-251228",
    messages=[{"role": "user", "content": "Hello"}],
)

print(completion.choices[0].message.content)
```

注意：客户端请求本地代理时，不需要手动设置 `x-is-encrypted`。`aihub-cli` 会在调用远端时统一通过 Ark SDK 开启加密。

## 配置方式

推荐使用 `config.yaml`。也可以用环境变量或命令行参数覆盖配置。

配置优先级：

```text
命令行参数 > config.yaml > 环境变量 > 默认值
```

支持的环境变量：

- `AIHUB_CONFIG`：配置文件路径。
- `AIHUB_API_KEY`：本地代理访问密钥。
- `ARK_BASE_URL`：远端 AI 网关或火山 Ark 地址。
- `ARK_API_KEY`：远端 AI 网关或火山 Ark 访问密钥。
- `ARK_ENCRYPTED`：是否追加 `x-is-encrypted=true`，默认 `true`。
- `HOST`：监听地址，默认 `127.0.0.1`。
- `PORT`：监听端口，默认 `8080`。

命令行参数示例：

```bash
aihub-cli start \
  --port 8080 \
  --api-key sk-local \
  --ark-base-url http://localhost:3000/v1 \
  --ark-api-key sk-ark
```

如果只想安装 npm 命令、不自动安装 Python 依赖，可以使用：

```bash
AIHUB_SKIP_PYTHON_INSTALL=1 npm install -g @zouwei/aihub-cli
```

## 常见问题

### Docker 运行后终端一直卡住

如果没有加 `-d`，Docker 会以前台方式运行。服务正常启动时，终端会一直被占住。

后台运行请使用：

```bash
docker run -d ...
```

### Docker 中 localhost 访问不到宿主机服务

容器里的 `localhost` 指的是容器自己，不是宿主机。

如果远端 AI 网关跑在宿主机 `3000` 端口，Docker 配置应使用：

```yaml
ark_base_url: http://host.docker.internal:3000/v1
```

### Docker 中服务端口映射了但访问失败

确认 Docker 配置里：

```yaml
host: 0.0.0.0
```

如果写成 `127.0.0.1`，服务可能只监听容器内部地址。

### 返回 401 无效的令牌

先区分两个 key：

- 本地 `api_key`：客户端访问 `aihub-cli` 使用。
- 远端 `ark_api_key`：`aihub-cli` 访问远端 AI 网关或火山 Ark 使用。

如果响应来自远端并提示 `无效的令牌`，通常是 `ark_api_key` 与 `ark_base_url` 不匹配，或者远端网关不认可该 token。

### 没有 Docker 日志

新版本镜像会输出启动日志和请求日志：

```text
aihub-cli listening on http://0.0.0.0:8080
using Ark SDK base_url http://host.docker.internal:3000/v1
POST /v1/chat/completions -> 200
```

查看日志：

```bash
docker logs -f aihub-cli
```

## aihub-cli 命令原理

`aihub-cli` 命令通过 npm 的 `bin` 机制提供。

`package.json` 中配置：

```json
{
  "bin": {
    "aihub-cli": "bin/aihub-cli.js"
  }
}
```

执行全局安装后：

```bash
npm install -g @zouwei/aihub-cli
```

npm 会在全局 bin 目录中生成 `aihub-cli` 命令，并指向项目里的 `bin/aihub-cli.js`。安装过程还会执行 `postinstall` 脚本，在包目录中创建 `.venv` 并安装 Python 依赖。

`bin/aihub-cli.js` 是一个 Node 启动器，它不会直接实现代理逻辑，而是优先使用包内 `.venv` 的 Python，把参数继续交给 Python 模块：

```bash
python3 -m aihub_cli start --config config.yaml
```

完整启动链路：

```text
aihub-cli
  -> bin/aihub-cli.js
  -> python3 -m aihub_cli
  -> aihub_cli/__main__.py
  -> aihub_cli/cli.py
  -> 读取 config.yaml
  -> 启动本地 HTTP 服务
```

这样用户可以用简单的全局命令启动服务，同时核心逻辑仍然保留在 Python 中，方便依赖火山 Ark SDK。

## 发布到 npm

确认包名和版本：

```json
{
  "name": "@zouwei/aihub-cli",
  "version": "0.1.0"
}
```

首次发布前登录 npm：

```bash
npm login
```

检查将要发布的文件：

```bash
npm pack --dry-run
```

发布 scoped public 包：

```bash
npm publish --access public
```

发布成功后，用户就可以通过一条命令安装：

```bash
npm install -g @zouwei/aihub-cli
```

后续每次发布新版本，需要先更新 `package.json` 中的 `version`：

```bash
npm version patch
npm publish --access public
```
