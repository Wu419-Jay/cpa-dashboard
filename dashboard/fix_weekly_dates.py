"""
fix_weekly_dates.py
为 weekly 数据添加正确的 date 字段，解决跨月周（如 02月W5）排序问题

2026年每月第一天的星期：
  01月01日 → 星期四
  02月01日 → 星期日
  03月01日 → 星期日
  04月01日 → 星期三
  05月01日 → 星期五

每周的"代表日期"取该周中间的周几（周一到周四之间），
这样排序符合视觉上"周1 < 周2 < 月末W5 < 下月W1"的需求。
"""

import json
from datetime import date, timedelta

# 每月1日的星期（0=周一, 6=周日）
MONTH_START_WEEKDAY = {
    '01': 3,  # 01月01日 = 星期四
    '02': 6,  # 02月01日 = 星期日
    '03': 6,  # 03月01日 = 星期日
    '04': 2,  # 04月01日 = 星期三
    '05': 4,  # 05月01日 = 星期五
}

def get_week_date(month, week):
    """返回该周的大致中间日期（周一到周四之间）。"""
    m = month.zfill(2)
    start_weekday = MONTH_START_WEEKDAY.get(m, 0)

    # 每月第N周的第几天（以周一为基准）
    # 月份从1号开始，week 1可能从1号之前开始
    # W1 = 该月包含的第1周（以周一为起始）
    # 如果月首不是周一，W1从第一个周一算起
    days_since_first_monday = (7 - start_weekday) % 7

    # week_to_monday_offset: W1的周一距月首多少天
    if days_since_first_monday == 0:
        week1_monday = 1  # 月首就是周一
    else:
        week1_monday = 1 + days_since_first_monday  # 第一个周一

    # Wn的周一 = W1周一 + (n-1)*7
    monday_of_week = week1_monday + (week - 1) * 7
    # 取周中的某天（周一+2 = 周三），让排序合理
    mid_day = monday_of_week + 2

    # 修正：如果mid_day超出当月天数，截到月末
    month_days = {1: 31, 2: 28, 3: 31, 4: 30, 5: 31}.get(int(m), 30)
    mid_day = min(mid_day, month_days)

    return f"2026-{m}-{str(mid_day).zfill(2)}"

def main():
    with open('chart_data_full.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    for w in data['weekly']:
        m = w['month'].zfill(2)
        wk = w['week']
        w['date'] = get_week_date(m, wk)

    with open('chart_data_full.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("Weekly date fields added:")
    for w in data['weekly']:
        print(f"  {w['label']:10} month={w['month']} week={w['week']} date={w['date']}")

    # Copy to chart_data.json
    import shutil
    shutil.copy('chart_data_full.json', 'chart_data.json')
    print("\nchart_data.json updated.")

if __name__ == '__main__':
    main()
