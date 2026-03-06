# 天翼云盘自动签到（GitHub Actions）

这是一个可直接在 GitHub 上运行的天翼云盘自动签到工具。

## 功能

- 每天自动执行签到
- 可选执行签到抽奖任务
- 支持手动触发工作流

## 文件说明

- `tianyi_signin.py`：签到脚本
- `.github/workflows/tianyi-signin.yml`：GitHub Actions 工作流
- `requirements.txt`：Python 依赖

## 使用步骤

### 1) Fork 本仓库

把仓库 Fork 到你自己的 GitHub 账号下。

### 2) 配置 Cookie

在仓库中进入：

`Settings` -> `Secrets and variables` -> `Actions` -> `New repository secret`

新增：

- 名称：`TIAN_YI_COOKIE`
- 值：你的天翼云盘登录 Cookie（建议从浏览器开发者工具抓取 `m.cloud.189.cn` 相关请求中的完整 Cookie）

> 提示：Cookie 属于敏感信息，请勿明文提交到仓库。

### 3) 启用工作流

工作流文件路径：`.github/workflows/tianyi-signin.yml`

- 支持每日定时运行（UTC `00:15`）
- 支持在 Actions 页面手动触发（`workflow_dispatch`）

### 4) 观察日志

进入 GitHub 的 `Actions` 页面，查看每次执行输出。

## 本地调试

```bash
python -m pip install -r requirements.txt
python tianyi_signin.py --dry-run
```

如需实际执行：

```bash
export TIAN_YI_COOKIE='你的cookie'
python tianyi_signin.py
```

## 免责声明

本项目仅用于学习与自动化实践，请遵守天翼云盘服务条款与当地法律法规。接口可能随官方变更而失效，请自行维护。
