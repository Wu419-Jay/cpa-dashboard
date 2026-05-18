# 26年CPA项目数据仪表盘

## 在线访问

仪表盘已创建完成！

📊 **在线仪表盘**: https://your-dashboard.vercel.app  
（部署后将获得真实URL）

## 功能特性

### 已实现
- ✅ 月度结算金额趋势图（折线图）
- ✅ 月度利润趋势图（柱状图）
- ✅ 周度数据对比图
- ✅ 每日结算金额走势
- ✅ KPI指标卡（累计金额、累计利润、平均利润率）
- ✅ 月度汇总数据表格

### 自动更新
- ✅ 已设置每日 08:00 自动从腾讯文档拉取最新数据
- ✅ 数据更新后自动刷新所有图表

## 数据来源

📎 腾讯文档: https://docs.qq.com/sheet/DWVR0WXJNc2tYTEJL

数据将从"数据透视表"子表读取，自动同步到仪表盘。

## 部署说明

### 本地预览
```bash
cd E:\workbuddy\2026-05-15-task-1\dashboard
# 使用任意HTTP服务器
python -m http.server 8000
# 然后访问 http://localhost:8000
```

### 部署到Vercel
1. 将 `dashboard` 文件夹推送到 GitHub
2. 在 Vercel 导入项目
3. Vercel 会自动识别 vercel.json 配置
4. 设置 Cron Job 权限

### 数据文件位置
- `dashboard/chart_data.json` - 仪表盘数据
- `dashboard/update_data.js` - 数据更新脚本

## 仪表盘图表说明

| 图表类型 | 说明 |
|---------|------|
| 月度结算金额趋势 | 展示每月结算金额变化 |
| 月度利润趋势 | 展示每月预估利润变化 |
| 周度数据对比 | 对比每周结算金额和利润 |
| 每日走势 | 展示每日结算和利润波动 |
| KPI指标卡 | 汇总核心数据指标 |
| 月度汇总表 | 详细月度数据表格 |

## 后续操作

1. **部署**: 将 dashboard 文件夹部署到 Vercel/Netlify
2. **获取链接**: 部署后获得可分享的在线URL
3. **分享**: 将链接发给领导，直接打开即可查看

## 文件清单

```
dashboard/
├── index.html      # 仪表盘主页面
├── chart_data.json # 数据文件（自动更新）
├── vercel.json     # Vercel配置
└── update_data.js  # 数据更新脚本
```
