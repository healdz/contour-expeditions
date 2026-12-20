"""Turn the Claude Doc launch to-do list into the formatted Google Sheet (as .xlsx to upload to Drive).

Tabs: Tasks (one row per task, Status/Owner/Priority dropdowns), Summary (live counts), Trip ideas, About.
The Google Sheet "Contour Expeditions: launch to-do list" in Zane's Drive was made from this on 2026-12-20.
"""
import json, re, xml.etree.ElementTree as ET
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.comments import Comment
import sys
# Usage: python3 -I build_todo_sheet.py DOC_READ.json OUT.xlsx
# DOC_READ.json: the Claude Docs read of the launch to-do list (its data object, with an 'xml' key).
x=json.load(open(sys.argv[1]))['xml']
root=ET.fromstring(x)
def txt(el):
    out='';links=[]
    for c in el:
        if c.tag=='text':
            out+=''.join(c.itertext())
            for l in c.iter('link'): links.append(l.get('href'))
        elif c.tag=='date': out+=c.get('value','')
        elif c.tag=='mention': out+='@'+c.get('name','')
    return re.sub(r'\s+',' ',out).strip(), links
rows=[]; trips=[]; notes=[]
h2=h3=None
for c in root:
    if c.tag=='paragraph':
        h=c.get('heading'); t,_=txt(c)
        if h=='2': h2=t; h3=None
        elif h=='3': h3=t
        elif h is None and h2 and h2!='Start here': notes.append((h2,h3 or '',t))
    elif c.tag=='list':
        for li in c:
            ps=[s for s in li if s.tag=='paragraph']
            t,links=txt(ps[0])
            for p in ps[1:]: t2,l2=txt(p); t+=' '+t2; links+=l2
            item=dict(section=h2,area=h3 or '',text=t,links=links,checked=li.get('checked')=='true')
            if h2=='Potential trips to add': trips.append(item)
            else: rows.append(item)
COLORS=dict(ink='1F2326',red='C8553D',green='3E5C4D',grey='EEF0F1')
def classify(r):
    t=r['text']
    owner='Claude' if '[Claude]' in t else 'Zane'
    fromlist='Yes' if re.search(r'\(from your list',t,re.I) else ''
    t=re.sub(r'\s*\(from your list([;,] ([^)]*))?\)',lambda m:(' ('+m.group(2)+')') if m.group(2) else '',t)
    t=t.strip()
    t=re.sub(r'\s*\[Claude\]\s*$','',t)
    t=t.replace('[Claude]','Claude').strip()
    t=re.sub(r'\s+([.,])',r'\1',t)
    done=r['checked'] or re.match(r'(Done|Accessibility check done)\b',t)
    parked=t.startswith('Parked')
    m=re.search(r'(20\d\d-\d\d-\d\d)',t)
    status='Done' if done and 'Still open' not in t else ('Parked' if parked else 'To do')
    if t.startswith('Accessibility check done'): status='In progress'
    if r['section']=='Business setup' and r['area']=='Legal entity and admin' and t.startswith('Get an EIN'): status='Done'; t+=' (EIN received 2026-12-17.)'
    pr='Top 10' if r['section']=='Start here' else ('Later' if re.match(r'(Optional|Later)\b',t) or r['section']=='Year 2 goals' else 'Normal')
    return dict(section=r['section'],area=r['area'] or '',task=t,status=status,owner=owner,priority=pr,fromlist=fromlist,
                updated=m.group(1) if (m and status=='Done') else '',link=(r['links'][0] if r['links'] else ''))
data=[classify(r) for r in rows]

wb=Workbook()
thin=Side(style='thin',color='D5D8DA')
hdr_fill=PatternFill('solid',fgColor=COLORS['ink']); hdr_font=Font(bold=True,color='FFFFFF',name='Arial',size=10)
body=Font(name='Arial',size=10)
def header(ws,row,cols):
    for i,h in enumerate(cols,1):
        c=ws.cell(row=row,column=i,value=h); c.fill=hdr_fill; c.font=hdr_font
        c.alignment=Alignment(vertical='center',wrap_text=True)
    ws.row_dimensions[row].height=22

# Tasks tab
ws=wb.active; ws.title='Tasks'
cols=['ID','Section','Area','Task','Status','Owner','Priority','From original list','Done on','Notes','Link']
header(ws,1,cols)
for i,d in enumerate(data,1):
    vals=[f'T{i:03d}',d['section'],d['area'],d['task'],d['status'],d['owner'],d['priority'],d['fromlist'],d['updated'],'',d['link']]
    for j,v in enumerate(vals,1):
        c=ws.cell(row=i+1,column=j,value=v); c.font=body
        c.alignment=Alignment(vertical='top',wrap_text=(j in (2,3,4,10)))
        c.border=Border(bottom=thin)
    if d['link']: ws.cell(row=i+1,column=11).hyperlink=d['link']; ws.cell(row=i+1,column=11).font=Font(name='Arial',size=10,color='1155CC',underline='single')
n=len(data)+1
for col,w in zip('ABCDEFGHIJK',[7,20,22,80,12,10,10,11,11,30,30]): ws.column_dimensions[col].width=w
ws.freeze_panes='E2'; ws.auto_filter.ref=f'A1:K{n}'
dv=[('E',['To do','In progress','Waiting','Done','Parked']),('F',['Zane','Claude','Zane + Claude']),('G',['Top 10','Normal','Later']),('H',['Yes'])]
for col,opts in dv:
    v=DataValidation(type='list',formula1='"'+','.join(opts)+'"',allow_blank=True); ws.add_data_validation(v); v.add(f'{col}2:{col}1000')
rng=f'A2:K1000'
ws.conditional_formatting.add(rng,FormulaRule(formula=['$E2="Done"'],fill=PatternFill('solid',fgColor='E3EDE7'),font=Font(color='5F6B64',strike=True)))
ws.conditional_formatting.add(rng,FormulaRule(formula=['$E2="Parked"'],fill=PatternFill('solid',fgColor='F1F1F1'),font=Font(color='7A7F83',italic=True)))
ws.conditional_formatting.add('G2:G1000',FormulaRule(formula=['$G2="Top 10"'],fill=PatternFill('solid',fgColor='F6DDD6'),font=Font(color='9A3A26',bold=True)))
ws.conditional_formatting.add('E2:E1000',FormulaRule(formula=['$E2="In progress"'],fill=PatternFill('solid',fgColor='FFF2CC')))
ws.conditional_formatting.add('E2:E1000',FormulaRule(formula=['$E2="Waiting"'],fill=PatternFill('solid',fgColor='FCE5CD')))
ws['D1'].comment=Comment('Source: "Contour Expeditions: launch to-do list (recommended)" Claude Doc, rev 55, copied 2026-12-20.','Claude')

# Summary tab
ss=wb.create_sheet('Summary')
ss['A1']='Contour Expeditions: launch to-do summary'; ss['A1'].font=Font(name='Arial',size=14,bold=True,color=COLORS['ink'])
ss['A2']='Counts update automatically from the Tasks tab.'; ss['A2'].font=Font(name='Arial',size=9,italic=True,color='666666')
header(ss,4,['Section','To do','In progress','Waiting','Done','Parked','Total','% done'])
secs=list(dict.fromkeys(d['section'] for d in data))
for i,s in enumerate(secs,5):
    ss.cell(row=i,column=1,value=s)
    for j,st in enumerate(['To do','In progress','Waiting','Done','Parked'],2):
        ss.cell(row=i,column=j,value=f'=COUNTIFS(Tasks!$B:$B,$A{i},Tasks!$E:$E,{ss.cell(row=4,column=j).coordinate.replace("4","$4")})')
    ss.cell(row=i,column=7,value=f'=SUM(B{i}:F{i})')
    ss.cell(row=i,column=8,value=f'=IF(G{i}=0,0,E{i}/G{i})')
last=4+len(secs); t=last+1
ss.cell(row=t,column=1,value='Total')
for j in range(2,8):
    L=ss.cell(row=4,column=j).column_letter; ss.cell(row=t,column=j,value=f'=SUM({L}5:{L}{last})')
ss.cell(row=t,column=8,value=f'=IF(G{t}=0,0,E{t}/G{t})')
for r in range(5,t+1):
    for c in range(1,9):
        cell=ss.cell(row=r,column=c); cell.font=Font(name='Arial',size=10,bold=(r==t)); cell.border=Border(bottom=thin)
    ss.cell(row=r,column=8).number_format='0%'
for c in range(1,9): ss.cell(row=t,column=c).fill=PatternFill('solid',fgColor=COLORS['grey'])
r=t+2
ss.cell(row=r,column=1,value='Open Top 10 items').font=Font(name='Arial',bold=True)
ss.cell(row=r+1,column=1,value=f'=COUNTIFS(Tasks!$G:$G,"Top 10",Tasks!$E:$E,"<>Done")')
ss.cell(row=r,column=3,value='Open items for Claude').font=Font(name='Arial',bold=True)
ss.cell(row=r+1,column=3,value=f'=COUNTIFS(Tasks!$F:$F,"Claude",Tasks!$E:$E,"<>Done")')
ss.column_dimensions['A'].width=30
for col in 'BCDEFGH': ss.column_dimensions[col].width=12
ss.freeze_panes='A5'

# Trip ideas tab
ti=wb.create_sheet('Trip ideas')
header(ti,1,['ID','Trip','Where found','Group','Status','Notes','Link'])
k=0
for tr in trips:
    t=tr['text']
    m=re.match(r'(.*?):\s*found (?:in|on) (.*?)(?:\.\s+(.*))?$',t)
    if m: name,src,note=m.group(1),m.group(2),m.group(3) or ''
    else: name,src,note=t,'',''
    status='On the site' if ('already on the site' in name or 'Anillo de Picos' in name) else 'Not researched'
    k+=1
    vals=[f'I{k:03d}',name,src,tr['area'] or 'Saved links',status,note,tr['links'][0] if tr['links'] else '']
    for j,v in enumerate(vals,1):
        c=ti.cell(row=k+1,column=j,value=v); c.font=body; c.alignment=Alignment(vertical='top',wrap_text=j in (2,4,6)); c.border=Border(bottom=thin)
    if vals[6]: ti.cell(row=k+1,column=7).hyperlink=vals[6]; ti.cell(row=k+1,column=7).font=Font(name='Arial',size=10,color='1155CC',underline='single')
for col,w in zip('ABCDEFG',[7,40,22,34,16,50,40]): ti.column_dimensions[col].width=w
ti.freeze_panes='C2'; ti.auto_filter.ref=f'A1:G{k+1}'
v=DataValidation(type='list',formula1='"Not researched,Researching,Shortlisted,On the site,Dropped"',allow_blank=True); ti.add_data_validation(v); v.add('E2:E1000')

# About tab
ab=wb.create_sheet('About')
lines=[('Contour Expeditions: launch to-do list',True),
('This sheet is the shared to-do list for Contour Expeditions. Any Claude chat or widget can read it. Copied on 2026-12-20 from the Claude Doc "Contour Expeditions: launch to-do list (recommended)", which stays as it was.',False),
('',False),('How the Tasks tab works',True),
('One row per task. Keep the ID when a task changes; add new tasks at the bottom with the next ID (T###).',False),
('Status: To do, In progress, Waiting (on someone else), Done, Parked.',False),
('Owner: Zane, Claude (Claude can do it on the site once Zane gives the content or a decision), or Zane + Claude.',False),
('Priority: Top 10 (the "Start here" list: finish before promoting the site or taking a deposit), Normal, Later.',False),
('"Start here" rows repeat items that also appear in their own section, so a widget counting open work can skip Section = "Start here" to avoid double counting.',False),
('From original list: Yes means the item came from the first 25-item business to-do list.',False),
('Done on: the date the item was finished (YYYY-MM-DD), when known.',False),
('',False),('Section notes from the original doc',True)]
for s,a,t in notes: lines.append((f'{s}{" / "+a if a else ""}: {t}',False))
for i,(t,b) in enumerate(lines,1):
    c=ab.cell(row=i,column=1,value=t); c.font=Font(name='Arial',size=12 if b and i==1 else 10,bold=b); c.alignment=Alignment(wrap_text=True,vertical='top')
ab.column_dimensions['A'].width=120
wb.save(sys.argv[2])
print(len(data),'tasks',k,'ideas',len(secs),'sections')
from collections import Counter; print(Counter(d['status'] for d in data), Counter(d['owner'] for d in data))
