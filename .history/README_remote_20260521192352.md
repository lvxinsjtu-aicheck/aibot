# 在远程 Docker 上运行 `hello_world_hermes.py`

下面给出两种常用方法：使用 `docker context`（推荐，基于 SSH）或直接连接远程 Docker 守护进程（`DOCKER_HOST` / `-H`）。在 Windows PowerShell (pwsh) 下示例。

## 前提
- 已在本地安装并登录可使用 `docker` CLI
- 远程主机支持 SSH（推荐）或已暴露 Docker API（不安全，需 TLS）

## 方法 A：使用 Docker Context（通过 SSH，推荐）

在仓库根目录（包含 `Dockerfile` 和 `hello_world_hermes.py`）运行：

```powershell
# 创建 context（只需第一次）
docker context create remote --docker "host=ssh://user@remote-host"

# 在远程主机上构建镜像并运行
docker --context remote build -t aibot:latest .
docker --context remote run --rm aibot:latest
```

或使用随仓库一并提供的 PowerShell 帮助脚本：

```powershell
.\
un_remote.ps1
# 脚本会提示输入远程目标 (user@host)，然后构建并运行镜像
```

## 方法 B：通过 `DOCKER_HOST` 或 `-H`（当远程 API 可用）

示例（不推荐在没有 TLS 的情况下直接暴露服务）：

```powershell
# 通过 -H 直接指定远程守护进程
docker -H tcp://remote-host:2375 build -t aibot:latest .
docker -H tcp://remote-host:2375 run --rm aibot:latest

# 或使用环境变量（PowerShell）
$env:DOCKER_HOST='tcp://remote-host:2375'
docker build -t aibot:latest .
docker run --rm aibot:latest
```

## 说明
- `Dockerfile` 已准备好：它将 `hello_world_hermes.py` 复制到镜像并用 `python` 运行。
- 若远程主机需要私钥解锁或交互式验证，`docker context create` 会提示你完成认证。

如果你告诉我远程主机地址（`user@host`）或你偏好的连接方式，我可以帮你定制命令或执行下一步。 
