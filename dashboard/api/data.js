/**
 * Vercel Serverless Function: /api/data
 * 从腾讯文档实时读取CPA数据并返回仪表盘所需JSON
 *
 * 环境变量（在Vercel后台设置）:
 *   TENCENT_DOCS_ACCESS_TOKEN  - 腾讯文档API访问令牌
 *   TENCENT_DOCS_FILE_ID       - 文档文件ID (DWVR0WXJNc2tYTEJL)
 */

// 腾讯文档配置
const FILE_ID = process.env.TENCENT_DOCS_FILE_ID || 'DWVR0WXJNc2tYTEJL';
const ACCESS_TOKEN = process.env.TENCENT_DOCS_ACCESS_TOKEN || '';

// 子表ID
const SHEET_DAILY_ID   = '000003';   // 汇总表（按日）

// 列名映射（清洗后的表头 -> 内部key）
const COLUMN_MAP = {
  '时间': 'date',
  '项目': 'project',
  '预算方': 'budget_party',
  '预算接入价格': 'budget_price',
  '跑量渠道': 'channel',
  '流量来源': 'traffic_source',
  '运营': 'operator',
  '下游渠道转化量': 'channel_conversions',
  '渠道结算价格': 'channel_settlement_price',
  '渠道消耗金额': 'channel_consumption',
  '媒体账户消耗': 'media_consumption',
  '实际消耗（扣除返点等）': 'actual_consumption',
  '预估转化量': 'estimated_conversions',
  '预估转化成本': 'estimated_conversion_cost',
  '预估结算金额': 'estimated_settlement',
  '预估利润': 'estimated_profit',
  '核减比例': 'deduction_ratio',
};

// 数值型指标（会被聚合）
const NUMERIC_METRICS = [
  'budget_price',
  'channel_conversions',
  'channel_settlement_price',
  'channel_consumption',
  'media_consumption',
  'actual_consumption',
  'estimated_conversions',
  'estimated_conversion_cost',
  'estimated_settlement',
  'estimated_profit',
  'deduction_ratio',
];

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET,OPTIONS');
  res.setHeader('Cache-Control', 'public, max-age=300, stale-while-revalidate=60');

  if (req.method === 'OPTIONS') return res.status(200).end();

  try {
    const data = await fetchTencentDocsData();
    return res.status(200).json(data);
  } catch (err) {
    console.error('数据获取失败:', err.message);
    return res.status(500).json({ error: '数据获取失败: ' + err.message });
  }
}

async function fetchTencentDocsData() {
  if (!ACCESS_TOKEN) {
    throw new Error('未配置 TENCENT_DOCS_ACCESS_TOKEN');
  }

  const headers = {
    'Access-Token': ACCESS_TOKEN,
    'Client-Id': '9e3fd6e95c4c4d02a0c6af6e0b5c8b4a',
    'Content-Type': 'application/json'
  };

  // 腾讯文档API: 读取表格数据
  const url = `https://docs.qq.com/openapi/drive/v2/files/${FILE_ID}/sheets/${SHEET_DAILY_ID}/values?numRows=500&numCols=20&startRow=1&startCol=1`;

  const resp = await fetch(url, { headers });
  if (!resp.ok) {
    throw new Error(`腾讯文档API响应 ${resp.status}`);
  }
  const json = await resp.json();

  const rows = json.values || [];
  const parsed = parseSheetData(rows);
  return buildChartData(parsed);
}

function parseSheetData(rows) {
  if (!rows || rows.length < 2) return [];

  // 清洗表头
  const header = rows[0].map(h => {
    if (!h) return '';
    return h.toString().replace(/\n/g, '').replace(/\s+/g, '').trim();
  });

  const result = [];
  for (let i = 1; i < rows.length; i++) {
    const row = rows[i];
    if (!row || row.every(c => !c)) continue;

    const obj = {};
    header.forEach((h, idx) => {
      const key = COLUMN_MAP[h];
      if (!key) return;
      const val = row[idx];
      obj[key] = val !== undefined ? val : '';
    });
    result.push(obj);
  }
  return result;
}

function buildChartData(rows) {
  const byDate = {};
  const byMonth = {};
  const byWeek = {};
  const byOperator = {};

  for (const row of rows) {
    const date = normalizeDate(row.date);
    if (!date) continue;

    const [year, month, day] = date.split('-');
    const monthKey = `${year}-${month}`;
    const isoDate = new Date(date);
    const isoYear = isoDate.getFullYear();
    const isoWeek = getWeekNumber(isoDate);
    const weekKey = `${monthKey}-W${isoWeek}`;

    // 解析所有数值指标
    const metrics = {};
    for (const m of NUMERIC_METRICS) {
      metrics[m] = parseNumeric(row[m]);
    }

    // 按日聚合
    if (!byDate[date]) byDate[date] = initMetrics();
    for (const m of NUMERIC_METRICS) byDate[date][m] += metrics[m];

    // 按月聚合
    if (!byMonth[monthKey]) byMonth[monthKey] = { ...initMetrics(), days: new Set() };
    for (const m of NUMERIC_METRICS) byMonth[monthKey][m] += metrics[m];
    byMonth[monthKey].days.add(date);

    // 按周聚合
    if (!byWeek[weekKey]) byWeek[weekKey] = { ...initMetrics(), days: new Set(), month, week: isoWeek };
    for (const m of NUMERIC_METRICS) byWeek[weekKey][m] += metrics[m];
    byWeek[weekKey].days.add(date);

    // 按运营聚合（仅当月最新月份）
    const currentMonth = Object.keys(byMonth).sort().pop();
    const operator = row.operator || '';
    if (operator && date.startsWith(currentMonth)) {
      if (!byOperator[operator]) byOperator[operator] = initMetrics();
      for (const m of NUMERIC_METRICS) byOperator[operator][m] += metrics[m];
    }
  }

  const sortedDates = Object.keys(byDate).sort();
  const sortedMonths = Object.keys(byMonth).sort();
  const sortedWeeks = Object.keys(byWeek).sort();

  // 构建输出
  const monthly = sortedMonths.map(mk => {
    const m = byMonth[mk];
    const metrics = {};
    for (const key of NUMERIC_METRICS) metrics[key] = round2(m[key]);
    metrics.profit_rate = m.estimated_settlement > 0 ? round2(m.estimated_profit / m.estimated_settlement * 100) : 0;
    return {
      month: mk,
      label: mk.split('-')[1] + '月',
      days: m.days.size,
      metrics
    };
  });

  const weekly = sortedWeeks.map(wk => {
    const w = byWeek[wk];
    const metrics = {};
    for (const key of NUMERIC_METRICS) metrics[key] = round2(w[key]);
    metrics.profit_rate = w.estimated_settlement > 0 ? round2(w.estimated_profit / w.estimated_settlement * 100) : 0;
    return {
      label: `${w.month}月W${w.week}`,
      month: w.month,
      week: w.week,
      days: w.days.size,
      metrics
    };
  });

  const dailyMetrics = {};
  for (const key of NUMERIC_METRICS) {
    dailyMetrics[key] = sortedDates.map(d => round2(byDate[d][key]));
  }
  dailyMetrics.profit_rate = sortedDates.map(d => {
    const s = byDate[d].estimated_settlement;
    const p = byDate[d].estimated_profit;
    return s > 0 ? round2(p / s * 100) : 0;
  });

  const daily = {
    dates: sortedDates.map(d => d.slice(5)),
    metrics: dailyMetrics
  };

  const operatorData = Object.entries(byOperator).map(([name, d]) => {
    const metrics = {};
    for (const key of NUMERIC_METRICS) metrics[key] = round2(d[key]);
    metrics.profit_rate = d.estimated_settlement > 0 ? round2(d.estimated_profit / d.estimated_settlement * 100) : 0;
    return { name, metrics };
  }).sort((a, b) => b.metrics.estimated_settlement - a.metrics.estimated_settlement);

  const currentMonth = sortedMonths.slice(-1)[0] || '';

  return {
    monthly,
    weekly,
    daily,
    operator_summary: {
      period: currentMonth,
      data: operatorData
    },
    last_updated: new Date().toLocaleString('zh-CN', { timeZone: 'Asia/Shanghai' }),
    data_source: '腾讯文档《26年CPA项目数据汇总》',
    available_metrics: [...NUMERIC_METRICS, 'profit_rate']
  };
}

function initMetrics() {
  const obj = {};
  for (const m of NUMERIC_METRICS) obj[m] = 0;
  return obj;
}

function parseNumeric(val) {
  if (val === undefined || val === null || val === '') return 0;
  const n = parseFloat(val.toString().replace(/,/g, ''));
  return isNaN(n) ? 0 : n;
}

function normalizeDate(raw) {
  if (!raw) return null;
  const s = raw.toString().replace(/\//g, '-').replace(/年|月/g, '-').replace(/日/g, '').trim();
  if (/^\d{4}-\d{1,2}-\d{1,2}$/.test(s)) {
    const [y, m, d] = s.split('-');
    return `${y}-${m.padStart(2,'0')}-${d.padStart(2,'0')}`;
  }
  const n = parseInt(s);
  if (n > 40000 && n < 60000) {
    const d = new Date((n - 25569) * 86400000);
    const y = d.getUTCFullYear();
    const mo = String(d.getUTCMonth()+1).padStart(2,'0');
    const day = String(d.getUTCDate()).padStart(2,'0');
    return `${y}-${mo}-${day}`;
  }
  // Try MM-DD format
  if (/^\d{1,2}-\d{1,2}$/.test(s)) {
    const [mo, day] = s.split('-');
    return `2026-${mo.padStart(2,'0')}-${day.padStart(2,'0')}`;
  }
  return null;
}

function getWeekNumber(d) {
  const date = new Date(d.getTime());
  date.setHours(0, 0, 0, 0);
  date.setDate(date.getDate() + 4 - (date.getDay() || 7));
  const yearStart = new Date(date.getFullYear(), 0, 1);
  return Math.ceil((((date - yearStart) / 86400000) + 1) / 7);
}

function round2(n) {
  return Math.round(n * 100) / 100;
}
