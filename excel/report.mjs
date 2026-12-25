import fs from 'node:fs/promises'
import {createRequire} from 'node:module'
const {Workbook,SpreadsheetFile,FileBlob}=createRequire(import.meta.url)('@oai/artifact-tool')
const d=JSON.parse(await fs.readFile('data/clean/report.json','utf8'))
const w=Workbook.create({defaultFont:'Helvetica Neue'})
const money='"£"#,##0.00', blue='#123452',teal='#0C7067', abc='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
const names=['KPI Summary','Customer Contact List','Pivot Analysis','Data Quality','Validation','Monthly Sales','Buyer Base']
const [s,c,p,q,v,m,b]=names.map(n=>w.worksheets.add(n))
function init(t,title,widths){
 t.showGridLines=false
 const cell=a=>t.getRange(a)
 cell('A1').format.columnWidth=2
 widths.forEach((width,i)=>t.getCell(1,i+1).format.columnWidth=width)
 cell('B2').values=[[title]]
 cell('B2').format.font={name:'Helvetica Neue',bold:true,size:14,color:blue}
 cell('B2').format.rowHeight=26
 cell('B3').values=[[t.name]]
 cell('B3').format.font={size:10,color:teal}
 cell('A5').values=[['x']];cell('A5').format.font={color:'#CAD6DF'}
}
function table(t,headers,rows,name,row=5){
 const n=headers.length, end=rows.length+row
 const r=t.getRangeByIndexes(row-1,1,rows.length+1,n)
 r.values=[headers,...rows]
 r.format.font={name:'Helvetica Neue',size:10,color:blue}
 r.format.rowHeight=18
 if(name){let tbl=t.tables.add(r,true,name);tbl.style='TableStyleLight9';t.freezePanes.freezeRows(row)}
 let head=t.getRangeByIndexes(row-1,1,1,n)
 head.format.fill=blue;head.format.font={bold:true,color:'#FFFFFF',size:10}
 head.format.horizontalAlignment='center';head.format.rowHeight=23
 return r
}
function fmt(t,a,format){t.getRange(a).setNumberFormat(format)}
function date(x){return Date.parse(x)/86400000+25569}
init(s,'Retention review',[32,22,72])
init(c,'Review queue',[13,15,20,18,19,16,17,22,50,44,24])
init(p,'Exposure by segment',[27,22,22,22])
init(q,'Source checks',[26,22,22,67,20])
init(v,'90-day test',[18,18,16,15,15,15,14,16,14])
init(m,'Store revenue',[18,26,21,15])
init(b,'Known customers',[16,15,22,20,25,17,16,16])
const contact=table(c,['Queue','Customer','Group','Last order','Net sales','Personal','90 days','Risk','Reason','Action','Country'],d.contacts.map(r=>{r[3]=date(r[3]);return r}),'ReviewQueue')
fmt(c,'E6:E625','dd mmm yyyy');fmt(c,'F6:F625',money)
c.getRange('B6:B625').conditionalFormats.add('cellIs',{operator:'lessThanOrEqual',formula:10,format:{fill:'#FFE2B8',font:{bold:true,color:'#904212'}}})
table(b,['Customer','Orders','Group','Net sales','Country','Last order','Personal','90 days'],d.buyers.map(r=>{r[5]=date(r[5]);return r}),'Buyers')
fmt(b,'E6:E4274',money);fmt(b,'G6:G4274','dd mmm yyyy')
table(m,['Month','Country','Net sales','Orders'],d.sales.map(r=>{r[0]=date(r[0]+'-01');return r}),'Sales')
fmt(m,'B6:B312','mmm yyyy');fmt(m,'D6:D312',money)
table(q,['Issue','2009 to 2010','2010 to 2011'],d.checks)
table(q,['Cleaning step','Lines','Action','Reason','Remaining'],d.log,null,17)
q.getRange('B30').formulas=[['=HYPERLINK("https://doi.org/10.24432/C5CG6D","Chen (2012), UCI Online Retail II")']]
q.getRange('B30').format.font={color:teal,underline:'single'}
q.getRange('B29').values=[['Issue counts overlap. Exclusions in the second table are sequential.']]
table(v,['Cutoff','Group','Rule','Eligible','Absent','Flagged','Correct','Precision','Recall'],d.tests.map(r=>{r[0]=date(r[0]);r[2]=r[2]=='flag'?'Personal':'90 days';return r}),'Tests')
fmt(v,'B6:B21','dd mmm yyyy');fmt(v,'I6:J21','0.0%')
v.getRange('I6:J21').formulas=d.tests.map((_,i)=>['=IF(G'+(6+i)+'=0,"n.a.",H'+(6+i)+'/G'+(6+i)+')','=IF(F'+(6+i)+'=0,"n.a.",H'+(6+i)+'/F'+(6+i)+')'])
const pivot=p.pivotTables.add('Exposure',contact,p.getRange('B6'))
pivot.rowHierarchies.add(pivot.hierarchies.getItem('Group'))
pivot.columnHierarchies.add(pivot.hierarchies.getItem('90 days'))
const sales=pivot.dataHierarchies.add(pivot.hierarchies.getItem('Net sales'))
sales.summarizeBy='Sum';sales.name='Exposure';sales.numberFormat=money
pivot.layout.layoutType='Tabular'
p.getRange('B5').values=[['Yes covers the 90-day list. No covers additional personal-gap cases.']]
table(s,['9 Dec 2010 to 8 Dec 2011','Result','Interpretation'],[
 ['Net revenue',null,'Includes anonymous purchases and signed merchandise credits.'],
 ['Orders',null,'Invoices with at least one retained purchase line.'],
 ['Known buyers',null,'Customers with a retained purchase in the reporting year.'],
 ['Repeat rate',null,'Share of buyers with at least two orders.'],
 ['Personal rule',null,'Repeat buyers overdue against their own history or a fallback.'],
 ['Revenue exposed',null,'Past sales from personal-rule buyers. Future loss is unknown.'],
 ['90-day rule',null,'Recommended for a pilot. It performed better on both test dates.'],
 ['90-day exposure',null,'The two lists overlap. Do not add their revenue.'],
 ['On both lists',null,'Check timing and order history before offering discounts.'],
 ['Queue IDs missing',null,'Every candidate needs a customer ID.'],
 ['Limited history',null,'Fewer than three observed purchase dates in the personal list.']])
s.getRange('C6:C16').formulas=['SUM(\'Monthly Sales\'!D6:D312)','SUM(\'Monthly Sales\'!E6:E312)','COUNTA(\'Buyer Base\'!B6:B4274)','COUNTIFS(\'Buyer Base\'!C6:C4274,">=2")/C8','COUNTIF(\'Buyer Base\'!H6:H4274,"Yes")','SUMIFS(\'Buyer Base\'!E6:E4274,\'Buyer Base\'!H6:H4274,"Yes")','COUNTIF(\'Buyer Base\'!I6:I4274,"Yes")','SUMIFS(\'Buyer Base\'!E6:E4274,\'Buyer Base\'!I6:I4274,"Yes")','COUNTIFS(\'Buyer Base\'!H6:H4274,"Yes",\'Buyer Base\'!I6:I4274,"Yes")','COUNTBLANK(\'Customer Contact List\'!C6:C625)','COUNTIF(\'Customer Contact List\'!I6:I625,"Limited history")'].map(x=>['='+x])
fmt(s,'C6:C16','#,##0');for(const n of [6,11,13])fmt(s,'C'+n,money);fmt(s,'C9','0.00%')
s.getRange('C6:C16').format.font={size:10,bold:true,color:teal}
s.getRange('B18:D18').values=[['Queue position',1,'Enter 1 to 620 to look up a proposed action.']]
s.getRange('C18').format.fill='#FFF0C4'
s.getRange('B19').values=[['Customer and action']]
for(const [cell,col] of [['C19','C'],['D19','K']])s.getRange(cell).formulas=[["=IFERROR(XLOOKUP(C18,'Customer Contact List'!B6:B625,'Customer Contact List'!"+col+"6:"+col+"625),INDEX('Customer Contact List'!"+col+"6:"+col+"625,MATCH(C18,'Customer Contact List'!B6:B625,0)))"]]
w.recalculate()
console.log(s.getRange('C6:C16').values,s.getRange('C19:D19').values)
// Keep the Excel Desktop version with its two native slicers intact.
const dir='excel/outputs/rebuilt'
await fs.mkdir(dir,{recursive:true})
const path=dir+'/retention.xlsx'
await (await SpreadsheetFile.exportXlsx(w)).save(path)
for(const [i,range] of ['A1:D20','A1:L10','A1:E14','A1:F30','A1:J21','A1:E10','A1:I10'].entries()){
 const blob=await w.render({sheetName:names[i],range,scale:i===0?1:0.6,format:'png'})
 await fs.writeFile(i===0?'images/excel.png':'.local/tab'+i+'.png',new Uint8Array(await blob.arrayBuffer()))
}
const check=await SpreadsheetFile.importXlsx(await FileBlob.load(path))
console.log(check.worksheets.items.map(t=>t.name),check.worksheets.items[0].getRange('C6:C16').values)
check.worksheets.items[0].getRange('C18').values=[[2]]
check.recalculate()
console.log(check.worksheets.items[0].getRange('C19:D19').values)
