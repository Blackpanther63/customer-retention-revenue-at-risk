"""Which merchandise movements should contribute to net revenue and orders?"""
from audit import read,out,pd
from collections import Counter,defaultdict
import numpy as np
a=read()
over=a.stamp.between('2010-12-01','2010-12-09 23:59:59')
x,y=[Counter(d.iloc[:,2:].itertuples(index=False,name=None)) for _,d in a[over].groupby('sheet')]
assert x==y and sum(x.values())==22523
log=[]
def exclude(mask,issue,reason):
    global a
    log.append([issue,int(mask.sum()),'Exclude',reason,len(a)-mask.sum()])
    a=a.loc[~mask].copy()
exclude(over & a.sheet.eq(1),'Overlap','Identical lines and multiplicities in the later sheet')
exclude(a.iloc[:,2:].duplicated(),'Repeated line','Keep first exact occurrence. A genuine repeat is possible')
exclude(a.price.le(0),'Nonpositive price','Free stock or adjustments')
exclude(~a.sku.str.match(r'^(?:[0-9]{5}|DCGS)'),'Other codes','Exclude services, vouchers, fees, test and nominal codes')
exclude(a.qty.lt(0)!=a.invoice.str.startswith('C'),'Sign mismatch','Quarantine inventory movements')
for label,m,why in [('Unknown customer',a.customer.eq(''),'Store only'),('No description',a.description.eq(''),'Use product code'),('Large units',a.qty.abs().ge(1000),'Review credits'),('Credit',a.qty.lt(0),'Signed revenue')]:
    log.append([label,int(m.sum()),'Keep',why,len(a)])
a=a.sort_values(['stamp','sheet','line']).reset_index(drop=True)
a['pence']=(100*a.price).round().astype(int)
assert (a.pence-100*a.price).abs().max()<1e-6
a['net_pence']=a.qty*a.pence
# Pair the most recent unpaired identical lot within 24 hours, never across unknown buyers.
a['reversed_at']=pd.NaT
lots=defaultdict(list)
pairs=[]
for i,c,s,p,q,t,inv in a.loc[a.customer.ne(''),['customer','sku','pence','qty','stamp','invoice']].itertuples():
    k=(c,s,p,abs(q))
    if q>0: lots[k].append((i,t,inv))
    elif lots[k] and t-lots[k][-1][1]<=pd.Timedelta(days=1):
        j,d,original=lots[k].pop()
        a.at[j,'reversed_at']=t
        pairs.append([original,inv,c,s,-q,d,t])
pairs=pd.DataFrame(pairs,columns=['sale','credit','customer','sku','units','sold','credited'])
pairs.to_csv(out/'pairs.csv',index=False)
log.append(['Matched sale lines',len(pairs),'Keep both values','Ignore reversed units for order activity after credit',len(a)])
audit=pd.DataFrame(log,columns=['Issue','Rows','Action','Reason','Remaining'])
audit.to_csv(out/'cleaning.csv',index=False)
print(audit.to_string(index=False),pairs.nlargest(3,'units'),sep='\n')
print(a.stamp.max(),a.net_pence.sum(),a.invoice.nunique(),a.customer.nunique(),a[a.customer.ne('')].groupby('customer').country.nunique().gt(1).sum())
a.to_csv(out/'sales.csv',index=False,lineterminator='\n')
a.to_pickle(out/'sales.pkl')
