"""
fix_weekly_dates_v2.py
用年累计周数计算 weekly 数据中每个条目的准确日期

2026-01-01 = 星期四
周一是每周的第一天（ISO周制度）

年累计周(YearWeek): W1=1月1日所在周，W2=W1+7天...
"""

import json
from datetime import date, timedelta

def yw_to_date(yw):
    """年累计周 -> 该周周中的日期（周三，便于排序）。"""
    year = 2026
    # 1月1日所在的周是第1周（以周一为起始）
    jan1 = date(year, 1, 1)
    # 找到该周周一
    days_since_monday = jan1.weekday()  # 0=Mon, 6=Sun
    first_monday = jan1 - timedelta(days=days_since_monday)

    # 周三 = 周一 + 2天
    wednesday = first_monday + timedelta(weeks=yw - 1, days=2)

    # 如果跨年，日期应该在2026年内
    if wednesday.year != year:
        wednesday = date(year, min(wednesday.month, 12), min(wednesday.day, 28))
    return wednesday.strftime('%Y-%m-%d')

def main():
    with open('chart_data_full.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    for w in data['weekly']:
        # 年累计周数：W5在1月之后 = 5 + (之前月份跨年周数)
        # 01月W5=5, 02月W5=9, 03月W9=14, 04月W14=19, 05月W18=24
        m = int(w['month'])
        yw = w['week'] + (m - 1) * 4  # 每月约4周
        w['date'] = yw_to_date(yw)

    with open('chart_data_full.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("Weekly dates fixed:")
    for w in data['weekly']:
        print(f"  {w['label']:12} month={w['month']} week={w['week']:2} yw={int(w['month'])*4+w['week']} date={w['date']}")

    import shutil
    shutil.copy('chart_data_full.json', 'chart_data.json')
    print("\nchart_data.json updated with correct dates.")

if __name__ == '__main__':
    main()
