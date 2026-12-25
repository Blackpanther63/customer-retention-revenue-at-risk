"""Reconcile local extracts with saved Excel cells and the Desktop readings in the screenshots."""
import csv, json, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from decimal import Decimal as D

root = Path(__file__).resolve().parents[1]
data = root / 'data/clean'
def read(name):
    with (data / (name+'.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

daily, buyers, queue = map(read, ('daily','model','queue'))
q1, q3, q12 = [read(n)[0] for n in ('q01','q03','q12')]
assert len({b['customer'] for b in buyers}) == len(buyers)
assert len({b['customer'] for b in queue}) == len(queue)
assert {b['customer'] for b in queue} == {b['customer'] for b in buyers if 'Yes' in (b['personal'], b['simple'])}
assert sum(int(r['lines']) for r in daily) == int(q1['line_count'])
def gbp(rows, key):
    return sum(D(r[key]) for r in rows)

python = [gbp(daily,'pence')/100,gbp(daily,'orders'),len(buyers),
          round(100*sum(int(b['orders'])>=2 for b in buyers)/len(buyers),2)]
for rule in ('personal','simple'):
    subset = [b for b in buyers if b[rule]=='Yes']
    python.extend([len(subset),gbp(subset,'net')/100])
sql = [q1['revenue'],q1['orders'],q1['customers'],q3['repeat_pct'],q12['flagged_buyers'],
       q12['exposed_gbp'],q12['baseline_buyers'],q12['baseline_gbp']]
with zipfile.ZipFile(root/'excel/outputs/retention/retention.xlsx') as z:
    assert z.testzip() is None
    sheets = [ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')) for i in range(1,8)]
    assert not any(t.findall('.//{*}c[@t="e"]') for t in sheets)
    assert {s.get('name') for s in ET.fromstring(z.read('xl/slicers/slicer1.xml'))} == {'Group','90 days'}
    excel = [D(sheets[0].find(f'.//{{*}}c[@r="C{i}"]').findtext('{*}v')) for i in range(6,14)]
    excel[3] *= 100

# Observed manually in images/sales.jpg, retention.jpg and risk.jpg on 25 Dec 2026.
desktop = ['9389586.49','18950','4269','64.56','427','659818.04','554','565813.08']
for i,metric in enumerate(['Net GBP','Orders','Buyers','Repeat %','Personal count','Personal GBP','Pilot count','Pilot GBP']):
    values = [D(str(source[i])).quantize(D('0.01')) for source in (python,sql,excel,desktop)]
    assert len(set(values))==1,(metric,values)
    print(metric,values[0])
for country,amount,orders,count in [('France','177810.46',372,85),('United Kingdom','7926667.30',17142,3858)]:
    sales = [r for r in daily if r['country']==country]
    assert gbp(sales,'pence')/100 == D(amount) == next(D(r['gbp']) for r in read('q08') if r['country']==country)
    assert gbp(sales,'orders')==orders and sum(r['country']==country for r in buyers)==count
assert gbp(queue,'gbp')==D('822990.03')
assert gbp([r for r in queue if r['country']=='France'],'gbp')==D('9202.25')
assert gbp([r for r in queue if r['segment']=='High value' and r['simple']=='Yes'],'gbp')==D('394898.55')
pb = root/'powerbi'
model = json.loads((pb/'Retention.SemanticModel/model.bim').read_text(encoding='utf-8-sig'))['model']
# Desktop added a local date hierarchy for Buyers[last]. Check the four business joins by key.
joins={(r['fromTable'],r['fromColumn'],r['toTable'],r['toColumn']) for r in model['relationships']}
required={(t,'country','Market','Country') for t in ('Sales','Buyers','Cohorts')} | {('Sales','day','Calendar','Date')}
assert required <= joins and all(j[2].startswith('LocalDateTable_') for j in joins-required)
assert {r['name'] for r in model['roles']}=={'France only','United Kingdom only'}
pages = pb/'Retention.Report/definition/pages'
assert len(list(pages.rglob('visual.json')))==23
assert 'France' not in next(pages.glob('*3/page.json')).read_text()
for name in ('sales','retention','risk','model','france','uk','drill-france','excel-summary','excel-pivot','excel-high-value','excel-pilot'):
    pic=(root/'images'/f'{name}.jpg').read_bytes()
    assert pic.startswith(b'\xff\xd8') and pic.endswith(b'\xff\xd9')
print('Verified',len(daily),'daily market rows,',len(buyers),'buyers,',len(queue),'candidates and 11 screenshots.')
