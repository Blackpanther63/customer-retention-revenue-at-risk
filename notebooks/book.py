"""Build and run the review notebook with the installed Jupyter kernel."""
from pathlib import Path
import nbformat as nb
from nbclient import NotebookClient
import os
os.chdir(Path(__file__).resolve().parent)
cells=[]
def section(question,code):
    cells.extend([nb.v4.new_markdown_cell('## '+question),nb.v4.new_code_cell(code)])
section('Which sheets and columns describe the store?',"""from pathlib import Path
import openpyxl, pandas as pd
out=Path('../data/clean')
w=openpyxl.load_workbook('../data/raw/online_retail_II.xlsx',read_only=True)
for sheet in w:
    print(sheet.title,sheet.max_row-1,sheet.max_column,next(sheet.values))
w.close()
# Load once. Remove the condition when refreshing the source.
if not (out/'stage.csv').exists():
    %run load.py""")
section('Are there missing buyers, overlapping dates or unusual quantities?',"%run audit.py")
section('Which lines count toward net sales and which sales reversed quickly?',"%run clean.py")
section('Who is late and how does each rule perform over 90 days?',"%run risk.py")
section('Do the MySQL and Python contact lists agree?',"""sql=(out/'analysis.tsv').read_text().split('priority\\tbuyer')[1].split('flagged_buyers')[0].splitlines()[1:]
ids=[r.split('\\t')[1] for r in sql if r]
assert set(ids)==set(b.index[b.flag])
print(len(ids),'matched customer IDs')
display(b[b.baseline].nlargest(10,'net')[['country','last','orders','gbp','reason','action']])""")
doc=nb.v4.new_notebook(cells=cells,metadata={'kernelspec':dict(name='python3',display_name='Python 3',language='python')})
nb.write(doc,'retention.ipynb')
try: NotebookClient(doc,timeout=600,kernel_name='python3').execute()
finally: nb.write(doc,'retention.ipynb')
print('All notebook checks passed')
