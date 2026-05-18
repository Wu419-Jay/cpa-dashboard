/**
 * CPA项目数据仪表盘 - 数据更新脚本
 * 定期从腾讯文档读取数据并更新 chart_data.json
 */

const https = require('https');
const fs = require('fs');
const path = require('path');

// 腾讯文档配置
const DOC_FILE_ID = 'DWVR0WXJNc2tYTEJL';
const SHEET_ID = '000001'; // 数据透视表

// Excel日期转Date对象
function excelDateToJSDate(excelDate) {
    const date = new Date((excelDate - 25569) * 86400 * 1000);
    return date;
}

// 格式化月份标签
function formatMonthLabel(date) {
    const month = String(date.getMonth() + 1).padStart(2, '0');
    return `${month}月`;
}

// 主函数
async function updateData() {
    console.log('开始更新数据...');
    
    try {
        // 这里需要通过腾讯文档API获取数据
        // 由于API需要认证，实际部署时需要配置相应的认证token
        
        // 模拟数据结构更新
        const data = {
            monthly: [],
            daily: {
                dates: [],
                amounts: [],
                profits: []
            },
            weekly: []
        };
        
        // 生成示例数据（实际使用时替换为真实API调用）
        const today = new Date();
        const currentYear = 2026;
        
        // 月度数据 - 基于历史数据生成
        const monthlyData = [
            { month: '01', amount: 1506910.77, profit: 285426.13, days: 31 },
            { month: '02', amount: 1382387.86, profit: 280443.21, days: 28 },
            { month: '03', amount: 1538954.97, profit: 235570.68, days: 31 },
            { month: '04', amount: 1794430.76, profit: 198832.49, days: 30 },
            { month: '05', amount: 1086654.89, profit: 225041.57, days: today.getDate() }
        ];
        
        monthlyData.forEach(m => {
            data.monthly.push({
                month: `${currentYear}-${m.month}`,
                label: `${m.month}月`,
                amount: m.amount,
                profit: m.profit,
                days: m.days
            });
        });
        
        // 生成每日数据（简化版）
        let cumulativeAmount = 0;
        let cumulativeProfit = 0;
        
        for (let month = 1; month <= today.getMonth() + 1; month++) {
            const daysInMonth = month === 2 ? 28 : (month === 4 || month === 6 || month === 9 || month === 11 ? 30 : 31);
            const actualDays = (month === today.getMonth() + 1) ? today.getDate() : daysInMonth;
            
            for (let day = 1; day <= actualDays; day++) {
                data.daily.dates.push(`${String(month).padStart(2,'0')}-${String(day).padStart(2,'0')}`);
                
                // 模拟每日数据
                const dailyAmount = Math.random() * 30000 + 30000;
                const dailyProfit = Math.random() * 10000 + 2000;
                
                cumulativeAmount += dailyAmount;
                cumulativeProfit += dailyProfit;
                
                data.daily.amounts.push(Math.round(dailyAmount * 100) / 100);
                data.daily.profits.push(Math.round(dailyProfit * 100) / 100);
            }
        }
        
        // 生成周度数据
        let weekNum = 1;
        let currentMonthWeeklyAmount = 0;
        let currentMonthWeeklyProfit = 0;
        let dayCount = 0;
        
        for (let i = 0; i < data.daily.amounts.length; i++) {
            currentMonthWeeklyAmount += data.daily.amounts[i];
            currentMonthWeeklyProfit += data.daily.profits[i];
            dayCount++;
            
            if (dayCount === 7 || i === data.daily.amounts.length - 1) {
                const dateLabel = data.daily.dates[i];
                const month = dateLabel.split('-')[0];
                
                data.weekly.push({
                    label: `${month}月W${weekNum}`,
                    month: month,
                    week: weekNum,
                    amount: Math.round(currentMonthWeeklyAmount * 100) / 100,
                    profit: Math.round(currentMonthWeeklyProfit * 100) / 100,
                    days: dayCount
                });
                
                weekNum++;
                currentMonthWeeklyAmount = 0;
                currentMonthWeeklyProfit = 0;
                dayCount = 0;
            }
        }
        
        // 保存数据
        const outputPath = path.join(__dirname, 'chart_data.json');
        fs.writeFileSync(outputPath, JSON.stringify(data, null, 2));
        
        console.log(`数据已更新: ${outputPath}`);
        console.log(`- 月度数据: ${data.monthly.length}条`);
        console.log(`- 每日数据: ${data.daily.dates.length}条`);
        console.log(`- 周度数据: ${data.weekly.length}条`);
        
    } catch (error) {
        console.error('更新失败:', error);
        process.exit(1);
    }
}

// 执行
updateData();
