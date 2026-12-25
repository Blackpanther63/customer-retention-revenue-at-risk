"""Which customers should get a review, and which rule nominated them?"""
import pandas as pd, json,io,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'data/clean'
b=pd.read_csv(out/'buyers.csv',dtype={'customer':str})
d=pd.read_csv(out/'daily.csv')
d['month']=d.day.str[:7]
d=d.groupby(['month','country'],as_index=False)[['pence','orders']].sum()
d['gbp']=d.pence/100
b['personal']=b.flag.map({True:'Yes',False:'No'})
b['simple']=b.baseline.map({True:'Yes',False:'No'})
b.loc[b.baseline & ~b.flag,'action']='Check expected reorder date'
b.loc[b.baseline & ~b.flag,'risk']='90 days only'
b.loc[b.customer.eq('15098'),'action']='Verify basket price and order history'
c=b[b.flag|b.baseline].sort_values(['baseline','net','recency','customer'],ascending=[False,False,False,True]).copy()
c['queue']=range(1,len(c)+1)
cols='queue customer segment last gbp personal simple risk reason action country'.split()
c[cols].to_csv(out/'queue.csv',index=False)
q=pd.read_csv(out/'checks.csv').fillna('')
cl=pd.read_csv(out/'cleaning.csv')
tests=pd.read_csv(out/'test.csv')
headers=['line_count','month_start','buyers','documents','top10','buyer','cohort','country','sku','anonymous_gbp','priority','flagged_buyers']
raw=(out/'analysis.tsv').read_text().splitlines()
pos=[next(i for i,l in enumerate(raw) if l.startswith(h+'\t')) for h in headers]+[len(raw)]
queries=[pd.read_csv(io.StringIO('\n'.join(raw[i:j])),sep='\t') for i,j in zip(pos,pos[1:])]
for i,v in enumerate(queries,1):v.to_csv(out/f'q{i:02}.csv',index=False)
assert queries[0].iloc[0].tolist()==[510483,9389586.49,18950,4269]
assert queries[-1].iloc[0].tolist()==[427,659818.04,554,565813.08]
assert sorted(queries[-2].buyer.astype(str))==sorted(b[b.flag].customer)
# Map cohorts to the first recorded country for independent country-level cohort reporting.
a=pd.read_csv(out/'sales.csv',usecols=['customer','stamp','country','qty','reversed_at'],dtype={'customer':str})
a=a[a.customer.notna()&(a.qty>0)&(a.stamp<'2011-12-01')&(a.reversed_at.isna()|(a.reversed_at>='2011-12-09'))].copy()
a['month']=a.stamp.str[:7]
a=a.drop_duplicates(['customer','month']).copy()
a['country']=a.groupby('customer').country.transform('first')
a['cohort']=a.groupby('customer').month.transform('min')
a['age']=(a.month.str[:4].astype(int)-a.cohort.str[:4].astype(int))*12+a.month.str[5:].astype(int)-a.cohort.str[5:].astype(int)
co=a.groupby(['country','cohort','age']).size().reset_index(name='active')
co.to_csv(out/'cohort.csv',index=False)
assert co.active.sum()==queries[6].active_buyers.sum()
b['cohort']=b.customer.map(a.groupby('customer').cohort.first()).fillna('2011-12')
b['queue']=b.customer.map(c.set_index('customer').queue).fillna(0).astype(int)
b.to_csv(out/'model.csv',index=False)
def rows(x):return json.loads(x.to_json(orient='values'))
data=dict(contacts=rows(c[cols]),sales=rows(d[['month','country','gbp','orders']]),buyers=rows(b[['customer','orders','segment','gbp','country','last','personal','simple']]),checks=rows(q),log=rows(cl),tests=rows(tests),k=json.loads((out/'kpi.json').read_text()))
(out/'report.json').write_text(json.dumps(data))
print(len(b),len(c),len(d),len(co),[len(v) for v in queries])
print([v.iloc[0].tolist() for v in queries])
print(c[cols].head(3))
