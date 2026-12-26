# Google Cloud Console 侧配置细节

## 1. 启用 Gmail API

打开（把 `<PROJECT_ID>` 替换为实际项目 ID）：

```
https://console.cloud.google.com/apis/library/gmail.googleapis.com?project=<PROJECT_ID>
```

点击 **Enable / 启用**，等待状态变为 **API enabled**，确认已出现在「Enabled APIs & services」列表。

## 2. OAuth 同意屏幕

打开：

```
https://console.cloud.google.com/apis/credentials?project=<PROJECT_ID>
```

若无 OAuth 客户端，先点 **Configure consent screen / 配置同意屏幕**：

| 步骤 | 选择/填写 |
|---|---|
| User Type | **External** |
| App name | 可辨识名称，如 `WorkBuddy Gmail MCP` |
| User support email | 选择当前登录的 Google 账号 |
| Developer contact information | 当前 Google 账号邮箱 |
| App domain / 隐私政策链接 | 个人测试可留空 |
| Google API 用户数据政策 | 勾选同意 |
| 发布状态 | 保持 **Testing**（无需发布，测试用户即可授权） |

### 关键：Test users

进入 Audience：

```
https://console.cloud.google.com/auth/audience?project=<PROJECT_ID>
```

在 **Test users** 点击 **Add users**，填入**将要授权的 Google 账号邮箱**并保存。

- ⚠️ 联系邮箱（Developer contact）≠ 测试用户。未加入 Test users 时，External/Testing 应用会在授权回调返回 `403: access_denied`。
- 保存后刷新页面确认该邮箱出现在 Test users 表格中（如 `1 test`）。

## 3. 创建 OAuth 客户端

在 Credentials 页点击 **Create credentials → OAuth client ID**：

| 字段 | 取值 |
|---|---|
| Application type | **Desktop app** |
| Name | 任意，如 `workbuddy-gmail-desktop` |

创建后点击 **Download JSON**，把下载文件（文件名形如 `client_secret_<id>.apps.googleusercontent.com.json`）复制为：

```
~/.gmail-mcp/gcp-oauth.keys.json
```

用 `python -c "import json; d=json.load(open(...)); print('installed' if 'installed' in d else 'web')"` 确认顶层键为 `installed`。

## 4. 授权回调

授权服务命令：

```bash
cd ~/.gmail-mcp && npx -y @gongrzhe/server-gmail-autoauth-mcp auth
```

服务在 `http://localhost:3000/oauth2callback` 等待回调。浏览器打开服务打印的 URL，选择**在 Test users 名单中的账号**，密码/两步验证由用户本人操作，在同意页点 **允许**（请求 scope 为 `gmail.modify` + `gmail.settings.basic`）。

成功后输出 `Authentication completed successfully`，并生成 `~/.gmail-mcp/credentials.json`（包含 `access_token`、`refresh_token`、`scope` 等）。

## 5. 浏览器操作提示

- 若使用 `browser-skill` 控制主 profile 旧标签时遇到 `Cannot access a chrome-extension:// URL of different extension`，改为**新开一个标签/新 `--scope`** 打开 Cloud Console 页面，通常可绕过；也可按 `browser-skill` 文档改用 Agent Window 隐身模式（但隐身窗口不共享主 profile 登录态，需要用户本人登录）。
- OAuth 同意页存在多账号时，必须选择 Test users 中的那个账号；选错账号必然 403。
