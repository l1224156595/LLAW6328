# build_deck.py

- 原始文件名称：`build_deck.py`
- 原始完整相对路径：`6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/build_deck.py`
- 所属课程节次/类别：作业 / Other
- 文件格式：PY
- 原始页数/幻灯片数量：不适用或无法可靠确定
- SHA-256：`e7815954fa635cd0e62c15006fb2d20c172f02c2c02bc36b4fba0271915dba99`
- 转换状态：**完整转换**
- 未能提取的内容：未检测到文字提取缺口（不等同于人工校对完成）

---

```py
from pathlib import Path
import json
import re
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.xmlchemy import OxmlElement
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from content import SLIDES, SOURCES

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / '_build'
BG='F3F3F3'; BLACK='000000'; TEAL='0C343D'; PALE='BED4D8'; RULE='B4BFC1'; GRAY='525C5F'
TITLE_FONT='Urbanist ExtraBold'
BODY_FONT='Open Sans'
prs = Presentation()
prs.slide_width=Pt(720); prs.slide_height=Pt(405)
prs._element.set('embedTrueTypeFonts','1')
prs._element.set('saveSubsetFonts','0')
prs.core_properties.title='Group 16 | CSH | From Award to Recovery'
prs.core_properties.subject='LLAW6328 Maritime Arbitration Law — Class 9'
prs.core_properties.author='Chen Shuanghe (CSH)'
prs.core_properties.keywords='Group 16; Hong Kong award; Mainland enforcement; classroom outline'
prs.core_properties.comments='Native editable text and shapes. Reconstructed from the supplied group PDF visual template. Proposed Beijing forum subject to maritime allocation confirmation.'
metrics=[]

def colour(v): return RGBColor.from_string(v)

def text(s,x,y,w,h,txt,size=15.3,bold=False,color=BLACK,align=PP_ALIGN.LEFT,font=BODY_FONT,leading=1.18):
    box=s.shapes.add_textbox(Pt(x),Pt(y),Pt(w),Pt(h)); tf=box.text_frame
    tf.clear(); tf.word_wrap=True
    tf.margin_left=tf.margin_right=Pt(0); tf.margin_top=tf.margin_bottom=Pt(0)
    for i,line in enumerate(txt.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.text=line; p.alignment=align; p.space_before=Pt(0); p.space_after=Pt(0)
        p.line_spacing=1.0*leading
        for r in p.runs:
            r.font.name=font; r.font.size=Pt(size); r.font.bold=bold; r.font.color.rgb=colour(color)
            r._r.get_or_add_rPr().set('lang','en-GB')
    box.name=f'Text {len(s.shapes)}: {txt[:55].replace(chr(10)," / ")}'
    metrics.append(dict(slide=len(prs.slides),shape=box.name,x=x,y=y,w=w,h=h,size=size,text=txt))
    return box

def rect(s,x,y,w,h,fill=None,line=None,shape=MSO_SHAPE.RECTANGLE,lw=.8):
    a=s.shapes.add_shape(shape,Pt(x),Pt(y),Pt(w),Pt(h))
    if fill: a.fill.solid(); a.fill.fore_color.rgb=colour(fill)
    else: a.fill.background()
    if line: a.line.color.rgb=colour(line); a.line.width=Pt(lw)
    else: a.line.fill.background()
    effects=OxmlElement('a:effectLst'); a._element.spPr.append(effects)
    for ref in a._element.xpath('./p:style/a:effectRef'): ref.set('idx','0')
    return a

def line(s,x,y,x2,y2,color=RULE,width=1,arrow=False,dashed=False):
    a=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Pt(x),Pt(y),Pt(x2),Pt(y2))
    a.line.color.rgb=colour(color); a.line.width=Pt(width)
    a._element.spPr.append(OxmlElement('a:effectLst'))
    for ref in a._element.xpath('./p:style/a:effectRef'): ref.set('idx','0')
    ln=a._element.spPr.get_or_add_ln()
    if arrow:
        el=OxmlElement('a:tailEnd'); el.set('type','triangle'); el.set('w','sm'); el.set('len','sm'); ln.append(el)
    if dashed:
        el=OxmlElement('a:prstDash'); el.set('val','dash'); ln.append(el)
    return a

def cite(s,x,y,w,txt,size=10.8,h=28): return text(s,x,y,w,h,txt,size,color=GRAY,leading=1.12)
def h(s,x,y,w,txt,size=16): return text(s,x,y,w,40,txt,size,True)
def bullet(s,x,y,w,txt,size=14.3,hgt=36):
    text(s,x,y,9,20,'•',size,color=TEAL)
    return text(s,x+13,y,w-13,hgt,txt,size,leading=1.20)

def base(idx):
    s=prs.slides.add_slide(prs.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb=colour(BG)
    # Fixed elements reproduce the group's content-page template as editable shapes.
    rect(s,-193.5,11.25,246,246,PALE,shape=MSO_SHAPE.OVAL)
    rect(s,670.5,156.75,287.25,287.25,'134F5C',shape=MSO_SHAPE.OVAL)
    rect(s,703.5,189.75,221.25,221.25,BG,shape=MSO_SHAPE.OVAL)
    for j,x in enumerate([558,588,618,648]):
        rect(s,x,18.75,15.75,16.5,TEAL if j!=2 else BG,TEAL if j==2 else None,MSO_SHAPE.OVAL,2.0)
    title=SLIDES[idx]['title']
    text(s,60,44,600,73,title,28,False,align=PP_ALIGN.CENTER,font=TITLE_FONT,leading=1.02)
    text(s,60,21,350,14,f'GROUP 16  /  CSH  /  {idx+1:02d}',8.5,color=GRAY)
    return s

def node(s,x,y,w,hgt,label,sz=14.1):
    a=rect(s,x,y,w,hgt,'FFFFFF',RULE,lw=.8)
    text(s,x+5,y+10,w-10,hgt-12,label,sz,True,align=PP_ALIGN.CENTER,leading=1.13)
    return a

def add_notes(s,entry,number):
    parts=[f"SLIDE {number} — {entry['title'].replace(chr(10),' ')}",f"TARGET TIME: {entry['time']} seconds",'CORE CONCLUSION / 核心结论',entry['conclusion'],'ENGLISH SPEAKING SCRIPT',entry['en'],'中文翻译',entry['zh'],'LEGAL AUTHORITIES / 完整法律依据']
    if entry.get('case_law'): parts.append(entry['case_law'])
    for key,description in entry['laws']:
        name,url=SOURCES[key]; parts.extend([name+': '+description,url])
    parts.append('Q&A / 课堂问答')
    parts.extend('• '+q for q in entry['qa'])
    if number in [3,7,8]:
        parts.append('FORUM FLAG: Beijing Fourth Intermediate People’s Court is retained at the user’s express instruction as the proposed classroom forum. The maritime-specialist allocation issue is unresolved; do not treat its jurisdiction as verified. See Legal Check, item J1.')
    s.notes_slide.notes_text_frame.text='\n\n'.join(parts)

# 1 — one sequential track plus a distinct protective track.
s=base(0)
text(s,60,132,600,22,'THE SELLER’S PLAN',12.5,True,color=TEAL)
labels=['Identify\nclaims','File the\napplication','Court\nacceptance','Judicial\nreview','Compulsory\nexecution','Recovery']
xs=[60,162,264,366,468,570]
for i,(x,lab) in enumerate(zip(xs,labels)):
    node(s,x,172,90,68,lab,12.5)
    if i<5: line(s,x+90,206,x+101,206,TEAL,1.2,True)
cite(s,60,250,195,'Award ¶¶7–8; Arrangement Arts. 3–5')
cite(s,264,250,190,'SPC Judicial Review Provisions,\nArts. 9, 11; Arrangement Art. 7')
cite(s,468,250,192,'Civil Procedure Law,\nArts. 251–253, 255, 258')
line(s,179,309,549,309,TEAL,1.5,True)
text(s,198,286,330,20,'PROPERTY PRESERVATION',15.2,True,color=TEAL,align=PP_ALIGN.CENTER)
text(s,179,321,416,22,'Available before or after acceptance, on application',13.0)
cite(s,179,348,475,'2020 Supplemental Arrangement, Art. 4 → Arrangement Art. 6(2)')
add_notes(s,SLIDES[0],1)

# 2 — the award fixes three obligations with distinct execution treatment.
s=base(1)
for x in [254,464]: line(s,x,135,x,343,RULE,.8)
cols=[60,270,480]
h(s,60,134,182,'USD 7.5 million',18.2)
cite(s,60,163,180,'Award ¶7; Contract Art. 7(4)(b)–(c)',10.2)
bullet(s,60,194,180,'Payable within 14 days',14.4,37)
bullet(s,60,238,180,'Main claim: outstanding principal',14.4,42)
text(s,60,293,180,44,'Generally 2 years from\nthe payment period’s end',12.5)
cite(s,60,337,185,'Arrangement Art. 5; CPL Art. 250',10.4)
h(s,270,134,182,'RMB 400,000',18.2)
text(s,270,162,180,23,'Tribunal fees / expenses',13.1)
cite(s,270,185,180,'Award ¶8',10.5)
bullet(s,270,214,180,'Buyer bears the total',14.2,34)
bullet(s,270,251,180,'Seller: actual advances only',14.2,42)
bullet(s,270,301,180,'Verify records; deduct prior recovery',13.7,42)
h(s,480,134,180,'Legal + other costs',17.3)
cite(s,480,164,180,'Award ¶8',10.5)
bullet(s,480,195,180,'Liability fixed; amount open',14.2,42)
bullet(s,480,245,180,'Agree the sum, or ask\nthe arbitrator to quantify',13.8,58)
bullet(s,480,309,180,'Claim once quantified',14.2,36)
line(s,60,360,660,360,RULE,.8)
for x,label in zip(cols,['FIXED PRINCIPAL','EVIDENCED REIMBURSEMENT','AWAIT QUANTIFICATION']):
    text(s,x,366,184,15,label,10.7,True,color=TEAL)
add_notes(s,SLIDES[1],2)

# 3 — core documents versus additional filing requirements and evidence.
s=base(2)
line(s,319,135,319,327,RULE,.8)
h(s,60,135,246,'Three core documents',17)
cite(s,60,163,240,'Mainland–Hong Kong Arrangement, Art. 3',10.8)
for j,lab in enumerate(['1   Enforcement application','2   Arbitral award','3   Arbitration agreement']):
    text(s,60,199+j*36,245,30,lab,15.2,True)
text(s,60,309,246,42,'Contract dated 2 March 2023,\nArticle 3(1)',12.8,color=GRAY)
h(s,340,135,320,'Additional requirements',17)
cite(s,340,163,320,'Arrangement Art. 4',10.8)
bullet(s,340,190,320,'Party details, requests / reasons and asset information',14,39)
bullet(s,340,234,320,'Company registration; Chinese application; certified Chinese translations',14,56)
text(s,340,299,320,19,'Procedural / evidential support',12.6,True,color=TEAL)
text(s,340,320,320,31,'Authorisation • payment records • asset leads',12.8)
line(s,60,352,660,352,RULE,.8)
text(s,60,359,600,18,"Proposed filing court: Beijing Fourth Intermediate People's Court*",12.4,True)
cite(s,60,378,600,'*Maritime-court allocation to be confirmed. Arrangement Arts. 1–2; SPC Maritime Scope, item 87.',9.4,h=13)
add_notes(s,SLIDES[2],3)

# 4 — acceptance and approval remain distinct, with a conditional refusal branch.
s=base(3)
for x,lab in [(60,'1  ACCEPTANCE'),(264,'2  EXAMINATION'),(468,'3  APPROVAL → EXECUTION')]:
    text(s,x,133,192,25,lab,12.4,True,color=TEAL)
line(s,246,145,258,145,TEAL,1.1,True); line(s,450,145,462,145,TEAL,1.1,True)
text(s,60,169,180,58,'Decision: within 7 days\nNotice: within 5 days\nafter acceptance',12.8,leading=1.10)
cite(s,60,231,185,'SPC Judicial Review Provisions, Art. 9',10.4)
text(s,264,169,185,46,'Collegial panel\nInquiry of the parties',14.3)
cite(s,264,224,190,'SPC Judicial Review Provisions, Art. 11',10.5)
text(s,468,169,190,48,'Judicial approval is\nrequired before recovery',14.7,True)
text(s,60,264,600,20,'LIMITED REVIEW — NO GENERAL REHEARING OF THE MERITS',12.6,True,color=TEAL)
text(s,60,289,600,39,'Agreement • procedural fairness • authority / procedure • binding effect\nArbitrability • public interest',13.7)
cite(s,60,332,285,'Mainland–Hong Kong Arrangement, Art. 7')
text(s,60,356,182,20,'ONLY IF REFUSAL IS PROPOSED',10.4,True,color=TEAL)
text(s,245,355,415,20,'Intermediate Court → Higher Court → SPC*',12.5,True)
cite(s,245,374,415,'*If the Higher Court agrees with refusal. SPC Reporting Provisions, Art. 2.',9.7,h=14)
add_notes(s,SLIDES[3],4)

# 5 — liquid funds and real estate require different execution work.
s=base(4)
line(s,348,135,348,330,RULE,.8)
h(s,60,135,267,'BANK ACCOUNTS',16.5)
cite(s,60,163,267,'Civil Procedure Law, Art. 253',11)
text(s,60,193,267,42,'Bank of China + other\nMainland bank accounts',14.8)
text(s,60,248,267,45,'Investigation → Freezing\n→ Transfer',16,True,color=TEAL)
text(s,60,302,267,40,'Target liquid funds first: our strategy,\nsubject to the court’s measures.',12.4)
h(s,370,135,290,'BEIJING PROPERTY',16.5)
cite(s,370,163,285,'Civil Procedure Law, Arts. 255, 258',11)
text(s,370,193,287,35,'Property near Tiananmen Square',14.8)
text(s,370,235,287,45,'Ownership check → Seizure\n→ Judicial sale',16,True,color=TEAL)
text(s,370,290,285,43,'Check mortgages, earlier seizures and\npriority rights → net recovery may fall.',12.5)
cite(s,370,334,285,'SPC Online Judicial Auction Provisions, Art. 6(2)',10.2)
line(s,60,354,660,354,RULE,.8)
cite(s,60,361,600,'Execution notice: CPL Art. 251  •  Asset reporting: Art. 252\nAsset investigation: SPC Property Investigation Provisions, Arts. 1–2',10.4,h=29)
add_notes(s,SLIDES[4],5)

# 6 — parallel preservation is available before and after acceptance.
s=base(5)
xs=[60,210,360,510]
labs=['Filing','Acceptance','Judicial review','Execution']
for i,(x,lab) in enumerate(zip(xs,labs)):
    node(s,x,132,132,38,lab,13)
    if i<3: line(s,x+132,151,x+149,151,TEAL,1.1,True)
line(s,66,206,642,206,TEAL,1.5,True)
text(s,143,182,440,20,'PROPERTY PRESERVATION — before / after acceptance',12.4,True,color=TEAL)
cite(s,60,218,600,'2020 Supplemental Arrangement, Art. 4 (adding Arrangement Art. 6(2))',11)
h(s,60,254,279,'Justify the request',15)
text(s,60,281,279,47,'Bank funds + Beijing property\nEvidence, asset leads, supported amount',13.6)
cite(s,60,333,279,'CPL Art. 105; SPC Preservation Provisions, Art. 1',10.3)
h(s,370,254,290,'Control the risk and timing',15)
text(s,370,281,290,48,'Security may be required; error may cost\n48-hour ruling only if urgent',13.6)
cite(s,370,333,290,'CPL Arts. 103, 108; SPC Preservation Provisions, Art. 4',10.3)
line(s,60,358,660,358,RULE,.8)
text(s,60,365,600,18,'Renewal: apply at least 7 days before expiry  [SPC Preservation Provisions, Art. 18]',11.1,True,color=TEAL)
add_notes(s,SLIDES[5],6)

# 7 — actual application prayers, with evidence-dependent placeholders.
s=base(6)
rect(s,60,121,600,255,'FFFFFF',RULE,lw=.8)
text(s,77,132,565,39,'APPLICATION FOR RECOGNITION AND ENFORCEMENT\nOF A HONG KONG ARBITRAL AWARD',14.6,True,align=PP_ALIGN.CENTER,leading=1.04)
text(s,77,178,565,20,"To: Beijing Fourth Intermediate People's Court*",13.3)
text(s,77,201,565,20,'Applicant: [Seller]                         Respondent: [Buyer]',13)
h(s,77,232,565,'I. RELIEF SOUGHT',13.2)
requests=[
    '1.  Recognise and enforce the Final Award dated [date].',
    '2.  Order payment of USD 7,500,000.  [Award ¶7]',
    '3.  Order reimbursement of RMB [verified unpaid advance] within the\n     RMB 400,000 tribunal-fee total.  [Award ¶8; payment records]',
    '4.  Take appropriate execution measures against the Buyer’s Mainland assets.'
]
ys=[256,280,304,347]
for yy,txt in zip(ys,requests): text(s,77,yy,565,40,txt,12.8,leading=1.16)
cite(s,60,378,600,'*Maritime allocation to confirm. Legal / other costs: unquantified; no sum claimed. Arrangement Arts. 3–4.',9.4,h=14)
add_notes(s,SLIDES[6],7)

# 8 — document continuation connects every prayer with facts and annexes.
s=base(7)
rect(s,60,121,600,249,'FFFFFF',RULE,lw=.8)
line(s,443,135,443,359,RULE,.7)
h(s,77,134,353,'II. FACTS AND GROUNDS',13.4)
items=[
    ('A. Contract and Hong Kong arbitration','2 March 2023 • Art. 3(1) • Hong Kong seat'),
    ('B. Final Award and payment obligations','Award ¶7: USD 7.5m; ¶8: tribunal fees / costs'),
    ('C. Non-compliance after the payment period','[Confirm expiry and unpaid balance]'),
    ('D. Applicable regime, forum and timely filing','Arrangement Arts. 1–2, 5; CPL Art. 250\n[Confirm dates and maritime-court allocation]')
]
for yy,(head,body) in zip([162,209,256,303],items):
    text(s,77,yy,353,22,head,12.2,True)
    text(s,77,yy+20,353,35,body,11.8,leading=1.13)
h(s,458,134,184,'III. ASSETS',13.4)
text(s,458,163,184,43,'Bank of China accounts\nBeijing real property',12.5)
cite(s,458,210,184,'[Account / title details to verify]',10.3)
h(s,458,239,184,'IV. ANNEXES',13.4)
text(s,458,266,184,94,'Award • arbitration agreement\nRegistration • authorisation\nRequired Chinese translations\nPayment records • asset leads',11.8,leading=1.40)
text(s,60,375,600,18,'Award → Application → Judicial Review → Execution → Recovery',12.8,True,color=TEAL,align=PP_ALIGN.CENTER)
add_notes(s,SLIDES[7],8)

# Font instancing keeps PowerPoint's rendering and embedding stable.
def make_font(src,dest,axes,family,bold=False):
    f=instantiateVariableFont(TTFont(src),axes,inplace=False)
    for nid,val in [(1,family),(2,'Bold' if bold else 'Regular'),(4,family+(' Bold' if bold else '')),(6,(family+('-Bold' if bold else '')).replace(' ','')),(16,family),(17,'Bold' if bold else 'Regular')]:
        f['name'].setName(val,nid,3,1,0x409)
    f['OS/2'].fsSelection=(f['OS/2'].fsSelection & ~0x60) | (0x20 if bold else 0x40)
    f['head'].macStyle=1 if bold else 0
    f.save(dest)

font_dir=ASSETS/'fonts'
for dest,src,axes,family,bold in [
    ('Urbanist-ExtraBold.ttf','Urbanist.ttf',{'wght':800},TITLE_FONT,False),
    ('OpenSans-Regular.ttf','OpenSans.ttf',{'wght':400,'wdth':100},BODY_FONT,False),
    ('OpenSans-Bold.ttf','OpenSans.ttf',{'wght':700,'wdth':100},BODY_FONT,True)]:
    if not (font_dir/dest).exists(): make_font(font_dir/src,font_dir/dest,axes,family,bold)

prs.save(ROOT/'Group16_CSH_Enforcement_Process.pptx')
(ASSETS/'layout_metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')

md=['# Group 16 — CSH 演讲备注','',
    '课程：HKU LLAW6328 Maritime Arbitration Law · Class 9  ',
    '讲者：Chen Shuanghe（CSH）  ',
    '目标：8分钟（分配合计480秒；英文正文以提供的《口述稿V2.docx》为基础，作法律精度及页面衔接调整）。','',
    '## 使用及插入位置','',
    '源材料仅有组员PDF，没有可编辑组内PPT。本文件为独立8页可编辑CSH部分，按PDF第5—9页的视觉母版重建。应插入原PDF第9页之后、第10页“Resisting enforcement”之前；未改动其他组员文件。','',
    '根据用户明确选择，保留“北京四中院”作为拟选课堂法院，并在相关页面、备注及法律核验文件标注海事专门管辖待确认；不能据此认定其管辖已核验通过。英文申请为课堂大纲，正式内地申请应为中文。','',
    '英文讲稿词数及时间为排练估算，应以实际计时为准。每页完整备注亦已嵌入PPT Speaker Notes。','']
counts=[]
for i,e in enumerate(SLIDES,1):
    wc=len(re.findall(r"\b[\w’'-]+\b",e['en'])); counts.append(wc)
    md.extend([f"## Slide {i} — {e['title'].replace(chr(10),' ')}",'',f"预计时间：{e['time']}秒 · 英文约{wc}词",'',f"核心法律结论：{e['conclusion']}",'','### English script','',e['en'],'','### 中文翻译','',e['zh'],'','### 对应法律依据',''])
    if e.get('case_law'): md.extend([e['case_law'],''])
    for key,desc in e['laws']:
        name,url=SOURCES[key]; md.append(f'- [{name}]({url}) — {desc}')
    md.extend(['','### 课堂问答',''])
    md.extend('- '+q for q in e['qa']); md.extend(['','---',''])
md.extend(['## 时间核对','',f"英文正文合计约{sum(counts)}词；按分配480秒计算约{sum(counts)/8:.0f}词/分钟（包含过渡和停顿）。分配：25 + 75 + 80 + 75 + 75 + 70 + 40 + 40 = 480秒。",''])
(ROOT/'Group16_CSH_Slide_Notes.md').write_text('\n'.join(md),encoding='utf-8')
print(json.dumps({'slides':len(prs.slides),'english_words':sum(counts),'seconds':sum(e['time'] for e in SLIDES),'shapes':sum(len(s.shapes) for s in prs.slides)},indent=2))

```
