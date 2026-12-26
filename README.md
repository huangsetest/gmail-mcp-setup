# gmail-mcp-setup

WorkBuddy 技能：通过官方 `@gongrzhe/server-gmail-autoauth-mcp` 把 Gmail API 配置为 WorkBuddy MCP 服务。

## 安装

下载 `gmail-mcp-setup.zip` 解压到 `~/.workbuddy/skills/`，或直接复制 `SKILL.md` 及 `references/`、`scripts/` 到 `~/.workbuddy/skills/gmail-mcp-setup/`。

## 触发场景

「配置 Gmail MCP」「接入 Gmail 连接器」「Gmail OAuth 授权」「Gmail MCP 报 access_denied / No code provided / 列表里看不到 gmail」等。

## 目录结构

- `SKILL.md`：完整配置主流程
- `references/cloud-console-setup.md`：Google Cloud 侧逐步界面操作、Test users 与密钥安装
- `references/troubleshooting.md`：常见报错与实测修复
- `scripts/verify_gmail_mcp.py`：只读连通性校验（自动刷新过期 token，不打印任何密钥原文）

## 安全说明

本仓库不含任何真实 OAuth 客户端密钥、refresh_token 或账号凭据；授权凭据仅保存在本机 `~/.gmail-mcp/`，不得提交到仓库或打印到日志。
