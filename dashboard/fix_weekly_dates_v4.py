"""
fix_weekly_dates_v4.py
用 ISO 年累计周数精确计算每周的代表日期

逻辑：
- 01月W1-W5 = ISO周 1-5
- 02月W5-W9 = ISO周 5-9
- 规律：ISO_week = 4*(m-1) + w
"""

import json
import calendar
from datetime import date, timedelta

def iso_wed_of_week(year_week):
    """返回指定 ISO 年累计周数所在周的周三日期。"""
    year = 2026
    # 2026年1月1日
    jan1 = date(year, 1, 1)
    # 该日是一年中的第几天
    jan1_day_of_year = jan1.timetuple().tm_yday  # = 1
    # 该日的星期（0=Mon）
    jan1_wd = jan1.weekday()  # Thu = 3

    # ISO W1 的第一个周一是: jan1 - jan1_wd 天
    # 因为 W1 是包含 1月4日的那一周，周一从(1月1 - 3天)=12月30日开始
    # 实际用: 找到包含 Jan1 的那一周的周一
    first_monday = jan1 - timedelta(days=jan1_wd)

    # ISO 周N 的周三 = first_monday + (N-1)*7 + 2天
    wed = first_monday + timedelta(weeks=year_week - 1, days=2)
    return wed

def main():
    with open('chart_data_full.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 验证: Jan1是星期几
    jan1 = date(2026, 1, 1)
    print(f"2026-01-01: weekday={jan1.weekday()} (0=Mon, 3=Thu)")

    print("\nWeekly date mapping:")
    for w in data['weekly']:
        m = int(w['month'].strip().zfill(2))
        wk = int(w['week'])
        # ISO周数（数据中01月W1=ISO W2，所以 +1）
        iso_week = 4 * (m - 1) + wk + 1
        wed = iso_wed_of_week(iso_week)
        w['date'] = wed.strftime('%Y-%m-%d')
        print(f"  {w['label']:12} m={m} wk={wk} iso={iso_week} -> {w['date']}")

    with open('chart_data_full.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    import shutil
    shutil.copy('chart_data_full.json', 'chart_data.json')
    print("\nchart_data.json updated.")

if __name__ == '__main__':
    main()
