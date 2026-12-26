# Gmail MCP 配置排障手册

## 1. 回调 `error=access_denied` / `No code provided`

现象：`npx ... auth` 后台进程以 exit 1 退出，日志出现 `No code provided`、`error=access_denied`。

成因与排查顺序：

1. 用户在 Google 同意页点了「取消」或关闭了窗口 → 重新拉起 `auth` 并打开新授权 URL，明确提示必须点「允许」。
2. External/Testing 应用未把该账号加入 **Test users** → 打开 Cloud Console 的 Audience 页确认 Test users 列表中有目标邮箱（联系邮箱不算），补加后再授权。
3. 授权 URL 中账号与 Test users 不一致 → 重新打开授权页，选择名单内的账号。
4. 后台进程已退出但窗口还停在旧授权页 → 授权 URL 中的 `redirect_uri` 需要当时有进程监听 3000，必须重新运行 `auth` 并以新 URL 打开。

## 2. 403 Forbidden / `access_denied: The request is not allowed`

- 检查 Gmail API 是否已在该 Cloud 项目启用。
- 检查 OAuth 同意屏幕状态为 Testing 且目标账号在 Test users 中。
- 检查 `credentials.json` 的 scope 是否包含所需权限。

## 3. MCP 列表里看不到 `gmail`

- `~/.workbuddy/mcp.json` 修改发生在会话启动之后：当前会话可能未加载，重启会话，或到「自定义连接器」点 **信任** + **连接**。
- 检查 `disabled` 是否为 `false`，以及 JSON 是否合法。
- 检查 `~/.workbuddy/mcp-tool-list.json` 是否含 gmail 的工具条目；若不含说明尚未被本会话加载。
- 实测工具是否已热加载：检索 `mcp__gmail__search_emails` 是否存在；存在即已生效，无需重启。

## 4. token 过期或撤销

- `credentials.json` 含 `refresh_token` 时，`scripts/verify_gmail_mcp.py` 会自动刷新并写回；若刷新失败（如用户撤销授权），需重新执行 `npx ... auth`。
- 撤销入口：`https://myaccount.google.com/permissions` 移除对应 OAuth 应用；重新授权前保留 `gcp-oauth.keys.json` 即可。

## 5. `Cannot access a chrome-extension:// URL of different extension`（browser-skill）

- 常见于第三方扩展向主 profile 页面全局注入 iframe。改用**新标签 + 新 `--scope`** 打开目标页；若仍失败，按 `browser-skill` 文档使用 Agent Window 隐身模式。
- 隐身窗口不共享主 profile 登录态，需用户本人登录 Google；不得代填密码/验证码。

## 6. 端口 3000 被占用

授权前用 `netstat -ano | grep ":3000 "` 检查；占用时结束旧 `auth` 进程或先释放端口，再重新启动 `auth`。

## 7. 凭据安全

- 严禁把 `gcp-oauth.keys.json` 和 `credentials.json` 的内容打印到终端日志、会话记录、仓库或文档中。
- 打包/分享技能或项目时，只保留字段名说明与占位符，不携带真实 client_id、client_secret、refresh_token。
