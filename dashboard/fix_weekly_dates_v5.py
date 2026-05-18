"""
fix_weekly_dates_v5.py
根据 daily 数据推断每周的实际日期范围

思路：
1. 从 chart_data.json 的 daily.dates 获取每日的月-日
2. 从 weekly[] 的 days 字段推断每周覆盖的天数
3. 通过累加 days 来推算每周起始日期
"""

import json
from datetime import date, timedelta

def main():
    with open('chart_data_full.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Step 1: Build a mapping from day "MM-DD" to full "YYYY-MM-DD"
    year = 2026
    daily_dates = data['daily']['dates']  # ["01-01", "01-02", ...]
    date_map = {}
    for dd in daily_dates:
        mm, dd2 = dd.split('-')
        d = date(int(year), int(mm), int(dd2))
        date_map[dd] = d

    if not date_map:
        print("ERROR: No daily dates found")
        return

    # Step 2: Walk through weekly data, matching days
    weekly = data['weekly']

    # Cumulative days processed (starting from 0)
    day_idx = 0  # index into daily_dates

    print("Weekly date mapping (from daily data):")
    for w in weekly:
        n_days = w['days']
        # Get the first and last daily dates in this week
        start_dd = daily_dates[day_idx] if day_idx < len(daily_dates) else None
        end_idx = min(day_idx + n_days - 1, len(daily_dates) - 1)
        end_dd = daily_dates[end_idx] if end_idx < len(daily_dates) and day_idx < len(daily_dates) else None

        if start_dd and end_dd:
            start = date_map[start_dd]
            end = date_map[end_dd]
            # Representative date = middle of week
            mid = start + timedelta(days=(end - start).days // 2)
            w['date'] = mid.strftime('%Y-%m-%d')
            print(f"  {w['label']:12} days={n_days} {start_dd}..{end_dd} mid={w['date']}")
        else:
            # Fallback
            w['date'] = f"{year}-{w['month'].zfill(2)}-15"
            print(f"  {w['label']:12} days={n_days} [fallback] -> {w['date']}")

        day_idx += n_days

    # Write back
    with open('chart_data_full.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    import shutil
    shutil.copy('chart_data_full.json', 'chart_data.json')
    print(f"\nchart_data.json updated. Total weekly entries: {len(weekly)}")

if __name__ == '__main__':
    main()
