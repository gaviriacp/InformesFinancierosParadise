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
    s = str(value).strip().replace('(', '-').replace(')', '')
    s = s.replace(' ', '')
    if ',' in s:
        s = s.replace('.', '').replace(',', '.')
    else:
        s = s.replace('.', '')
    try:
        return float(s)
    except Exception:
        return None

def fmt_currency(value):
    if value is None:
        return 'No disponible'
    return f'${value:,.0f}'

raw = json.loads(source_json.read_text(encoding='utf-8'))
selected = []
for item in raw:
    path = item.get('file', '')
    if 'pyg' not in path.lower() and 'resultado' not in path.lower():
        continue
    if '2025' not in path and '2026' not in path:
        continue
    if '/mensual ' in path.lower() or '/mensual' in path.lower():
        continue
    values = item.get('values', {})
    if not values:
        continue
    year = next((int(y) for y in ['2025','2026'] if y in path), None)
    month_name = next((m for m in month_index if m in path.upper()), None)
    if not year or not month_name:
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
    row['total_expenses'] = (row['cost_of_sales'] or 0) + (row['operating_expenses'] or 0) + (row['other_expenses'] or 0)
    selected.append(row)
selected.sort(key=lambda r: (r['year'], r['month_order']))

annual = OrderedDict()
for row in selected:
    annual.setdefault(row['year'], {'cost_of_sales': 0, 'operating_expenses': 0, 'operating_result': 0, 'other_expenses': 0, 'total_expenses': 0})
    annual[row['year']]['cost_of_sales'] += row['cost_of_sales'] or 0
    annual[row['year']]['operating_expenses'] += row['operating_expenses'] or 0
    annual[row['year']]['operating_result'] += row['operating_result'] or 0
    annual[row['year']]['other_expenses'] += row['other_expenses'] or 0
    annual[row['year']]['total_expenses'] += row['total_expenses'] or 0

# build simple participation
categories = [
    ('Costo de ventas', 'cost_of_sales'),
    ('Gastos operacionales', 'operating_expenses'),
    ('Otros gastos', 'other_expenses'),
]
category_total = sum(sum(r[key] or 0 for r in selected) for _, key in categories)
participation = []
for name, key in categories:
    val = sum(r[key] or 0 for r in selected)
    participation.append({'name': name, 'value': val, 'percentage': (val / category_total * 100) if category_total else 0})

best = max(selected, key=lambda r: r['operating_result'] or float('-inf'))
worst = min(selected, key=lambda r: r['operating_result'] or float('inf'))

monthly_changes = []
for idx, row in enumerate(selected):
    if idx == 0:
        change = None
        pct = None
    else:
        prev = selected[idx-1]['operating_result'] or 0
        change = (row['operating_result'] or 0) - prev
        pct = (change / prev * 100) if prev else None
    monthly_changes.append({'label': row['label'], 'change': change, 'pct': pct})

# simple narrative
narrative = []
if 2025 in annual and 2026 in annual:
    diff = annual[2026]['operating_result'] - annual[2025]['operating_result']
    pct = (diff / annual[2025]['operating_result'] * 100) if annual[2025]['operating_result'] else None
    narrative.append(f'El resultado operacional acumulado de 2025 fue {fmt_currency(annual[2025]["operating_result"])} y el de 2026 fue {fmt_currency(annual[2026]["operating_result"])}. La variación fue {fmt_currency(diff)} ({pct:.2f}% si aplica).')
else:
    narrative.append('No fue posible comparar años completos con la información disponible.')

html = '''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Dashboard Financiero Ejecutivo</title>
  <style>
    :root { --bg:#07111f; --panel:#111827; --text:#e5e7eb; --muted:#94a3b8; --border:#334155; --green:#34d399; --red:#f87171; --blue:#60a5fa; --amber:#fbbf24; }
    body { margin:0; font-family:Segoe UI, Arial, sans-serif; background:linear-gradient(135deg,#020617,#0f172a); color:var(--text); }
    .wrap { max-width:1280px; margin:0 auto; padding:24px; }
    .hero, .card { background:rgba(17,24,39,.95); border:1px solid var(--border); border-radius:18px; box-shadow:0 10px 25px rgba(0,0,0,.22); }
    .hero { padding:24px; margin-bottom:18px; }
    .hero h1 { margin:0 0 8px; font-size:2rem; }
    .hero p { margin:0; color:var(--muted); }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:16px; margin-bottom:18px; }
    .card { padding:16px; }
    .kpi .label { color:var(--muted); font-size:.9rem; }
    .kpi .value { font-size:1.4rem; font-weight:700; margin-top:6px; }
    .kpi .small { color:var(--muted); margin-top:8px; font-size:.85rem; }
    .positive { color:var(--green); }
    .negative { color:var(--red); }
    .neutral { color:var(--amber); }
    .section-title { margin:0 0 10px; font-size:1.05rem; }
    table { width:100%; border-collapse:collapse; }
    th, td { padding:10px 8px; border-bottom:1px solid var(--border); text-align:left; }
    th { color:var(--muted); font-size:.8rem; text-transform:uppercase; }
    .pill { display:inline-block; padding:4px 8px; border-radius:999px; background:rgba(96,165,250,.16); color:#bfdbfe; font-size:.78rem; }
    .muted { color:var(--muted); }
    .bar { display:flex; align-items:flex-end; gap:10px; height:220px; margin-top:12px; }
    .bar-item { flex:1; background:linear-gradient(180deg,var(--blue),var(--green)); border-radius:8px 8px 0 0; min-height:20px; position:relative; }
    .bar-item span { position:absolute; bottom:-24px; left:50%; transform:translateX(-50%); font-size:.75rem; color:var(--muted); }
    .legend { display:flex; gap:10px; flex-wrap:wrap; margin-top:10px; color:var(--muted); font-size:.9rem; }
    .dot { width:10px; height:10px; border-radius:50%; display:inline-block; }
    @media (max-width:720px){ .wrap{padding:14px;} .hero h1{font-size:1.45rem;} }
  </style>
</head>
<body>
  <div class="wrap">
    <section class="hero">
      <h1>Dashboard Financiero Ejecutivo</h1>
      <p>Resumen ejecutivo elaborado solo con datos extraídos de los PDF PYG del proyecto.</p>
    </section>
    <section class="grid" id="kpis"></section>
    <section class="card">
      <h2 class="section-title">Resultado operacional por periodo</h2>
      <div class="bar" id="bars"></div>
      <div class="legend"><span><i class="dot" style="background:var(--blue)"></i> Resultado operacional</span></div>
    </section>
    <section class="grid">
      <div class="card">
        <h2 class="section-title">Variación mes a mes</h2>
        <table>
          <thead><tr><th>Periodo</th><th>Diferencia</th><th>%</th><th>Estado</th></tr></thead>
          <tbody id="monthly"></tbody>
        </table>
      </div>
      <div class="card">
        <h2 class="section-title">Participación por rubro</h2>
        <div id="participation"></div>
      </div>
    </section>
    <section class="grid">
      <div class="card">
        <h2 class="section-title">Hallazgos ejecutivos</h2>
        <div id="insights"></div>
      </div>
      <div class="card">
        <h2 class="section-title">Detalle de periodos</h2>
        <table>
          <thead><tr><th>Periodo</th><th>Gastos</th><th>Resultado</th></tr></thead>
          <tbody id="detail"></tbody>
        </table>
      </div>
    </section>
  </div>
  <script>
    const periods = ''' + json.dumps(selected, ensure_ascii=False) + ''';
    const annual = ''' + json.dumps(annual, ensure_ascii=False) + ''';
    const participation = ''' + json.dumps(participation, ensure_ascii=False) + ''';
    const monthlyChanges = ''' + json.dumps(monthly_changes, ensure_ascii=False) + ''';
    const narrative = ''' + json.dumps(narrative, ensure_ascii=False) + ''';
    const fmtCurrency = (v) => v == null ? 'No disponible' : new Intl.NumberFormat('es-CO', { style:'currency', currency:'USD', maximumFractionDigits:0 }).format(v);
    const fmtPct = (v) => v == null ? 'No disponible' : v.toFixed(2) + '%';
    const trendClass = (v) => v > 0 ? 'positive' : (v < 0 ? 'negative' : 'neutral');
    const kpis = document.getElementById('kpis');
    const totalExpenses = Object.values(annual).reduce((acc, item) => acc + (Number(item.total_expenses) || 0), 0);
    const totalResult = Object.values(annual).reduce((acc, item) => acc + (Number(item.operating_result) || 0), 0);
    const best = periods.reduce((best, row) => ((row.operating_result || 0) > (best.operating_result || 0) ? row : best), periods[0] || { label:'No disponible', operating_result:0 });
    const worst = periods.reduce((worst, row) => ((row.operating_result || 0) < (worst.operating_result || 0) ? row : worst), periods[0] || { label:'No disponible', operating_result:0 });
    kpis.innerHTML = [
      { label:'Total de gastos', value: fmtCurrency(totalExpenses), small:'Suma de costos, gastos operacionales y otros gastos' },
      { label:'Resultado operacional acumulado', value: fmtCurrency(totalResult), small:'Acumulado de los periodos analizados', trend:'positive' },
      { label:'Mejor periodo', value: best.label, small: fmtCurrency(best.operating_result), trend:'positive' },
      { label:'Peor periodo', value: worst.label, small: fmtCurrency(worst.operating_result), trend:'negative' }
    ].map(card => '<div class="card kpi"><div class="label">' + card.label + '</div><div class="value ' + (card.trend || 'neutral') + '">' + card.value + '</div><div class="small">' + card.small + '</div></div>').join('');
    const bars = document.getElementById('bars');
    const max = Math.max(...periods.map(p => p.operating_result || 0), 1);
    bars.innerHTML = periods.map(p => '<div class="bar-item" style="height:' + ((p.operating_result || 0) / max * 100) + '%"><span>' + p.label + '</span></div>').join('');
    const monthly = document.getElementById('monthly');
    monthly.innerHTML = monthlyChanges.map(item => '<tr><td>' + item.label + '</td><td class="' + trendClass(item.change) + '">' + (item.change == null ? 'No disponible' : (item.change > 0 ? '+' : '') + fmtCurrency(item.change)) + '</td><td class="' + trendClass(item.change) + '">' + (item.pct == null ? 'No disponible' : (item.pct > 0 ? '+' : '') + item.pct.toFixed(2) + '%') + '</td><td><span class="pill">' + (item.change > 0 ? 'Crecimiento' : (item.change < 0 ? 'Disminución' : 'Estable')) + '</span></td></tr>').join('');
    const participationBox = document.getElementById('participation');
    participationBox.innerHTML = participation.map(item => '<div class="muted" style="margin-bottom:8px"><strong>' + item.name + '</strong> — ' + item.percentage.toFixed(1) + '%</div>').join('');
    const insights = document.getElementById('insights');
    insights.innerHTML = narrative.map(item => '<div class="muted" style="margin-bottom:8px">' + item + '</div>').join('');
    const detail = document.getElementById('detail');
    detail.innerHTML = periods.map(p => '<tr><td>' + p.label + '</td><td>' + fmtCurrency(p.operating_expenses) + '</td><td class="' + trendClass(p.operating_result) + '">' + fmtCurrency(p.operating_result) + '</td></tr>').join('');
  </script>
</body>
</html>
'''
out_file.write_text(html, encoding='utf-8')
print(f'Created {out_file}')
