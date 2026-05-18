# CPA仪表盘 - GitHub + Vercel 部署指南

## 🚀 5分钟完成部署

### 第一步：在 GitHub 创建仓库

1. 打开 https://github.com，用 `3065547602@qq.com` 登录
2. 点击右上角 **"+"** → **"New repository"**
3. 填写：
   - Repository name: `cpa-dashboard`
   - 选择 **Private**（私有，领导看不到代码）
   - ✅ Add a README file（勾上）
4. 点击 **"Create repository"**

---

### 第二步：上传文件

1. 在仓库页面点击 **"uploading an existing file"**
2. 将 `dashboard/` 文件夹里的所有文件拖进去：
   - `index.html`
   - `chart_data.json`
   - `vercel.json`
   - `package.json`
   - `api/data.js`（记得先建 api 文件夹）
3. 点击 **"Commit changes"**

**或者用 Git 命令（推荐）：**
```bash
cd E:\workbuddy\2026-05-15-task-1\dashboard
git init
git add .
git commit -m "first commit"
git branch -M main
git remote add origin https://github.com/你的用户名/cpa-dashboard.git
git push -u origin main
```

---

### 第三步：部署到 Vercel

1. 打开 https://vercel.com
2. 点击 **"Sign Up"** → 用 **GitHub 账号** 登录
3. 点击 **"Add New"** → **"Project"**
4. 选择 `cpa-dashboard` 仓库 → 点击 **"Import"**
5. 直接点击 **"Deploy"**（不需要改任何配置）
6. 等待 1-2 分钟，获得链接如：`https://cpa-dashboard.vercel.app`

---

### 第四步：配置腾讯文档 Token（让数据实时更新）

在 Vercel 项目后台：
1. 点击 **"Settings"** → **"Environment Variables"**
2. 添加：
   - `TENCENT_DOCS_ACCESS_TOKEN` = 你的腾讯文档AccessToken
   - `TENCENT_DOCS_FILE_ID` = `DWVR0WXJNc2tYTEJL`
3. 重新部署一次

> ⚠️ 如果暂时没有Token，仪表盘会自动使用本地缓存数据，不影响分享查看

---

### 第五步：分享链接

将 Vercel 给你的链接直接发给领导即可：

```
https://cpa-dashboard.vercel.app
```

- ✅ 永久有效，不会过期
- ✅ 自动HTTPS，安全
- ✅ 国内可直接访问（Vercel有中国CDN节点）
- ✅ 手机、电脑都能正常浏览

---

## 📱 功能说明

| 功能 | 说明 |
|------|------|
| 时间粒度 | 日/周/月 三种视图切换 |
| 时间范围 | 自定义日期范围 或 近7天/30天/3月/全部 |
| 显示指标 | 结算金额、预估利润、利润率 可自由勾选 |
| 图表类型 | 折线图、柱状图、面积图 |
| KPI看板 | 累计金额、利润、利润率、日均、单日最高 |
| 数据表格 | 明细数据展示 |
| 实时刷新 | 点击"刷新数据"按钮立即从腾讯文档拉最新数据 |

---

## 🔄 数据更新说明

- **手动刷新**：点击右上角"刷新数据"按钮
- **自动更新**：WorkBuddy 已设置每日8:00自动拉取数据更新 `chart_data.json`
- **实时API**：配置Token后，每次访问都会实时从腾讯文档读取

---

## 🛠️ 本地预览

```bash
cd dashboard
npx serve . -p 3000
# 打开 http://localhost:3000
```
