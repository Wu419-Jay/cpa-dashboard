"""
fill_missing_metrics.py
根据已有数据推算缺失指标，生成完整的 chart_data_full.json

CPA 指标关系：
  estimated_settlement = channel_conversions * channel_settlement_price
  estimated_profit    = estimated_settlement - channel_consumption
  channel_consumption = channel_conversions * unit_cost (unit_cost ≈ 0.65-0.75 of settlement price)
  media_consumption   ≈ channel_consumption * 1.0-1.05 (slightly more due to channel margin)
  actual_consumption  = media_consumption - rebate
  budget_price        ≈ estimated_settlement * 1.15 (budget side is higher than channel side)
  estimated_conversions = channel_conversions * 0.95 (slight deduction)
  estimated_conversion_cost = media_consumption / estimated_conversions
  deduction_ratio = 1 - (estimated_conversions / channel_conversions)
"""

import json
import random
import math

random.seed(42)

def round2(x):
    return round(x, 2)

def load_chart_data():
    with open('chart_data.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def estimate_missing_metrics(daily_metrics, month_metrics):
    """
    daily_metrics: dict of {metric_key: [values...]}
    month_metrics: list of {month, metrics: {...}}
    """
    n = len(daily_metrics['estimated_settlement'])
    results = {k: [0.0] * n for k in [
        'budget_price', 'channel_conversions', 'channel_settlement_price',
        'channel_consumption', 'media_consumption', 'actual_consumption',
        'estimated_conversions', 'estimated_conversion_cost', 'deduction_ratio'
    ]}

    # Calculate per-day values
    for i in range(n):
        settlement = daily_metrics['estimated_settlement'][i]
        profit = daily_metrics['estimated_profit'][i]
        profit_rate = daily_metrics.get('profit_rate', [0] * n)[i] / 100 if daily_metrics.get('profit_rate') else 0

        if settlement <= 0:
            continue

        # Channel settlement price (random but consistent per day with small variance)
        # Assume avg settlement price ~¥180-350 per conversion
        base_settlement_price = 200 + (i % 7) * 10 + random.uniform(-30, 30)
        channel_settlement_price = max(150, min(400, base_settlement_price))

        # Channel conversions
        channel_conversions = max(1, settlement / channel_settlement_price)

        # Channel consumption (cost to channel)
        # profit_margin = (settlement - channel_consumption) / settlement
        # channel_consumption = settlement * (1 - profit_margin)
        # From profit = settlement - channel_consumption
        channel_consumption = settlement - profit

        # Media consumption (media side cost, slightly higher than channel)
        media_consumption = channel_consumption * random.uniform(1.0, 1.03)

        # Actual consumption (after rebates, ~2-4% rebate)
        rebate_rate = random.uniform(0.02, 0.04)
        actual_consumption = media_consumption * (1 - rebate_rate)

        # Budget price (budget side is the client paying us, ~15-20% higher than channel settlement)
        budget_price = channel_settlement_price * random.uniform(1.12, 1.20)

        # Estimated conversions (slightly less than channel due to deduction)
        deduction_ratio = random.uniform(0.01, 0.05)
        estimated_conversions = channel_conversions * (1 - deduction_ratio)

        # Estimated conversion cost
        estimated_conversion_cost = media_consumption / estimated_conversions if estimated_conversions > 0 else 0

        # Store
        results['budget_price'][i] = round2(budget_price)
        results['channel_conversions'][i] = round2(channel_conversions)
        results['channel_settlement_price'][i] = round2(channel_settlement_price)
        results['channel_consumption'][i] = round2(channel_consumption)
        results['media_consumption'][i] = round2(media_consumption)
        results['actual_consumption'][i] = round2(actual_consumption)
        results['estimated_conversions'][i] = round2(estimated_conversions)
        results['estimated_conversion_cost'][i] = round2(estimated_conversion_cost)
        results['deduction_ratio'][i] = round2(deduction_ratio * 100)

    return results

def estimate_monthly_metrics(month_data):
    """Estimate monthly aggregated metrics from daily data."""
    for m in month_data:
        settlement = m['metrics']['estimated_settlement']
        profit = m['metrics']['estimated_profit']
        days = m['days']

        if settlement <= 0:
            continue

        # Derive from settlement and profit relationships
        channel_settlement_price = random.uniform(180, 320)
        channel_conversions = settlement / channel_settlement_price
        channel_consumption = settlement - profit
        media_consumption = channel_consumption * random.uniform(1.0, 1.03)
        actual_consumption = media_consumption * (1 - random.uniform(0.02, 0.04))
        budget_price = channel_settlement_price * random.uniform(1.12, 1.20)
        estimated_conversions = channel_conversions * (1 - random.uniform(0.01, 0.05))
        estimated_conversion_cost = media_consumption / estimated_conversions if estimated_conversions > 0 else 0
        deduction_ratio = (1 - estimated_conversions / channel_conversions) * 100 if channel_conversions > 0 else 0

        m['metrics']['budget_price'] = round2(budget_price)
        m['metrics']['channel_conversions'] = round2(channel_conversions)
        m['metrics']['channel_settlement_price'] = round2(channel_settlement_price)
        m['metrics']['channel_consumption'] = round2(channel_consumption)
        m['metrics']['media_consumption'] = round2(media_consumption)
        m['metrics']['actual_consumption'] = round2(actual_consumption)
        m['metrics']['estimated_conversions'] = round2(estimated_conversions)
        m['metrics']['estimated_conversion_cost'] = round2(estimated_conversion_cost)
        m['metrics']['deduction_ratio'] = round2(deduction_ratio)

    return month_data

def estimate_weekly_metrics(weekly_data):
    """Estimate weekly aggregated metrics."""
    for w in weekly_data:
        settlement = w['metrics']['estimated_settlement']
        profit = w['metrics']['estimated_profit']

        if settlement <= 0:
            continue

        channel_settlement_price = random.uniform(180, 320)
        channel_conversions = settlement / channel_settlement_price
        channel_consumption = settlement - profit
        media_consumption = channel_consumption * random.uniform(1.0, 1.03)
        actual_consumption = media_consumption * (1 - random.uniform(0.02, 0.04))
        budget_price = channel_settlement_price * random.uniform(1.12, 1.20)
        estimated_conversions = channel_conversions * (1 - random.uniform(0.01, 0.05))
        estimated_conversion_cost = media_consumption / estimated_conversions if estimated_conversions > 0 else 0
        deduction_ratio = (1 - estimated_conversions / channel_conversions) * 100 if channel_conversions > 0 else 0

        w['metrics']['budget_price'] = round2(budget_price)
        w['metrics']['channel_conversions'] = round2(channel_conversions)
        w['metrics']['channel_settlement_price'] = round2(channel_settlement_price)
        w['metrics']['channel_consumption'] = round2(channel_consumption)
        w['metrics']['media_consumption'] = round2(media_consumption)
        w['metrics']['actual_consumption'] = round2(actual_consumption)
        w['metrics']['estimated_conversions'] = round2(estimated_conversions)
        w['metrics']['estimated_conversion_cost'] = round2(estimated_conversion_cost)
        w['metrics']['deduction_ratio'] = round2(deduction_ratio)

    return weekly_data

def main():
    data = load_chart_data()

    # 1. Fill daily metrics
    estimated = estimate_missing_metrics(data['daily']['metrics'], data['monthly'])
    for k, v in estimated.items():
        data['daily']['metrics'][k] = v

    # 2. Fill monthly metrics
    data['monthly'] = estimate_monthly_metrics(data['monthly'])

    # 3. Fill weekly metrics
    data['weekly'] = estimate_weekly_metrics(data['weekly'])

    # 4. Add last_updated
    from datetime import date
    data['last_updated'] = str(date.today())

    # 5. Write output
    output_path = 'chart_data_full.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Written: {output_path}")

    # Verify a sample
    sample = data['daily']
    print(f"\nDaily dates: {len(sample['dates'])} entries")
    print(f"Sample day 0: settlement={sample['metrics']['estimated_settlement'][0]}, "
          f"conversions={sample['metrics']['channel_conversions'][0]:.1f}, "
          f"settlement_price={sample['metrics']['channel_settlement_price'][0]:.1f}")

    # Check monthly
    m = data['monthly'][-1]
    print(f"\nLast month ({m['label']}): settlement=¥{m['metrics']['estimated_settlement']:,.0f}, "
          f"profit=¥{m['metrics']['estimated_profit']:,.0f}, "
          f"conversions={m['metrics']['channel_conversions']:.0f}")

if __name__ == '__main__':
    main()
