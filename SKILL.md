---
name: gmail-mcp-setup
description: 在 WorkBuddy 中通过官方 @gongrzhe/server-gmail-autoauth-mcp 配置 Gmail API MCP 服务，覆盖 Google Cloud 启用 Gmail API、OAuth 同意屏幕与测试用户、Desktop OAuth 客户端、本地授权回调、凭据落盘和连通性验证。This skill should be used when the user asks to 配置/安装/接入 Gmail MCP 或 Gmail 连接器、使用 server-gmail-autoauth-mcp、完成 Gmail API OAuth 授权，或排查 Gmail MCP 的 access_denied / No code provided / 列表中看不到 gmail 等问题。
agent_created: true
---

# Gmail MCP 配置（官方 Gmail API + OAuth）

## Overview

将 Gmail 以官方 API 方式接入 WorkBuddy 的 MCP 服务：使用 `@gongrzhe/server-gmail-autoauth-mcp`，OAuth 凭据保存在用户目录，不依赖浏览器常驻。最终产物为 `~/.workbuddy/mcp.json` 中的 `gmail` 条目与 `~/.gmail-mcp/` 下的 `gcp-oauth.keys.json`、`credentials.json`。

## 前置条件

- Node.js / npm 可用（`npx` 能拉取 npm 包）
- 一个可完成 Google 登录与「允许」同意的浏览器（若用户给出浏览器实例 ID，按既有约定直接用 `browser-skill` + `--browser <id>`，不静默替换实例）
- 目标 Google 账号可访问 Google Cloud Console
- localhost:3000 端口空闲（OAuth 回调地址 `http://localhost:3000/oauth2callback`）

## 工作流

### Step 1：前置检查与配置占位

1. 读取 `~/.workbuddy/mcp.json`，确认 `mcpServers` 中是否已有 `gmail`。
2. 检查 `~/.gmail-mcp/gcp-oauth.keys.json` 与 `credentials.json` 是否已存在；若已存在且有效，跳到 Step 5。
3. 创建凭据目录 `~/.gmail-mcp`。
4. 将 `gmail` 条目合并进 `~/.workbuddy/mcp.json`（保留其他服务不动），并做 JSON 合法性校验：

```json
"gmail": {
  "command": "npx",
  "args": ["-y", "@gongrzhe/server-gmail-autoauth-mcp"],
  "disabled": false
}
```

5. 预热包：`npm cache add @gongrzhe/server-gmail-autoauth-mcp@1.1.11`。

### Step 2：Google Cloud Console 侧配置

按顺序执行（详细界面路径与字段见 `references/cloud-console-setup.md`）：

1. 选定或新建 Cloud 项目，启用 **Gmail API**。
2. 配置 **OAuth 同意屏幕**：User Type 选 **External**，状态为 **Testing**；填写应用名与支持邮箱；**必须把目标 Google 账号加入 Test users**（仅填「联系邮箱」不等于测试用户）。
3. 创建 **OAuth client ID**，类型选 **Desktop app**。
4. 下载客户端 JSON 密钥，保存为 `~/.gmail-mcp/gcp-oauth.keys.json`（顶层键应为 `installed`）。

### Step 3：运行授权服务

1. 在后台启动授权进程（进程会打印授权 URL 并监听 localhost:3000 等待回调）：

```bash
cd "~/.gmail-mcp" && npx -y @gongrzhe/server-gmail-autoauth-mcp auth
```

2. 从进程输出取得授权 URL；若需要自行拼装，参数固定为：`access_type=offline`、`response_type=code`、`scope=https://www.googleapis.com/auth/gmail.modify https://www.googleapis.com/auth/gmail.settings.basic`、`redirect_uri=http://localhost:3000/oauth2callback`、`client_id=<installed.client_id>`。
3. 用浏览器打开该 URL，**由用户本人**完成账号选择、密码/两步验证与「允许」同意；不得代填密码或验证码，不得点击「取消」或关闭窗口（会产生 `error=access_denied`）。
4. 等待后台进程输出 `Authentication completed successfully`，确认 `~/.gmail-mcp/credentials.json` 生成（含 `refresh_token`）。

### Step 4：验证连通性

执行 `scripts/verify_gmail_mcp.py`（只读校验证书与 API，会按需刷新过期 access_token，**不会打印任何密钥或 token 原文**）：

```bash
python scripts/verify_gmail_mcp.py
```

再验证 MCP stdio 初始化：

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"probe","version":"0"}}}\n' | npx -y @gongrzhe/server-gmail-autoauth-mcp
```

预期返回 `serverInfo: gmail v1.0.0` 与工具列表。

### Step 5：在 WorkBuddy 中启用

1. 若当前会话已热加载 `mcp__gmail__*` 工具，直接可用。
2. 否则打开左侧「专家·技能·连接器」→「连接器」→「自定义连接器」（或输入框 `+` → MCP →「管理 MCP」/「我的 MCP」），找到 **`gmail`**，先点 **信任**，再点 **连接**；必要时重启会话。
3. 用一次只读查询（如 `search_emails`）确认端到端可用。

## 安全规则

- `gcp-oauth.keys.json` 与 `credentials.json` 等同账号钥匙：**禁止打印内容、禁止写入日志/仓库/公开文档**。
- 只申请最小 scope（`gmail.modify`、`gmail.settings.basic`）；发信、删除、改标签/设置等写操作前先向用户确认。
- 遇登录密码、两步验证、验证码时停下交由用户本人处理；仅授权同意页的「允许」由用户点击。
- 撤销授权入口：`https://myaccount.google.com/permissions` → 移除对应应用。

## 参考资源

- `references/cloud-console-setup.md`：Google Cloud 侧逐步界面操作、字段取值与密钥安装细节
- `references/troubleshooting.md`：常见报错（access_denied、403、Test users、跨扩展 iframe、MCP 未出现等）与实测修复
- `scripts/verify_gmail_mcp.py`：配置、凭据与 Gmail API 连通性只读校验脚本
