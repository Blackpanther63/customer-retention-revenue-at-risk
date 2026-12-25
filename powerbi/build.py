"""Build a local Power BI project from the verified CSV extracts."""
import csv,json,uuid
from pathlib import Path
base=Path(__file__).resolve().parent
src=base.parent/'data/clean'
report=base/'Retention.Report'
model=base/'Retention.SemanticModel'
schemas='https://developer.microsoft.com/json-schemas/fabric/item/'
def save(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,indent=2),encoding='utf8')
save(base/'Retention.pbip',{'version':'1.0','artifacts':[{'report':{'path':report.name}}],'settings':{'enableAutoRecovery':True}})
save(report/'definition.pbir',{'version':'4.0','datasetReference':{'byPath':{'path':'../'+model.name}}})
save(model/'definition.pbism',{'version':'1.0','settings':{}})
tables=[]
def table(name,file,fields):
    cols=[]
    casts=[]
    for pair in fields.split():
        key,_,kind=pair.partition('/')
        typ,m={'i':('int64','Int64.Type'),'d':('dateTime','type date'),'n':('double','type number'),'':('string','type text')}[kind]
        col=dict(name=key,dataType=typ,sourceColumn=key,summarizeBy='none')
        if kind=='d': col['formatString']='dd MMM yyyy'
        if key=='gbp': col['formatString']='£#,0.00'
        cols.append(col)
        casts.append('{"'+key+'", '+m+'}')
    expr=['let','    Source = Csv.Document(File.Contents("'+str(src/file)+'"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),','    Typed = Table.TransformColumnTypes(Headers, {'+', '.join(casts)+'}, "en-US")','in','    Typed']
    tables.append(dict(name=name,columns=cols,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))]))
table('Sales','daily.csv','day/d country pence/i lines/i orders/i')
table('Buyers','model.csv','customer last/d orders/i country net/i dates/i median/n recency/i R/i F/i M/i segment risk reason action priority/i personal simple queue/i')
table('Cohorts','cohort.csv','country cohort age/i active/i')
countries=set()
for file in ['daily.csv','model.csv','cohort.csv']:
    with (src/file).open(encoding='utf8') as f:countries.update(r['country'] for r in csv.DictReader(f))
with (src/'country.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.writer(f);w.writerow(['Country']);w.writerows([[x] for x in sorted(countries)])
table('Market','country.csv','Country')
tables.append({'name':'Calendar','dataCategory':'Time','columns':[{'type':'calculatedTableColumn','name':'Date','dataType':'dateTime','sourceColumn':'[Date]','isKey':True,'formatString':'dd MMM yyyy','summarizeBy':'none'},{'type':'calculatedTableColumn','name':'Month','dataType':'string','sourceColumn':'[Month]','summarizeBy':'none'}],'partitions':[{'name':'Calendar','mode':'import','source':{'type':'calculated','expression':'ADDCOLUMNS(CALENDAR(DATE(2010,12,9),DATE(2011,12,8)), "Month", FORMAT([Date],"yyyy-MM"))'}}]})
gbp='£#,0.00';pct='0.00%';num='#,0'
measures={
'Net revenue':('SUM(Sales[pence]) / 100',gbp),
'Orders placed':('SUM(Sales[orders])',num),
'Known buyers':('COUNTROWS(Buyers)',num),
'Repeat rate':('DIVIDE(CALCULATE([Known buyers],Buyers[orders]>=2),[Known buyers])',pct),
'Personal flags':('CALCULATE([Known buyers],Buyers[personal]="Yes")',num),
'Revenue exposed':('CALCULATE(SUM(Buyers[net]),Buyers[personal]="Yes") / 100',gbp),
'Pilot flags':('CALCULATE([Known buyers],Buyers[simple]="Yes")',num),
'Pilot exposure':('CALCULATE(SUM(Buyers[net]),Buyers[simple]="Yes") / 100',gbp),
'Review revenue':('CALCULATE(SUM(Buyers[net]),KEEPFILTERS(Buyers[queue]>0))/100',gbp),
'Active buyers':('SUM(Cohorts[active])',num),
'Cohort retention':('DIVIDE([Active buyers],CALCULATE([Active buyers],Cohorts[age]=0))',pct)}
tables[0]['measures']=[dict(name=k,expression=x,formatString=y) for k,(x,y) in measures.items()]
rels=[dict(name=str(uuid.uuid5(uuid.NAMESPACE_URL,x)),fromTable=x,fromColumn='country',toTable='Market',toColumn='Country') for x in ['Sales','Buyers','Cohorts']]
rels.append(dict(name=str(uuid.uuid5(uuid.NAMESPACE_URL,'date')),fromTable='Sales',fromColumn='day',toTable='Calendar',toColumn='Date'))
roles=[dict(name=c+' only',modelPermission='read',tablePermissions=[dict(name='Market',filterExpression="'Market'[Country] = "+json.dumps(c))]) for c in ['United Kingdom','France']]
save(model/'model.bim',dict(name='Retention',compatibilityLevel=1567,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables,relationships=rels,roles=roles)))
(base/'measures.dax').write_text('\n\n'.join(k+' = '+x for k,(x,y) in measures.items()),encoding='utf8')
folder=report/'definition'
def schema(k,v):return {'$schema':schemas+'report/definition/'+k+'/'+v+'/schema.json'}
save(folder/'version.json',{**schema('versionMetadata','1.0.0'),'version':'2.0.0'})
save(folder/'report.json',{**schema('report','2.0.0'),'themeCollection':{'baseTheme':{'name':'CY24SU10','reportVersionAtImport':'5.55','type':'SharedResources'}}})
pages=['a000000000000000000'+str(i) for i in [1,2,3]]
save(folder/'pages/pages.json',{**schema('pagesMetadata','1.0.0'),'pageOrder':pages,'activePageName':pages[0]})
def field(s):
    is_m=s in measures
    t,k=('Sales',s) if is_m else s.split('.')
    return dict(field={('Measure' if is_m else 'Column'):dict(Expression={'SourceRef':{'Entity':t}},Property=k)},queryRef=t+'.'+k,nativeQueryRef=k)
def visual(kind,title,x,y,w,h,**roles):
    global counter
    counter+=1
    key=f'b{counter:019d}'
    query={'queryState':{role:{'projections':[field(s) for s in seq]} for role,seq in roles.items()}}
    def lit(x):return {'expr':{'Literal':{'Value':x}}}
    props={'show':lit('true'),'text':lit("'"+title+"'"),'fontSize':lit('13D'),'fontColor':{'solid':{'color':lit("'#123452'")}}}
    vis=dict(visualType=kind,query=query,visualContainerObjects={'title':[{'properties':props}]},drillFilterOtherVisuals=True)
    if kind=='card':
        vis['objects']={'labels':[{'properties':{'labelDisplayUnits':lit('1D'),'fontSize':lit('21D')}}],'categoryLabels':[{'properties':{'show':lit('false')}}]}
    if kind=='clusteredColumnChart':
        query['sortDefinition']={'sort':[{'field':field('Calendar.Month')['field'],'direction':'Ascending'}]}
    if kind=='barChart' and title=='Net sales by market':
        query['sortDefinition']={'sort':[{'field':field('Net revenue')['field'],'direction':'Descending'}]}
    if kind=='tableEx':
        query['sortDefinition']={'sort':[{'field':field(roles['Values'][0])['field'],'direction':'Ascending'}]}
    save(pg/'visuals'/key/'visual.json',{**schema('visualContainer','2.1.0'),'name':key,'position':dict(x=x,y=y,z=counter*1000,height=h,width=w,tabOrder=counter*1000),'visual':vis})
counter=0
for i,name in enumerate(['Sales Overview','Customer Retention','Revenue at Risk']):
    pg=folder/'pages'/pages[i]
    page={**schema('page','2.0.0'),'name':pages[i],'displayName':name,'displayOption':'FitToPage','height':720,'width':1280}
    if i==2:
        market=field('Market.Country')['field']
        page['filterConfig']={'filters':[dict(name='c0000000000000000001',field=market,type='Categorical',howCreated='Drillthrough')]}
        page['pageBinding']=dict(name='c0000000000000000002',type='Drillthrough',parameters=[dict(name='c0000000000000000003',boundFilter='c0000000000000000001',fieldExpr=market)])
    save(pg/'page.json',page)
    visual('slicer','Country',18,14,232,140,Values=['Market.Country'])
    for j,k in enumerate([['Net revenue','Orders placed','Known buyers','Repeat rate'],['Known buyers','Repeat rate','Personal flags','Pilot flags'],['Personal flags','Revenue exposed','Pilot flags','Pilot exposure']][i]):
        visual('card',k,256+j*252,14,248,140,Values=[k])
    if i==0:
        visual('clusteredColumnChart','Net sales by month   |   9 Dec 2010 to 8 Dec 2011   |   Partial Decembers',20,178,790,515,Category=['Calendar.Month'],Y=['Net revenue'],Tooltips=['Orders placed'])
        visual('barChart','Net sales by market',834,178,426,515,Category=['Market.Country'],Y=['Net revenue'],Tooltips=['Orders placed'])
    elif i==1:
        visual('barChart','Annual buyer segments',20,178,535,516,Category=['Buyers.segment'],Y=['Known buyers'],Tooltips=['Personal flags'])
        visual('pivotTable','Cohort retention through November 2011',570,178,690,516,Rows=['Cohorts.cohort'],Columns=['Cohorts.age'],Values=['Cohort retention'])
    else:
        visual('slicer','90-day pilot',20,170,235,110,Values=['Buyers.simple'])
        visual('slicer','Personal rule',268,170,230,110,Values=['Buyers.personal'])
        visual('slicer','Review group',508,170,750,110,Values=['Buyers.risk'])
        visual('tableEx','Review queue   |   Pilot first, then additional personal flags   |   Past sales in GBP',20,295,1240,405,Values=['Buyers.queue','Buyers.customer','Buyers.last','Review revenue','Buyers.segment','Buyers.reason','Buyers.action'])
print(len(countries),'markets',counter,'visuals')

