"""Which lines can be attributed to a buyer? Inspect the two sheets separately."""
from pathlib import Path
import openpyxl, csv, pandas as pd
root=Path(__file__).resolve().parents[1]
out=root/'data/clean'
out.mkdir(exist_ok=True)
wb=openpyxl.load_workbook(root/'data/raw/online_retail_II.xlsx',read_only=True,data_only=True)
headers=['Invoice','StockCode','Description','Quantity','InvoiceDate','Price','Customer ID','Country']
with (out/'stage.csv').open('w',encoding='utf8',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['sheet','line','invoice','sku','description','qty','stamp','price','customer','country'])
    for n,ws in enumerate(wb,1):
        rows=ws.values
        assert list(next(rows))==headers
        types=[set() for _ in headers]
        for i,row in enumerate(rows,2):
            for j,v in enumerate(row): types[j].add(type(v).__name__)
            writer.writerow([n,i,*row])
        print(ws.title,i-1,dict(zip(headers,types)),flush=True)
        assert i==ws.max_row
wb.close()
