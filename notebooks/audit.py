"""Can both years be stacked without counting invoices twice?"""
from pathlib import Path
import pandas as pd
out=Path(__file__).resolve().parents[1]/'data/clean'
def read():
    df=pd.read_csv(out/'stage.csv',dtype={'invoice':str,'sku':str,'customer':str},parse_dates=['stamp'],keep_default_na=False)
    assert len(df)==1067371 and df.shape[1]==10
    return df
if __name__=='__main__':
    a=read()
    q=[]
    for n,g in a.groupby('sheet'):
        print(n,len(g),g.stamp.min(),g.stamp.max(),g.nunique().to_dict())
        q.append([len(g),g.customer.eq('').sum(),g.description.eq('').sum(),g.invoice.str.startswith('C').sum(),(g.qty<0).sum(),(g.price==0).sum(),(g.price<0).sum(),g.iloc[:,2:].duplicated().sum(),(g.qty.abs()>=1000).sum()])
    checks=pd.DataFrame(q,index=['Year 2009-2010','Year 2010-2011'],columns=['Lines','No ID','No description','C prefix','Negative units','Free','Negative price','Repeat lines','Large units']).T
    print(checks)
    checks.to_csv(out/'checks.csv')
    a.pivot_table(index='country',columns='sheet',values='invoice',aggfunc='count',fill_value=0).sort_values(2,ascending=False).to_csv(out/'countries_raw.csv')
    print(a[a.qty.abs()>=10000].sort_values('qty').to_string(index=False)[:1700])
    print(a[~a.sku.str.match('^[0-9]{5}')].sku.value_counts().head(36))
    print(a.groupby('sheet').stamp.agg(['min','max']))
    print(pd.crosstab(a.invoice.str[0],a.qty.lt(0)))
    print(a[a.price<0].head(),a[a.price*100%1>0.001].price.round(3).value_counts().head())
    print(a.loc[(a.price*100-(a.price*100).round()).abs()>0.001,'price'].value_counts().head())
    print(a[a.stamp.dt.month.eq(12)&a.stamp.dt.year.eq(2010)].groupby([a.stamp.dt.date,'sheet']).size().unstack().head(12))
