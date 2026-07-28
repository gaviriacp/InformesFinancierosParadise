from pathlib import Path
from pypdf import PdfReader
import re, json

root = Path(r'c:\Users\gavir\OneDrive\Documentos\IA\Paradise\informes financieros\InformesFinancierosParadise\documentos FINANCIEROS')
pdfs = sorted([p for p in root.rglob('*') if p.is_file() and p.suffix.lower()=='.pdf'])

patterns = {
    'pyg': [
        (r'TOTAL INGRESOS NETOS\s+([\d,\.\-]+)', 'TOTAL INGRESOS NETOS'),
        (r'COSTO DE VENTAS\s+([\d,\.\-]+)', 'COSTO DE VENTAS'),
        (r'UTILIDAD BRUTA\s+([\d,\.\-]+)', 'UTILIDAD BRUTA'),
        (r'GASTOS OPERACIONALES\s+([\d,\.\-]+)', 'GASTOS OPERACIONALES'),
        (r'UTILIDAD OPERACIONAL\s+([\d,\.\-]+)', 'UTILIDAD OPERACIONAL'),
        (r'UTILIDAD NETA\s+([\d,\.\-]+)', 'UTILIDAD NETA'),
        (r'UTILIDAD DEL EJERCICIO\s+([\d,\.\-]+)', 'UTILIDAD DEL EJERCICIO'),
        (r'OTROS INGRESOS\s+([\d,\.\-]+)', 'OTROS INGRESOS'),
        (r'OTROS GASTOS\s+([\d,\.\-]+)', 'OTROS GASTOS'),
    ],
    'balance': [
        (r'ACTIVO\s+([\d,\.\-]+)', 'ACTIVO'),
        (r'PASIVO\s+([\d,\.\-]+)', 'PASIVO'),
        (r'PATRIMONIO\s+([\d,\.\-]+)', 'PATRIMONIO'),
        (r'TOTAL ACTIVO\s+([\d,\.\-]+)', 'TOTAL ACTIVO'),
        (r'TOTAL PASIVO\s+([\d,\.\-]+)', 'TOTAL PASIVO'),
        (r'TOTAL PATRIMONIO\s+([\d,\.\-]+)', 'TOTAL PATRIMONIO'),
    ]
}

result = []
for p in pdfs:
    text = ''
    try:
        reader = PdfReader(str(p))
        text = '\n'.join(page.extract_text() or '' for page in reader.pages)
    except Exception as e:
        text = ''
    lower = text.lower()
    if 'estado de resultado' in lower or 'pyg' in lower or 'resultado' in lower:
        kind = 'pyg'
    elif 'balance' in lower or 'activo' in lower or 'pasivo' in lower:
        kind = 'balance'
    else:
        kind = 'unknown'

    values = {}
    for pat, label in patterns[kind]:
        m = re.search(pat, text, re.I)
        if m:
            values[label] = m.group(1).replace('.', '').replace(',', '.')
    if not values:
        # fallback for some files
        for pat, label in patterns['pyg']:
            m = re.search(pat, text, re.I)
            if m:
                values[label] = m.group(1).replace('.', '').replace(',', '.')
    result.append({
        'file': str(p).replace('\\', '/'),
        'kind': kind,
        'values': values,
    })

out = Path(r'c:\Users\gavir\OneDrive\Documentos\IA\Paradise\informes financieros\InformesFinancierosParadise\documentos FINANCIEROS\analisis_pdfs.json')
out.write_text(json.dumps(result, indent=2, ensure_ascii=False))
print('Processed', len(result), 'PDFs')
print(out)
