VPS 部署与远端模型使用说明

目标：在 VPS 上运行整套服务，但所有大模型调用使用远端托管（DeepSeek），不在 VPS 本地部署大模型。

要点：
- `use_local_models` 应设为 `false`（见 `app/config/settings.example.json`）。
- 备用模型使用远端小模型接口（例如 `deepseek-v4-flash`），以在初筛或批量场景下降低成本。
- 本地仅部署：MCP（searxng）、服务进程（采集、预处理、路由、监控）、模拟盘引擎与轻量缓存。不要在 VPS 上部署 7B+ 模型，除非有明确的资源和量化计划。

运行建议：
1) 拉取代码到 VPS，使用 `docker compose` 启动必要服务（searxng、app 容器等）。
2) 在 VPS 环境变量中设置远端模型 API 凭据（例如 `DEEPSEEK_API_KEY`）。
3) 使用 `cron` 或 systemd timer 调度 `orchestration`（5 分钟）和每日 `daily_report`（每天一次）任务。

安全配置（强烈建议）：

- 使用 `secret_manager.py` 生成密钥并把密钥文件保存在 VPS 的安全路径（例如 `/root/.aibot_secret`），不要放入仓库。
- 使用 `APP_SECRET_KEY_FILE` 环境变量指向密钥文件，随后加密 `app/config/settings.json`：

```bash
python app/scripts/secret_manager.py genkey /root/.aibot_secret
export APP_SECRET_KEY_FILE=/root/.aibot_secret
python app/scripts/secret_manager.py encrypt app/config/settings.json app/config/settings.json.enc
rm app/config/settings.json
```

- 应用启动时，`deepseek_client` 会自动尝试使用 `settings.json.enc` 和 `APP_SECRET_KEY_FILE` 解密加载配置。
 - 应用启动时，`deepseek_client` 会自动尝试使用 `settings.json.enc` 和 `APP_SECRET_KEY_FILE` 解密加载配置。

保存敏感凭据（安全流程）

1. 生成并保护对称密钥（Fernet）：

```pwsh
python app/scripts/secret_manager.py genkey /root/secret/app_secret.key
# keep /root/secret/app_secret.key private (do NOT commit to git)
setx APP_SECRET_KEY_FILE /root/secret/app_secret.key
```

2. 使用 `store_secrets.py` 将 `DEEPSEEK_API_KEY` 和 `WECHAT_WEBHOOK` 加入加密配置：

```pwsh
setx DEEPSEEK_API_KEY "<your key>"
setx WECHAT_WEBHOOK "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxxxx"
python app/scripts/store_secrets.py
```

3. 部署时只需确保 `APP_SECRET_KEY_FILE` 环境变量可用，应用会读取 `app/config/settings.json.enc` 并解密使用。不要在代码库或日志中明文保存这些值。


安全与成本控制：
- 启用日志与监控，记录每次远端模型调用的 token/cost，用于日结核算。
- 在 `app/config/settings.example.json` 中配置 `max_deep_per_day` 和通知阈值，防止误触发高频深度调用。

回滚与审计：
- 保留每日模拟盘报告与 Champion/Challenger 历史（`app/data/backups/daily_reports` 与 `app/data/models/champion.json`）。
- 自动推广仅在模拟盘通过评估且人工未禁用的情况下执行。

多用户部署注意事项：

- 建议使用容器编排（Docker Compose / Kubernetes）为不同用户或用户组隔离计算与资源配额。
- 每个用户的数据目录位于 `app/data/users/{user_id}/`，包含 `raw/`, `simulation/`, `processed/`, `models/`, `backups/`, `logs/`。
- 使用 `APP_SECRET_KEY_FILE` + `settings.json.enc` 保证每个实例配置安全。
- 当 `multiuser.enabled=true` 时，服务应在接收请求时带 `user_id` 上下文，并将所有 I/O 限定到该用户目录，避免越权访问。
- 监控与计费：记录每个用户的模型调用与成本（可用 `model_calls.log` 按 user_id 划分或单独目录），并生成逐用户的日结报表。
