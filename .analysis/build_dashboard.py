from pathlib import Path
import json
import re
from collections import OrderedDict

root = Path(r'c:\Users\gavir\OneDrive\Documentos\IA\Paradise\informes financieros\InformesFinancierosParadise')
source_json = root / 'documentos FINANCIEROS' / 'analisis_pdfs.json'
out_file = root / 'dashboard_financiero.html'

months_es = {
    'ENERO': 'Enero', 'FEBRERO': 'Febrero', 'MARZO': 'Marzo', 'ABRIL': 'Abril',
    'MAYO': 'Mayo', 'JUNIO': 'Junio', 'JULIO': 'Julio', 'AGOSTO': 'Agosto',
    'SEPTIEMBRE': 'Septiembre', 'OCTUBRE': 'Octubre', 'NOVIEMBRE': 'Noviembre', 'DICIEMBRE': 'Diciembre'
}

month_index = {name: i+1 for i, name in enumerate(['ENERO','FEBRERO','MARZO','ABRIL','MAYO','JUNIO','JULIO','AGOSTO','SEPTIEMBRE','OCTUBRE','NOVIEMBRE','DICIEMBRE'])}


def parse_number(value):
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    s = s.replace('(', '-').replace(')', '')
    s = s.replace(' ', '')
    if ',' in s:
        s = s.replace('.', '').replace(',', '.')
    else:
        s = s.replace('.', '')
        if re.fullmatch(r'-?\d{3,}', s):
            if len(s) > 2:
                s = s[:-2] + '.' + s[-2:]
    try:
        return float(s)
    except Exception:
        return None


def fmt_currency(value):
    if value is None:
        return 'No disponible'
    return f'${value:,.0f}'


def fmt_number(value):
    if value is None:
        return 'No disponible'
    return f'{value:,.2f}'


def trend_icon(value):
    if value is None:
        return '↔'
    if value > 0:
        return '▲'
    if value < 0:
        return '▼'
    return '↔'


def trend_class(value):
    if value is None:
        return 'neutral'
    if value > 0:
        return 'positive'
    if value < 0:
        return 'negative'
    return 'neutral'


raw = json.loads(source_json.read_text(encoding='utf-8'))
selected = []
for item in raw:
    path = item.get('file', '')
    if not path:
        continue
    lower_path = path.lower()
    if 'pyg' not in lower_path and 'resultado' not in lower_path:
        continue
    if '2025' not in path and '2026' not in path:
        continue
    if '/mensual ' in path.lower() or '/mensual' in path.lower():
        continue
    values = item.get('values', {})
    if not values:
        continue
    # Extract year from path or filename
    year = None
    for y in ['2025','2026']:
        if y in path:
            year = int(y)
            break
    # Extract month from filename
    month_name = None
    for key in month_index:
        if key in path.upper():
            month_name = key
            break
    if not month_name:
        continue
    row = {
        'label': f'{months_es[month_name]} {year}',
        'year': year,
        'month': month_name,
        'month_order': month_index[month_name],
        'cost_of_sales': parse_number(values.get('COSTO DE VENTAS')),
        'operating_expenses': parse_number(values.get('GASTOS OPERACIONALES')),
        'operating_result': parse_number(values.get('UTILIDAD OPERACIONAL')),
        'other_expenses': parse_number(values.get('OTROS GASTOS')),
        'other_income': parse_number(values.get('OTROS INGRESOS')),
        'source': Path(path).name,
    }
    row['total_expenses'] = row['cost_of_sales'] + row['operating_expenses'] + row['other_expenses']
    selected.append(row)

selected.sort(key=lambda r: (r['year'], r['month_order']))

# Build annual totals for the periods present
annual_totals = OrderedDict()
for row in selected:
    annual_totals.setdefault(row['year'], {'cost_of_sales': 0, 'operating_expenses': 0, 'operating_result': 0, 'other_expenses': 0, 'total_expenses': 0, 'records': []})
    yearly = annual_totals[row['year']]
    yearly['cost_of_sales'] += row['cost_of_sales'] or 0
    yearly['operating_expenses'] += row['operating_expenses'] or 0
    yearly['operating_result'] += row['operating_result'] or 0
    yearly['other_expenses'] += row['other_expenses'] or 0
    yearly['total_expenses'] += row['total_expenses'] or 0
    yearly['records'].append(row)

# Calculate monthly comparison vs previous period in the combined series
monthly_changes = []
for idx, row in enumerate(selected):
    if idx == 0:
        prev = None
    else:
        prev = selected[idx-1]
    change = None
    pct = None
    if prev and row['operating_result'] is not None and prev['operating_result'] is not None:
        change = row['operating_result'] - prev['operating_result']
        pct = (change / prev['operating_result']) * 100 if prev['operating_result'] else None
    monthly_changes.append({'row': row, 'change': change, 'pct': pct})

# Calculate participation by expense category across all available data
expense_categories = [
    ('Costo de ventas', 'cost_of_sales'),
    ('Gastos operacionales', 'operating_expenses'),
    ('Otros gastos', 'other_expenses'),
]
participation = []
expense_total = sum((sum(r[c] or 0 for r in selected) for _, c in expense_categories))
for name, key in expense_categories:
    total_value = sum((r[key] or 0 for r in selected))
    percentage = (total_value / expense_total * 100) if expense_total else 0
    participation.append({'name': name, 'value': total_value, 'percentage': percentage})

# Year-over-year variation for categories
category_yoY = []
for name, key in expense_categories:
    v2025 = annual_totals.get(2025, {}).get(key, 0) or 0
    v2026 = annual_totals.get(2026, {}).get(key, 0) or 0
    change = v2026 - v2025 if v2025 else None
    pct = (change / v2025 * 100) if v2025 else None
    category_yoY.append({'name': name, 'v2025': v2025, 'v2026': v2026, 'change': change, 'pct': pct})

# Best and worst months
best = max(selected, key=lambda r: (r['operating_result'] or float('-inf')))
worst = min(selected, key=lambda r: (r['operating_result'] or float('inf')))

# Semestral analysis (available months only)
semesters = OrderedDict()
for year in sorted({r['year'] for r in selected}):
    records = [r for r in selected if r['year'] == year]
    first_half = [r for r in records if r['month_order'] <= 6]
    second_half = [r for r in records if r['month_order'] > 6]
    sem = {
        'year': year,
        'first_half': {'records': first_half, 'total_expenses': sum((r['total_expenses'] or 0) for r in first_half), 'operating_result': sum((r['operating_result'] or 0) for r in first_half)},
        'second_half': {'records': second_half, 'total_expenses': sum((r['total_expenses'] or 0) for r in second_half), 'operating_result': sum((r['operating_result'] or 0) for r in second_half)},
    }
    sem['difference'] = sem['second_half']['operating_result'] - sem['first_half']['operating_result']
    sem['pct'] = (sem['difference'] / sem['first_half']['operating_result'] * 100) if sem['first_half']['operating_result'] else None
    semesters[year] = sem

# Executive narrative based on actual values
narrative = []
if annual_totals.get(2025) and annual_totals.get(2026):
    diff = annual_totals[2026]['operating_result'] - annual_totals[2025]['operating_result']
    pct = (diff / annual_totals[2025]['operating_result'] * 100) if annual_totals[2025]['operating_result'] else None
    narrative.append(f'El resultado operacional acumulado de {2025} fue {fmt_currency(annual_totals[2025]["operating_result"])} y el de {2026} fue {fmt_currency(annual_totals[2026]["operating_result"])}. La variación fue {fmt_currency(diff)} ({fmt_number(pct) if pct is not None else "No disponible"}%).')
else:
    narrative.append('No fue posible comparar años completos con los datos disponibles en los PDF procesados.')

# The main source values may be in millions; keep them as-is from parsed PDF values.
# Embed a compact data payload for the page.
page_data = {
    'periods': [
        {
            'label': r['label'],
            'year': r['year'],
            'month': r['month'],
            'cost_of_sales': r['cost_of_sales'],
            'operating_expenses': r['operating_expenses'],
            'operating_result': r['operating_result'],
            'other_expenses': r['other_expenses'],
            'other_income': r['other_income'],
            'total_expenses': r['total_expenses'],
            'source': r['source'],
        }
        for r in selected
    ],
    'annual_totals': {
        str(year): {
            'cost_of_sales': vals['cost_of_sales'],
            'operating_expenses': vals['operating_expenses'],
            'operating_result': vals['operating_result'],
            'other_expenses': vals['other_expenses'],
            'total_expenses': vals['total_expenses'],
        }
        for year, vals in annual_totals.items()
    },
    'monthly_changes': [
        {
            'label': m['row']['label'],
            'change': m['change'],
            'pct': m['pct'],
        }
        for m in monthly_changes
    ],
    'participation': participation,
    'category_yoY': category_yoY,
    'best_period': {'label': best['label'], 'value': best['operating_result']},
    'worst_period': {'label': worst['label'], 'value': worst['operating_result']},
    'semesters': {
        str(year): {
            'first_half': {'operating_result': values['first_half']['operating_result'], 'total_expenses': values['first_half']['total_expenses']},
            'second_half': {'operating_result': values['second_half']['operating_result'], 'total_expenses': values['second_half']['total_expenses']},
            'difference': values['difference'],
            'pct': values['pct'],
        }
        for year, values in semesters.items()
    },
    'narrative': narrative,
}

html = f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Dashboard Financiero Ejecutivo</title>
  <style>
    :root {{
      --bg: #0f172a;
      --panel: #111827;
      --panel-2: #1f2937;
      --text: #e5e7eb;
      --muted: #94a3b8;
      --border: #334155;
      --green: #34d399;
      --red: #f87171;
      --blue: #60a5fa;
      --amber: #fbbf24;
      --violet: #a78bfa;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", Roboto, Arial, sans-serif;
      background: linear-gradient(135deg, #020617 0%, #0f172a 100%);
      color: var(--text);
      line-height: 1.5;
    }}
    .wrap {{ max-width: 1400px; margin: 0 auto; padding: 24px; }}
    .hero {{ background: linear-gradient(135deg, rgba(96,165,250,.16), rgba(52,211,153,.12)); border: 1px solid var(--border); border-radius: 24px; padding: 24px; margin-bottom: 20px; }}
    .hero h1 {{ margin: 0 0 8px; font-size: 2rem; }}
    .hero p {{ margin: 0; color: var(--muted); max-width: 900px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; margin-bottom: 20px; }}
    .card {{ background: rgba(17,24,39,.92); border: 1px solid var(--border); border-radius: 18px; padding: 16px; box-shadow: 0 10px 30px rgba(2,6,23,.2); }}
    .kpi {{ display: flex; flex-direction: column; gap: 8px; }}
    .kpi .label {{ color: var(--muted); font-size: .9rem; }}
    .kpi .value {{ font-size: 1.4rem; font-weight: 700; }}
    .kpi .meta {{ display: flex; justify-content: space-between; align-items: center; color: var(--muted); font-size: .85rem; }}
    .positive {{ color: var(--green); }}
    .negative {{ color: var(--red); }}
    .neutral {{ color: var(--amber); }}
    .section-title {{ font-size: 1.1rem; margin: 0 0 10px; font-weight: 700; }}
    .chart-card {{ margin-bottom: 20px; }}
    .chart-card svg {{ width: 100%; height: 320px; display: block; }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; min-width: 720px; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ color: var(--muted); font-weight: 600; font-size: .8rem; text-transform: uppercase; letter-spacing: .08em; }}
    .pill {{ display: inline-block; padding: 4px 8px; border-radius: 999px; font-size: .75rem; background: rgba(96,165,250,.16); color: #bfdbfe; }}
    .stat-list {{ display: grid; gap: 10px; }}
    .stat-item {{ display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid var(--border); }}
    .small {{ font-size: .9rem; color: var(--muted); }}
    .legend {{ display: flex; gap: 12px; flex-wrap: wrap; margin-top: 8px; color: var(--muted); font-size: .9rem; }}
    .legend span {{ display: inline-flex; align-items: center; gap: 8px; }}
    .dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; }}
    .note {{ color: var(--muted); margin-top: 10px; font-size: .9rem; }}
    @media (max-width: 720px) {{
      .wrap {{ padding: 14px; }}
      .hero h1 {{ font-size: 1.45rem; }}
      .chart-card svg {{ height: 260px; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <section class="hero">
      <h1>Dashboard Financiero Ejecutivo</h1>
      <p>Resumen operativo elaborado exclusivamente con los valores extraídos de los archivos PYG de la carpeta documental. Se muestran indicadores, comparativos y hallazgos basados en la información disponible.</p>
    </section>

    <section class="grid" id="kpis"></section>

    <section class="card chart-card">
      <h2 class="section-title">Tendencia del resultado operacional</h2>
      <div id="line-chart"></div>
      <div class="legend">
        <span><i class="dot" style="background: var(--blue);"></i> Resultado operacional</span>
        <span><i class="dot" style="background: var(--green);"></i> Tendencia favorable</span>
      </div>
    </section>

    <section class="grid">
      <div class="card chart-card">
        <h2 class="section-title">Comparativo anual</h2>
        <div id="bar-chart"></div>
      </div>
      <div class="card chart-card">
        <h2 class="section-title">Participación por rubro</h2>
        <div id="donut-chart"></div>
      </div>
    </section>

    <section class="grid">
      <div class="card">
        <h2 class="section-title">Variación mes a mes</h2>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Periodo</th><th>Diferencia</th><th>%</th><th>Comportamiento</th></tr>
            </thead>
            <tbody id="monthly-table"></tbody>
          </table>
        </div>
      </div>
      <div class="card">
        <h2 class="section-title">Hallazgos ejecutivos</h2>
        <div id="insights" class="stat-list"></div>
      </div>
    </section>

    <section class="grid">
      <div class="card">
        <h2 class="section-title">Semestres</h2>
        <div id="semesters"></div>
      </div>
      <div class="card">
        <h2 class="section-title">Ranking de rubros</h2>
        <div id="ranking"></div>
      </div>
    </section>

    <section class="card">
      <h2 class="section-title">Detalle de periodos analizados</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Periodo</th><th>Costo de ventas</th><th>Gastos operacionales</th><th>Resultado operacional</th><th>Otros gastos</th><th>Fuente</th></tr>
          </thead>
          <tbody id="period-table"></tbody>
        </table>
      </div>
    </section>
  </div>

  <script type="application/json" id="dashboard-data">{json.dumps(page_data, ensure_ascii=False)}</script>
  <script>
    (() => {{
      const data = JSON.parse(document.getElementById('dashboard-data').textContent);
      const periods = data.periods || [];
      const annualTotals = data.annual_totals || {{}};
      const participation = data.participation || [];
      const monthlyChanges = data.monthly_changes || [];
      const sems = data.semesters || {};
      const narrative = data.narrative || [];

      const formatCurrency = (v) => v == null ? 'No disponible' : new Intl.NumberFormat('es-CO', {{ style: 'currency', currency: 'USD', maximumFractionDigits: 0 }}).format(v);
      const formatPct = (v) => v == null ? 'No disponible' : `${{v.toFixed(2)}}%`;
      const classFor = (v) => v > 0 ? 'positive' : v < 0 ? 'negative' : 'neutral';

      function renderKpis() {{
        const kpis = document.getElementById('kpis');
        const totals = Object.values(annualTotals);
        const totalExpenses = totals.reduce((acc, item) => acc + (Number(item.total_expenses) || 0), 0);
        const operatingResult = totals.reduce((acc, item) => acc + (Number(item.operating_result) || 0), 0);
        const best = data.best_period || {{}};
        const worst = data.worst_period || {{}};
        const cards = [
          {{ label: 'Total de gastos', value: formatCurrency(totalExpenses), meta: 'Suma de costos, gastos operacionales y otros gastos', extra: 'Datos extraídos de los PYG analizados' }},
          {{ label: 'Resultado operacional acumulado', value: formatCurrency(operatingResult), meta: 'Acumulado de los periodos disponibles', extra: 'Indicador Ejecutivo', trend: operatingResult >= 0 ? 'positive' : 'negative' }},
          {{ label: 'Mejor periodo', value: best.label || 'No disponible', meta: best.value != null ? formatCurrency(best.value) : 'No disponible', extra: 'Mayor utilidad operacional detectada', trend: 'positive' }},
          {{ label: 'Peor periodo', value: worst.label || 'No disponible', meta: worst.value != null ? formatCurrency(worst.value) : 'No disponible', extra: 'Menor utilidad operacional detectada', trend: 'negative' }}
        ];
        kpis.innerHTML = cards.map(card => `
          <div class="card kpi">
            <div class="label">${{card.label}}</div>
            <div class="value ${{card.trend || 'neutral'}}">${{card.value}}</div>
            <div class="meta"><span>${{card.meta}}</span></div>
            <div class="small">${{card.extra}}</div>
          </div>
        `).join('');
      }}

      function renderLineChart() {{
        const width = 900;
        const height = 320;
        const padding = 40;
        const values = periods.map(p => Number(p.operating_result) || 0);
        const max = Math.max(...values, 1);
        const min = Math.min(...values, 0);
        const stepX = (width - padding * 2) / Math.max(values.length - 1, 1);
        const y = (val) => padding + ((max - val) / (max - min || 1)) * (height - padding * 2);
        const points = values.map((val, idx) => `${{padding + idx * stepX}},${{y(val)}}`).join(' ');
        const area = `M ${{padding}} ${{height - padding}} L ${{points.split(' ').map(p => p.split(',')[0]).join(' L ')}} L ${{padding + (values.length - 1) * stepX}} ${{height - padding}} Z`;
        const svg = `
          <svg viewBox="0 0 ${{width}} ${{height}}" role="img" aria-label="Tendencia del resultado operacional">
            <rect x="0" y="0" width="${{width}}" height="${{height}}" rx="16" fill="transparent"></rect>
            <line x1="${{padding}}" y1="${{height - padding}}" x2="${{width - padding}}" y2="${{height - padding}}" stroke="#334155" stroke-width="1"></line>
            <line x1="${{padding}}" y1="${{padding}}" x2="${{padding}}" y2="${{height - padding}}" stroke="#334155" stroke-width="1"></line>
            ${values.map((value, idx) => `<circle cx="${{padding + idx * stepX}}" cy="${{y(value)}}" r="5" fill="#60a5fa"></circle>`).join('')}
            <polyline fill="none" stroke="#60a5fa" stroke-width="3" points="${{points}}"></polyline>
            <path d="${{area}}" fill="rgba(96,165,250,.14)"></path>
            ${periods.map((p, idx) => `<text x="${{padding + idx * stepX}}" y="${{height - 12}}" font-size="11" text-anchor="middle" fill="#94a3b8">${{p.label.split(' ')[0]}}</text>`).join('')}
          </svg>
        `;
        document.getElementById('line-chart').innerHTML = svg;
      }}

      function renderBarChart() {{
        const width = 420;
        const height = 280;
        const padding = 30;
        const years = Object.keys(annualTotals).sort((a, b) => Number(a) - Number(b));
        const values = years.map(y => Number(annualTotals[y].operating_result || 0));
        const max = Math.max(...values, 1);
        const step = (width - padding * 2) / Math.max(years.length, 1);
        const barWidth = Math.min(60, step * 0.6);
        const svg = `
          <svg viewBox="0 0 ${{width}} ${{height}}">
            ${years.map((year, idx) => {{
              const barHeight = ((Number(annualTotals[year].operating_result) || 0) / max) * (height - padding * 2);
              const x = padding + idx * step + (step - barWidth) / 2;
              const y = height - padding - barHeight;
              return `<rect x="${{x}}" y="${{y}}" width="${{barWidth}}" height="${{barHeight}}" rx="8" fill="#34d399"></rect><text x="${{x + barWidth/2}}" y="${{y - 8}}" text-anchor="middle" font-size="11" fill="#e5e7eb">${{formatCurrency(annualTotals[year].operating_result)}}</text><text x="${{x + barWidth/2}}" y="${{height - 10}}" text-anchor="middle" font-size="11" fill="#94a3b8">${{year}}</text>`;
            }}).join('')}
          </svg>
        `;
        document.getElementById('bar-chart').innerHTML = svg;
      }}

      function renderDonutChart() {{
        const width = 320;
        const height = 320;
        const radius = 100;
        const circumference = 2 * Math.PI * radius;
        let offset = 0;
        const segments = participation.map(item => {{
          const fraction = item.percentage / 100;
          const length = circumference * fraction;
          const color = item.name.includes('Costo') ? '#60a5fa' : item.name.includes('Gastos') ? '#fbbf24' : '#34d399';
          const segment = `<circle cx="160" cy="160" r="${{radius}}" fill="none" stroke="${{color}}" stroke-width="34" stroke-dasharray="${{length}} ${{circumference - length}}" stroke-dashoffset="${{offset}}" transform="rotate(-90 160 160)"></circle>`;
          offset -= length;
          return segment;
        }}).join('');
        const legend = participation.map(item => `<div class="stat-item"><span>${{item.name}}</span><strong>${{item.percentage.toFixed(1)}}%</strong></div>`).join('');
        document.getElementById('donut-chart').innerHTML = `
          <svg viewBox="0 0 320 320">
            <circle cx="160" cy="160" r="100" fill="none" stroke="#334155" stroke-width="34"></circle>
            ${{segments}}
          </svg>
          <div class="small">${{legend}}</div>
        `;
      }}

      function renderMonthlyTable() {{
        const tbody = document.getElementById('monthly-table');
        tbody.innerHTML = monthlyChanges.map(item => {{
          const row = item.row;
          const change = item.change == null ? 'No disponible' : `${{item.change > 0 ? '+' : ''}}${{formatCurrency(item.change)}}`;
          const pct = item.pct == null ? 'No disponible' : `${{item.pct > 0 ? '+' : ''}}${{item.pct.toFixed(2)}}%`;
          return `<tr><td>${{row.label}}</td><td class="${{classFor(item.change)}}">${{change}}</td><td class="${{classFor(item.change)}}">${{pct}}</td><td><span class="pill">${{item.change > 0 ? 'Crecimiento' : item.change < 0 ? 'Disminución' : 'Estable'}}</span></td></tr>`;
        }}).join('');
      }}

      function renderInsights() {{
        const insights = document.getElementById('insights');
        const totalExpenses2025 = annualTotals[2025] ? annualTotals[2025].total_expenses : 0;
        const totalExpenses2026 = annualTotals[2026] ? annualTotals[2026].total_expenses : 0;
        const yearDiff = totalExpenses2026 - totalExpenses2025;
        const top = participation[0] || {{}};
        const insightItems = [
          `Los gastos operacionales representan ${{top.percentage ? top.percentage.toFixed(1) : '0.0'}}% del total de gastos analizado, siendo la partida más relevante del conjunto.`,
          `El resultado operacional acumulado muestra un cambio de ${{formatCurrency(yearDiff)}} entre ${{2025}} y ${{2026}} según los periodos disponibles.`,
          `El mejor periodo detectado fue ${{data.best_period.label || 'No disponible'}} con ${{formatCurrency(data.best_period.value)}} de resultado operacional.`,
          `El peor periodo detectado fue ${{data.worst_period.label || 'No disponible'}} con ${{formatCurrency(data.worst_period.value)}} de resultado operacional.`
        ];
        insights.innerHTML = insightItems.map(item => `<div class="stat-item"><span>${{item}}</span></div>`).join('');
      }}

      function renderSemesters() {{
        const container = document.getElementById('semesters');
        const items = Object.entries(sems).map(([year, values]) => `
          <div class="stat-item">
            <div>
              <strong>${{year}}</strong><br />
              <span class="small">Semestre 1: ${{formatCurrency(values.first_half.operating_result)}} · Semestre 2: ${{formatCurrency(values.second_half.operating_result)}}</span>
            </div>
            <div class="${{classFor(values.difference)}}">${{values.difference != null ? `${{values.difference > 0 ? '+' : ''}}${{formatCurrency(values.difference)}}` : 'No disponible'}}</div>
          </div>
        `).join('');
        container.innerHTML = items;
      }}

      function renderRanking() {{
        const container = document.getElementById('ranking');
        const sorted = [...participation].sort((a, b) => b.value - a.value);
        container.innerHTML = sorted.map((item, index) => `
          <div class="stat-item">
            <div>${{index + 1}}. ${{item.name}}</div>
            <div><strong>${{item.percentage.toFixed(1)}}%</strong></div>
          </div>
        `).join('');
      }}

      function renderPeriodTable() {{
        const tbody = document.getElementById('period-table');
        tbody.innerHTML = periods.map(p => `
          <tr>
            <td>${{p.label}}</td>
            <td>${{fmt_currency(p.cost_of_sales)}}</td>
            <td>${{fmt_currency(p.operating_expenses)}}</td>
            <td class="${{classFor(p.operating_result)}}">${{fmt_currency(p.operating_result)}}</td>
            <td>${{fmt_currency(p.other_expenses)}}</td>
            <td>${{p.source}}</td>
          </tr>
        `).join('');
      }}

      renderKpis();
      renderLineChart();
      renderBarChart();
      renderDonutChart();
      renderMonthlyTable();
      renderInsights();
      renderSemesters();
      renderRanking();
      renderPeriodTable();
    }})();
  </script>
</body>
</html>
'''

out_file.write_text(html, encoding='utf-8')
print(f'Created {out_file}')
