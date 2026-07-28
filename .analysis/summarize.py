import json
from pathlib import Path

p = Path(r'c:\Users\gavir\OneDrive\Documentos\IA\Paradise\informes financieros\InformesFinancierosParadise\documentos FINANCIEROS\analisis_pdfs.json')
data = json.loads(p.read_text(encoding='utf-8'))

def to_num(v):
    if not v:
        return None
    s = str(v).replace('.', '').replace(',', '.').strip()
    try:
        return float(s)
    except Exception:
        return None

for item in data:
    if item.get('values'):
        vals = {k: to_num(v) for k, v in item['values'].items()}
        if vals:
            name = Path(item['file']).name
            print(name, vals)
