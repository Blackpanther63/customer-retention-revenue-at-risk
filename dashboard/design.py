"""Compose a high-resolution Power BI page canvas. All data remains in native visuals."""
import json, math
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
root=Path(__file__).parent
rep=root/'Retention.Report'
folder=rep/'definition'
resources=rep/'StaticResources/RegisteredResources'
resources.mkdir(exist_ok=True,parents=True)
def read(f): return json.loads(f.read_text(encoding='utf-8-sig'))
def put(f,o): f.write_text(json.dumps(o,indent=2),encoding='utf8')
def lit(x):return {'expr':{'Literal':{'Value':x}}}
def string(x):return lit("'"+x+"'")
def clr(c):return {'solid':{'color':string(c)}}
def style(**kwargs):return [{'properties':kwargs}]
off=lit('false')
on=lit('true')
ink='#102F35'
muted='#536D73'
teal='#007D75'
coral='#E56751'
S=2
W,H=1440,840
def box(x,y,w,h,c,r=0):
    d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),r*S,fill=c)
def txt(x,y,t,size,c=ink,b='b',anchor='lm'):
    font=ImageFont.truetype('C:/Windows/Fonts/'+{'b':'segoeuib','s':'seguisb','r':'segoeui','i':'segmdl2'}[b]+'.ttf',size*S)
    d.text((x*S,y*S),t,fill=c,font=font,anchor=anchor)
def line(pts,c,w=2):
    d.line([(int(x*S),int(y*S)) for x,y in pts],fill=c,width=int(w*S),joint='curve')
def panel(x,y,w,h,c='white'):
    box(x,y+4,w,h,'#DDE9E8',20)
    box(x,y+2,w,h,'#E3EDEC',20)
    box(x,y,w,h,c,20)
def heading(x,y,title,note,color):
    box(x+24,y+26,6,23,color,3)
    txt(x+43,y+36,title,22)
    txt(x+24,y+73,note,16,muted,'r')
labels=[['Net revenue','Orders placed','Known buyers','Repeat rate'],['Known buyers','Repeat rate','Personal flags','90-day flags'],['Personal flags','Personal exposure','90-day flags','90-day exposure']]
icons={'Net revenue':'£','Orders placed':'\ue7bf','Known buyers':'\ue716','Repeat rate':'\ue8ee','Personal flags':'\ue7c1','90-day flags':'\ue916','Personal exposure':'£','90-day exposure':'£'}
captions=['Sales overview','Customer retention','Revenue at risk']
notes=['Both December bars cover partial months.','Each cohort starts in the first month a buyer appears.','Exposure measures past sales. The two groups overlap.']
items=[]
for i,pf in enumerate(sorted((folder/'pages').glob('*/page.json'))):
    im=Image.new('RGB',(W*S,H*S),'#EEF4F3')
    d=ImageDraw.Draw(im)
    box(0,0,W,197,'#07383C')
    for x in range(W):line([(x,0),(x,196)],'#%02x%02x%02x'%(8,47+int(x*29/W),53+int(x*24/W)),1.05)
    for j in range(18):
        pts=[(x,73+58*math.sin((x-640+j*4)/92)+j*4) for x in range(537,1130,2)]
        line(pts,'#156060',.75)
    # An original gift mark and ribbon.
    box(38,32,68,68,'#93F1D3',19)
    box(54,64,36,20,ink,3)
    box(51,59,42,7,ink,2)
    box(70,59,4,26,'#93F1D3')
    for z in (-1,1):
        line([(72,59),(72+z*6,50),(72+z*12,49),(72+z*15,53),(72+z*13,57),(72,59)],ink,3)
    txt(124,46,'G I F T L I N E     /     R E T A I L   A N A L Y T I C S',13,'#98EBD3','b')
    txt(122,82,captions[i],38,'white')
    txt(1071,66,'Market',17,'white','s','rm')
    box(1091,39,311,56,'white',13)
    positions=[(1102,17,287,100)]
    for j,t in enumerate(labels[i]):
        x=38+j*345
        bg=['#B2F3DE','white','white','white'][j] if i!=2 else ['white','#B2F3DE','white','#FFD7CD'][j]
        panel(x,131,329,137,bg)
        icon=icons[t]
        accent=(j>=2 and i>0)
        box(x+20,148,40,40,('#FDEAE4' if accent else '#E1F5F0') if bg=='white' else '#FFFFFF',13)
        txt(x+40,168,icon,22,coral if accent else teal,'b' if icon=='£' else 'i','mm')
        txt(x+74,167,t,19,ink,'s')
        positions.append((x+8,174,313,100))
    if i<2:
        left=[802,490][i]
        panel(38,292,left,480)
        panel(58+left,292,1344-left,480)
        if i==0:
            heading(38,292,'Monthly net sales','Net merchandise revenue in GBP',teal)
            heading(58+left,292,'Sales by market','Right-click a bar to review buyers in that market.',coral)
        else:
            heading(38,292,'Purchase patterns','Known buyers by RFM segment',coral)
            heading(58+left,292,'Monthly cohort retention','Share returning by month since first purchase, through November 2011',teal)
        positions.extend([(60,392,left-44,354),(80+left,392,1300-left,354)])
    else:
        for j,t in enumerate(['90-day rule','Personal rule','Risk group']):
            x=38+j*461
            panel(x,289,442,70)
            txt(x+20,324,t,17,ink,'s')
            positions.append((x+149,274,275,100))
        panel(38,381,1364,391)
        heading(38,381,'Customer review queue','90-day candidates first, followed by additional personal flags. Each buyer appears once.',coral)
        positions.append((60,474,1320,277))
    txt(40,805,'9 DEC 2010   –   8 DEC 2011',15,teal)
    txt(720,805,notes[i],16,muted,'s','mm')
    txt(1400,805,f'0{i+1}    /    03',16,ink,'b','rm')
    name='giftline'+str(i+1)+'.png'
    im.save(resources/name)
    items.append(dict(name=name,path=name,type='Image'))
    page=read(pf)
    page.update(width=W,height=H)
    img={'image':dict(name=string(name),url={'expr':{'ResourcePackageItem':dict(PackageName='RegisteredResources',PackageType=1,ItemName=name)}},scaling=string('Fit'))}
    page['objects']={'background':style(image=img,transparency=lit('0D'))}
    put(pf,page)
    visuals=sorted((pf.parent/'visuals').glob('*/visual.json'))
    assert len(visuals)==len(positions)
    for vf,(x,y,width,height) in zip(visuals,positions):
        obj=read(vf)
        obj['position'].update(x=x,y=y,width=width,height=height)
        v=obj['visual']
        v['visualContainerObjects']={'title':style(show=off),'background':style(show=off),'border':style(show=off)}
        k=v['visualType']
        props={}
        if k=='slicer':
            props={'header':style(show=off),'data':style(mode=string('Dropdown')),'items':style(fontColor=clr(ink),textSize=lit('13D'))}
        elif k=='card':
            props={'categoryLabels':style(show=off),'labels':style(color=clr(ink),fontSize=lit('23D'),fontFamily=string('Segoe UI Semibold'),labelDisplayUnits=lit('1D'))}
        elif k in ('clusteredColumnChart','barChart'):
            c=teal if k=='clusteredColumnChart' else coral
            props={'dataPoint':style(defaultColor=clr(c)),'categoryAxis':style(showAxisTitle=off,labelColor=clr(muted),fontSize=lit('10D')),'valueAxis':style(showAxisTitle=off,labelColor=clr(muted),fontSize=lit('10D'),gridlineColor=clr('#DCEAE8')),'labels':style(show=on,color=clr(ink),fontSize=lit('10D'),labelPrecision=lit('1L' if k=='clusteredColumnChart' else '0L'),labelDisplayUnits=lit('1000000D' if k=='clusteredColumnChart' else ('1000D' if i==0 else '1D')),labelPosition=string('OutsideEnd'))}
        else:
            props={'grid':style(rowPadding=lit('5D'),gridVertical=off,gridHorizontal=off),'columnHeaders':style(backColor=clr('#104A4E'),fontColor=clr('#FFFFFF'),fontFamily=string('Segoe UI Semibold'),fontSize=lit('12D')),'values':style(backColorPrimary=clr('#FFFFFF'),backColorSecondary=clr('#EDF7F4'),fontColorPrimary=clr(ink),fontColorSecondary=clr(ink),fontSize=lit('11D'))}
            if k=='tableEx':
                fields=v['query']['queryState']['Values']['projections']
                if len(fields)==7:
                    for index,prop in [(2,'country'),(6,'risk')]:
                        fields.insert(index,dict(field={'Column':dict(Expression={'SourceRef':{'Entity':'Buyers'}},Property=prop)},queryRef='Buyers.'+prop,nativeQueryRef=prop))
                for r,title in zip(fields,['Rank','Buyer ID','Market','Last order','Net revenue','Segment','Risk group','Reason for review','Suggested action']):
                    r['displayName']=title
            else:
                v['query']['queryState']['Rows']['projections'][0]['displayName']='Cohort'
        v['objects']=props
        put(vf,obj)
f=folder/'report.json'
o=read(f)
o['resourcePackages']=[a for a in o['resourcePackages'] if a['name']!='RegisteredResources']+[dict(name='RegisteredResources',type='RegisteredResources',items=items)]
put(f,o)
