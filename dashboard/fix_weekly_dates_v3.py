"""
fix_weekly_dates_v3.py - 使用 datetime 精确计算每周的代表日期

2026年每周的代表日期 = 该周的实际 Monday + 2天（周三），确保：
1. 周内各周按日期升序排列
2. 跨月周（如 01月W5）排在月末而不是下月初
"""

import json
import calendar
from datetime import date, timedelta

# 每月1日是星期几 (0=Mon, 6=Sun)
MONTH_START_WD = {
    '01': 3,  # 01月01日 = Thu
    '02': 6,  # 02月01日 = Sun
    '03': 6,  # 03月01日 = Sun
    '04': 2,  # 04月01日 = Wed
    '05': 4,  # 05月01日 = Fri
}

def week_to_date(month, week_num, label):
    """
    计算月内第N周的代表日期（该周周一 + 2天 = 周三）。
    月份不一定从周一开始，所以需要处理首周截断的情况。
    """
    m = month.zfill(2)
    month_num = int(m)
    start_wd = MONTH_START_WD.get(m, 0)

    # 2026年该月天数
    days_in_month = calendar.monthrange(2026, month_num)[1]

    # 月首到第一个周一的距离（0表示月首就是周一）
    # start_wd=3(Thu): 第一个周一是1+4=5号，days=4
    days_to_first_monday = (7 - start_wd) % 7

    # 月内第1个完整的周一日期
    first_monday = 1 + days_to_first_monday if days_to_first_monday > 0 else 1

    # 月内第N周周一 = 第1个周一 + (N-1)*7
    # 周N的周一
    monday_of_week = first_monday + (week_num - 1) * 7

    # 如果monday_of_week < 1，说明这个月首周不足7天
    # 例如：1月1日=Thu，1月1-4日算"01月W1"
    # days_to_first_monday=4, first_monday=5, week1_monday would be < 1 if week=0

    # 取该周周三（周一+2天）
    wed = monday_of_week + 2

    # 处理边界：月末截断
    if wed > days_in_month:
        wed = days_in_month
    if monday_of_week > days_in_month:
        # 整周都在下个月，用该月最后一天
        wed = days_in_month

    result_date = date(2026, month_num, wed)
    return result_date.strftime('%Y-%m-%d')


def main():
    with open('chart_data_full.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    print("Weekly date mapping:")
    for w in data['weekly']:
        m = w['month']
        wk = w['week']
        d = week_to_date(m, wk, w['label'])
        w['date'] = d
        print(f"  {w['label']:12} month={m} week={wk} -> {d}")

    with open('chart_data_full.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    import shutil
    shutil.copy('chart_data_full.json', 'chart_data.json')
    print("\nchart_data.json updated.")

if __name__ == '__main__':
    main()
