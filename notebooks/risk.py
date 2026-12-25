"""Who is late relative to their own purchasing pattern, and how useful is that signal?"""
import pandas as pd, numpy as np
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'data/clean'
a=pd.read_csv(out/'sales.csv',dtype={'invoice':str,'sku':str,'customer':str},parse_dates=['stamp','reversed_at'],keep_default_na=False,na_values={'reversed_at':['']})
assert len(a)==1021252 and a.net_pence.sum()==1892742090
a['day']=a.stamp.dt.normalize()
def orders(t):
    return a[(a.qty>0)&(a.day<=t)&(a.reversed_at.isna()|(a.reversed_at>=t+pd.Timedelta(days=1)))].drop_duplicates(['invoice','customer'])
def score(t):
    start=t-pd.DateOffset(years=1)
    sales=a[(a.day>start)&(a.day<=t)]
    all_orders=orders(t)
    known=all_orders[all_orders.customer!='']
    recent=known[known.day>start]
    b=recent.groupby('customer').agg(last=('day','max'),orders=('invoice','nunique'),country=('country','last'))
    b['net']=sales.groupby('customer').net_pence.sum().reindex(b.index)
    days=known.drop_duplicates(['customer','day']).copy()
    days['gap']=days.groupby('customer').day.diff().dt.days
    b['dates']=days.groupby('customer').size()
    b['median']=days.groupby('customer').gap.median()
    b['recency']=(t-b['last']).dt.days
    b['eligible']=(b.orders>=2)&(b.net>0)
    b['flag']=b.eligible & np.where(b.dates>=3,b.recency>2*b['median'],b.recency>=90)
    b['baseline']=b.eligible & b.recency.ge(90)
    b['bulk']=b.net>=b.net.quantile(.99)
    b['seasonal']=days.day.dt.month.isin([10,11,12]).groupby(days.customer).mean().reindex(b.index).ge(.75)
    for k,col in zip('RFM',['recency','orders','net']):
        b[k]=np.ceil(b[col].rank(pct=True,ascending=k!='R',method='average')*5).astype(int)
    b['segment']=np.select([b.orders.eq(1),(b.F>=4)&(b.M>=4)&(b.R>=4),b.M>=4,b.F>=4],['Single order','Champions','High value','Frequent'],'Other repeat')
    return b,sales,all_orders[all_orders.day>start]
T=pd.Timestamp('2011-12-08')
b,s,o=score(T)
results=[]
for t in pd.to_datetime(['2011-06-10','2011-09-09']):
    train,_,_=score(t)
    future=orders(t+pd.Timedelta(days=90))
    absent=~train.index.isin(future.loc[future.day>t,'customer'])
    for name,mask in [('All',train.eligible),('Top 1%',train.eligible&train.bulk),('Q4 heavy',train.eligible&train.seasonal),('Other',train.eligible&~train.bulk&~train.seasonal)]:
        for rule in ['flag','baseline']:
            pred=train[rule]&mask
            tp=(pred&absent).sum()
            results.append([str(t.date()),name,rule,mask.sum(),(mask&absent).sum(),pred.sum(),tp,tp/pred.sum() if pred.any() else None,tp/(mask&absent).sum() if (mask&absent).any() else None])
test=pd.DataFrame(results,columns='cutoff group rule eligible absent flagged correct precision recall'.split())
test.to_csv(out/'test.csv',index=False)
b['risk']=np.select([b.flag & b.dates.lt(3),b.flag,b.eligible],['Limited history','Overdue','Monitor'],'Outside rule')
b['reason']=b.apply(lambda r:f"{r.recency} days since order, "+(f"usual gap {r['median']:g} days" if r.dates>=3 else 'under 3 purchase dates'),axis=1)
b['action']=np.select([~b.flag,b.bulk,b.seasonal,b.dates.lt(3)],['No outreach','Check bulk reorder schedule','Review holiday timing','Send a gentle reminder'],'Ask about reorder needs')
b=b.sort_values(['flag','net','recency'],ascending=False)
b['priority']=np.where(b.flag,np.arange(len(b))+1,0)
b['gbp']=b.net/100
b.to_csv(out/'buyers.csv',lineterminator='\n')
b[b.flag].to_csv(out/'contacts.csv',index=True)
daily=s.groupby(['day','country']).agg(pence=('net_pence','sum'),lines=('invoice','size')).join(o.groupby(['day','country']).invoice.nunique().rename('orders')).fillna(0).reset_index()
daily.orders=daily.orders.astype(int)
assert daily.orders.sum()==o.invoice.nunique()
daily.to_csv(out/'daily.csv',index=False)
k=[len(s),int(s.net_pence.sum()),o.invoice.nunique(),len(b),int(b.flag.sum()),int(b.loc[b.flag,'net'].sum()),int((b.orders>=2).sum()),int(b.eligible.sum())]
print('lines, net pence, orders, buyers, flagged, exposed pence, repeat, eligible',k)
print(test.to_string(index=False))
print(b.head(4).to_string(),b[b.flag].groupby(['bulk','seasonal']).net.agg(['size','sum']),b.groupby('risk').net.agg(['size','sum']),sep='\n')
print('anonymous net',s.loc[s.customer=='','net_pence'].sum())
import json
(out/'kpi.json').write_text(json.dumps(k))
print('top 10',b.head(10).net.sum())

