"""Build offline exam navigation from existing sources; never mutate sources."""
from __future__ import annotations
import collections,csv,hashlib,html,io,json,os,posixpath,re,shutil,sys,zipfile
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET
OUT=Path(__file__).resolve().parent;ROOT=OUT.parent
sys.path.insert(0,str(ROOT/'AI_READABLE/_work/deps'))
import pymupdf as fitz
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.worksheet.table import Table,TableStyleInfo

TOPICS=[
('00','考试入口','Exam Dashboard','如何快速找到考试要求、课件及原文？','exam examination 考试 deadline AI'),
('01','仲裁基础与法律框架','Arbitration Fundamentals','海事仲裁适用什么基本法律框架？','arbitration framework UNCITRAL Model Law 纽约公约 仲裁法'),
('02','仲裁协议与海事合同','Arbitration Agreements','如何识别海事合同中的仲裁协议问题？','agreement incorporation clause charterparty bill of lading separability 仲裁协议 并入'),
('03','仲裁地与法律选择','Seat and Governing Law','仲裁地和各层适用法如何识别？','seat governing law proper law jurisdiction 仲裁地 适用法'),
('04','仲裁规则机构与费用','Arbitration Rules and Costs','应查哪套机构规则、版本及费用资料？','LMAA HKMAG SIAC SCMA CMAC ARIAS costs fees 机构 规则 费用'),
('05','仲裁员任命与挑战','Arbitrators','仲裁员如何任命，何时涉及挑战？','appointment arbitrator challenge independence impartiality 任命 挑战 回避'),
('06','仲裁时效与程序启动','Time Bars and Commencement','如何识别时效和启动仲裁程序的问题？','time bar limitation commencement notice service 时效 启动 送达'),
('07','扣船与海事担保','Ship Arrest and Security','扣船和海事担保问题应查哪些资料？','ship arrest security maritime claim admiralty 船舶 扣船 担保'),
('08','临时措施与法院支持','Interim Measures','临时措施、禁令及法院支持如何定位？','interim measures injunction anti-suit stay tribunal court support 临时措施 禁令 中止'),
('09','裁决挑战认可与执行','Awards and Enforcement','裁决挑战、认可与执行应如何区分检索？','award challenge appeal recognition enforcement public policy 裁决 挑战 认可 执行'),
('10','调解与多层次争议解决','Mediation and ADR','调解及多层次争议解决条款如何定位？','mediation ADR escalation multi-tier negotiation 调解 多层次 协商'),
('11','合同设计与海事实务','Contract Drafting','如何定位争议解决条款设计及实务资料？','drafting recommend choice contract clause 合同 条款 设计'),
('12','综合案例','Case Studies','如何跨主题定位综合案例事实和课堂分析？','case study Septo Tintrade Shagang Daewoo 案例 综合'),
('13','案例与法条速查','Authorities','案例引注和法条编号在哪里出现？','case legislation authority section article rule 判例 法条'),
('14','考试答题工具','Exam Writing Tools','如何规划作答、核对引注并记录 AI 使用？','IRAC issue examination answer declaration 引注 作答 考试')]
DIRS={n:f'{n}_{cn}_{en}' for n,cn,en,q,k in TOPICS}
TYPES={'老师课件':'老师原始课件_Lecture Slides','指定阅读':'指定阅读_Required Readings','法律原文':'法律条文_Legislation','案例判决':'重点判例_Cases','课堂录音':'课堂录音_Transcripts','学生展示':'小组展示_Presentations','复习笔记':'中英复习笔记_Bilingual Notes','嘉宾观点':'指定阅读_Required Readings','考试要求':'中英复习笔记_Bilingual Notes'}
WARN='候选分类/索引匹配；未取得 ChatGPT 既有正文规格，未核验法律命题'
def save(path,s):
 p=(OUT/path).resolve();assert p.is_relative_to(OUT);p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(s,encoding='utf-8',newline='\n')
def dump(path,obj):save(path,json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def link(path,base):return quote(os.path.relpath(ROOT/path,OUT/base).replace('\\','/'),safe='/')
def mdtable(rows):
 def c(x):return str(x or '—').replace('|','\\|').replace('\n','<br>')
 return '\n'.join(['| '+' | '.join(c(x) for x in rows[0])+' |','| '+' | '.join('---' for x in rows[0])+' |']+['| '+' | '.join(c(x) for x in r)+' |' for r in rows[1:]])
def contents(r):
 if r.get('parts'):return ''.join((ROOT/p).read_text(encoding='utf-8').split('\n---\n\n',1)[1] for p in r['parts'])
 return (ROOT/r['output']).read_text(encoding='utf-8').split('\n---\n\n',1)[-1]
def raw(r):
 if '!/' not in r['source']:return (ROOT/r['source']).read_bytes()
 arc,name=r['source'].split('!/',1)
 with zipfile.ZipFile(ROOT/arc) as z:
  for i in z.infolist():
   nn=i.filename
   if not i.flag_bits&0x800:
    try:nn=nn.encode('cp437').decode('gb18030')
    except UnicodeError:pass
   if nn==name:return z.read(i)
 raise KeyError(r['source'])
def native_units(r):
 data=raw(r);ext=r['type']
 if ext=='PDF':
  d=fitz.open(stream=data,filetype='pdf')
  return [(i+1,'PDF 物理页',p.get_text('text',sort=True)) for i,p in enumerate(d)]
 if ext in ('DOCX','PPTX'):
  z=zipfile.ZipFile(io.BytesIO(data));units=[]
  if ext=='DOCX':
   parts=[p for p in z.namelist() if re.match(r'word/(document|footnotes|endnotes|comments|header\d+|footer\d+)\.xml$',p)]
   text='\n'.join(''.join(e.itertext()) if False else '\n'.join(e.text or '' for e in ET.fromstring(z.read(p)).iter() if e.tag.endswith(('}t','}delText'))) for p in parts)
   return [(None,'DOCX 段落分块（非可靠页码）',text[i:i+2400]) for i in range(0,len(text),2400)]
  rels={e.get('Id'):e.get('Target') for e in ET.fromstring(z.read('ppt/_rels/presentation.xml.rels'))}
  pr=ET.fromstring(z.read('ppt/presentation.xml'));ids=[e.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id') for e in pr.iter() if e.tag.endswith('}sldId')]
  for i,rid in enumerate(ids,1):
   p=posixpath.normpath(posixpath.join('ppt',rels[rid])).lstrip('/')
   text='\n'.join(e.text or '' for e in ET.fromstring(z.read(p)).iter() if e.tag.endswith('}t'))
   rp=posixpath.join(posixpath.dirname(p),'_rels',posixpath.basename(p)+'.rels')
   if rp in z.namelist():
    for e in ET.fromstring(z.read(rp)):
     if e.get('Type','').endswith('/notesSlide'):
      notes=posixpath.normpath(posixpath.join(posixpath.dirname(p),e.get('Target'))).lstrip('/')
      text+='\n'+'\n'.join(e.text or '' for e in ET.fromstring(z.read(notes)).iter() if e.tag.endswith('}t'))
   units.append((i,'PPTX 幻灯片（已核对 presentation.xml 页序）',text))
  return units
 return [(None,'文本段落',contents(r))]
def source_type(r):
 name=r['source'].lower()
 if 'instructions for take-home exam' in name:return '考试要求'
 if re.search(r'转写|录音|同传',name):return '课堂录音'
 if re.search(r'notes|笔记|翻译|中英|translation',name):return '复习笔记'
 if any(s in name for s in ['dr. neoh','reyes','maritime arbitration in china']):return '嘉宾观点'
 if r['type']=='PPTX' or re.search(r'group\s*\d|presentations|team_sian|/作业/',name):return '学生展示'
 if 'court of appeal case' in name:return '案例判决'
 if r['category']=='Slides' or ('幻灯片合集' in name and r['type']=='PDF'):return '老师课件'
 if 'arias arbitration rules' in name:return '法律原文'
 return '指定阅读'
def assign(r,text):
 name=r['source'].lower();topics=set();lecture=r.get('group','')
 bylecture={'LEC01':['01'],'LEC02':['02'],'LEC03':['03'],'LEC04':['04'],'LEC05':['04','05'],'LEC06':['06'],'LEC07':['07'],'LEC08':['08'],'LEC09':['09'],'LEC10':['10'],'LEC11':['11','12']}
 topics.update(bylecture.get(lecture,[]))
 for num,cn,en,q,keywords in TOPICS[1:12]:
  if any(len(k)>2 and k.casefold() in text.casefold() for k in keywords.split()):topics.add(num)
 if '幻灯片合集' in name:
  m=re.search(r'class\s*(\d+)',name)
  if m:topics.update(bylecture.get(f'LEC{int(m[1]):02}',[]))
 if 'tribunal and court support' in name:topics.discard('07');topics.add('08')
 if 'instructions for take-home exam' in name:topics={'00','14'}
 if any(x in name for x in ('case study','court of appeal case','team_sian')):topics.add('12')
 if re.search(r'\[20\d{2}\]\s+(?:UKSC|EWHC|EWCA|HKCFI|HKCA|HKCFA)|\b(?:Article|section|Rule)\s+\d+',text,re.I):topics.add('13')
 if not topics:topics.add('12')
 return sorted(topics)

def make_data():
 inv=json.loads((ROOT/'AI_READABLE/INVENTORY.json').read_text(encoding='utf-8'))
 sources=[];units=[];cases=[];laws=[];seen=set()
 for r in inv:
  if not r['output'] or r['status'] in ('跳过','容器已核验') or r['type'] not in ('PDF','DOCX','PPTX','MD','TXT'):continue
  if any(t in r['source'] for t in ('/_build/','/_template_preview/','Cover page','student_group_allocation')) or r['source']=='README.md':continue
  if r['sha256'] in seen:continue
  seen.add(r['sha256']);uu=native_units(r);text='\n'.join(x[2] for x in uu);tags=[]
  name=r['source'].rsplit('/',1)[-1];kind=source_type(r)
  if 'Tribunal and Court Support' in name:tags.append('2025 历史版本；归入临时措施')
  if 'Class 8_Slides added' in name:tags.append('优先：67 页更新版本')
  if 'Class 8_Slides as' in name:tags.append('保留：64 页版本')
  if 'Team_Sian' in name:tags.append('OCR 质量较差；必须查看原始 PDF')
  if 'ARIAS' in name.upper() and ('Draft' in name or 'draft' in text[:5000].lower()):tags.append('草案 Draft；不得当作已生效规则')
  if 'consultation' in text.lower() and '2026' in text and ('ordinance' in text.lower() or '香港' in text):tags.append('含 2026 年香港仲裁条例改革建议/咨询；非生效法律')
  sid=f'S{len(sources)+1:03}'
  record={'id':sid,'name':name,'original_path':r['source'],'md_path':r['output'],'md_parts':r.get('parts',[]),'format':r['type'],'sha256':r['sha256'],'conversion_status':r['status'],'content_verification':WARN,'source_type':kind,'lectures':r.get('lessons') or ([r['group']] if r['group'].startswith('LEC') else []),'pages':r['pages'] if r['type']=='PDF' else None,'topics':assign(r,text),'tags':tags,'copy_path':None,'reliability_issues':r.get('issues',[])}
  sources.append(record)
  for p,pk,t in uu:
   if not t.strip():continue
   title=next((line.strip() for line in t.splitlines() if len(line.strip())>4),name)[:130]
   unit={'id':f'R{len(units)+1:05}','source_id':sid,'title':title,'text':t,'page':p,'page_kind':pk,'topics':record['topics'],'lectures':record['lectures'],'kind':kind}
   units.append(unit)
   flat=' '.join(t.split())
   for key,caption in [('Septo','Septo Trading v Tintrade [2021] EWCA Civ 718'),('Shagang','Shagang v Daewoo')]:
    if key.casefold() in flat.casefold():
     pos=flat.casefold().find(key.casefold());cases.append({'name':caption,'citation':'[2021] EWCA Civ 718' if key=='Septo' else '见原文，未补写引注','source_id':sid,'page':p,'excerpt':flat[max(0,pos-100):pos+450],'topics':record['topics'],'verified':WARN})
   for m in re.finditer(r'\[20\d{2}\]\s+(?:UKSC|UKHL|EWCA\s+Civ|EWHC|HKCFA|HKCA|HKCFI)\s+\d+',flat):
    cases.append({'name':'原文引注候选：'+m[0],'citation':m[0],'source_id':sid,'page':p,'excerpt':flat[max(0,m.start()-150):m.end()+230],'topics':record['topics'],'verified':WARN})
   for m in re.finditer(r'\b(?:sections?|ss?\.|Articles?|Arts?\.|Rules?|Schedules?)\s*\d+[A-Za-z]?(?:\([\w]+\))*',flat,re.I):
    laws.append({'name':'条文归属待核对（见原文）','reference':m[0],'source_id':sid,'page':p,'excerpt':flat[max(0,m.start()-150):m.end()+230],'topics':record['topics'],'verified':WARN})
 # Keep distinct occurrences; identical native excerpts within a unit are collapsed mechanically.
 def unique(rows,fields):
  out=[];ss=set()
  for x in rows:
   k=tuple(x.get(f) for f in fields)
   if k not in ss:ss.add(k);out.append(x)
  return out
 cases=unique(cases,['name','source_id','page','excerpt']);laws=unique(laws,['reference','source_id','page','excerpt'])
 for i,x in enumerate(cases,1):x['id']=f'C{i:04}'
 for i,x in enumerate(laws,1):x['id']=f'L{i:04}'
 nodes=[]
 for num,cn,en,q,keywords in TOPICS:
  nodes.append({'id':f'T{num}.00','name_zh':cn,'name_en':en,'legal_question':q,'keywords_zh':[k for k in keywords.split() if re.search('[\u4e00-\u9fff]',k)],'keywords_en':[k for k in keywords.split() if not re.search('[\u4e00-\u9fff]',k)],'level':1,'related_topics':[num],'lectures':sorted({l for s in sources if num in s['topics'] for l in s['lectures']}),'sources':[s['id'] for s in sources if num in s['topics']],'case_ids':[x['id'] for x in cases if num in x['topics']],'law_ids':[x['id'] for x in laws if num in x['topics']],'content_verification':'用户提供主题目录；二三级规格缺失时不声称为 ChatGPT 核验知识点'})
  for j,kind in enumerate(TYPES,1):
   matches=[s for s in sources if num in s['topics'] and s['source_type']==kind]
   if matches:nodes.append({'id':f'T{num}.{j:02}','name_zh':kind+'：'+cn,'name_en':en+' / '+kind,'legal_question':f'{kind}如何讨论“{cn}”？','keywords_zh':[cn,kind],'keywords_en':en.split(),'level':2,'related_topics':sorted({t for s in matches for t in s['topics']}),'lectures':sorted({l for s in matches for l in s['lectures']}),'sources':[s['id'] for s in matches],'case_ids':[],'law_ids':[],'content_verification':WARN})
 specpath=OUT/'既有内容规格_Content Specification.json'
 if not specpath.exists():dump(specpath,{'status':'missing','note':'未在仓库或可连接文档找到此前 ChatGPT 内容规格；等待用户提供，不自行重建六大模块及法律命题。','modules':[{'id':f'M{i:02}','name_zh':None,'name_en':None,'topic_ids':[]} for i in range(1,7)],'knowledge_nodes':[],'case_table':[],'legislation_table':[],'source_mapping':[]})
 spec=json.loads(specpath.read_text(encoding='utf-8'))
 byid={s['id']:s for s in sources}
 for parent in list(nodes):
  if parent['level']!=2:continue
  for j,sid in enumerate(parent['sources'],1):
   source=byid[sid]
   nodes.append({'id':parent['id']+f'.{j:03}','name_zh':'资料标题：'+source['name'],'name_en':source['name'],'legal_question':parent['legal_question']+'（本节点仅定位该资料原文）','keywords_zh':parent['keywords_zh'],'keywords_en':parent['keywords_en'],'level':3,'related_topics':source['topics'],'lectures':source['lectures'],'sources':[sid],'case_ids':[x['id'] for x in cases if x['source_id']==sid],'law_ids':[x['id'] for x in laws if x['source_id']==sid],'content_verification':WARN})
 for n in nodes:
  ss=[byid[s] for s in n['sources']]
  n['original_paths']=[s['original_path'] for s in ss];n['markdown_paths']=[s['md_path'] for s in ss]
  n['conversion_status']={s['id']:s['conversion_status'] for s in ss}
  n['teacher_slide_pages']=[{'source_id':s['id'],'page_range':[1,s['pages']],'reliability':'PDF 全文件物理页范围；知识点页码属于候选匹配'} for s in ss if s['source_type']=='老师课件' and s['pages']]
 data={'schema_version':1,'date':'2026-11-29','specification_status':spec['status'],'modules':spec['modules'],'topics':[{'id':n,'name_zh':cn,'name_en':en,'question':q,'directory':DIRS[n]} for n,cn,en,q,k in TOPICS],'knowledge_nodes':spec.get('knowledge_nodes') or nodes,'sources':sources,'search_units':units,'cases':spec.get('case_table') or cases,'legislation':spec.get('legislation_table') or laws,'verification_note':WARN}
 return data

def copies_and_indexes(data):
 inv=json.loads((ROOT/'AI_READABLE/INVENTORY.json').read_text(encoding='utf-8'));bysha={r['sha256']:r for r in inv if r['output'] and not r['duplicate_of']}
 pool='资料副本_Source Copies'
 for s in data['sources']:
  basename=s['name'];safe=basename[:110] if len(basename)>110 else basename
  suffix=Path(basename).suffix
  if not safe.endswith(suffix):safe+=suffix
  rel=f'{pool}/原件_Source {s["id"]}_{safe}';p=OUT/rel;p.parent.mkdir(exist_ok=True)
  if not p.exists():p.write_bytes(raw(bysha[s['sha256']]))
  assert hashlib.sha256(p.read_bytes()).hexdigest()==s['sha256'];s['copy_path']=OUT.name+'/'+rel
 for topic in data['topics']:
  folder=topic['directory'];num=topic['id'];rows=[['来源','类型','版本/限制','原件副本','原始路径','AI_READABLE 正文','课次/页数','内容核验']]
  src=sorted([s for s in data['sources'] if num in s['topics']],key=lambda s:('优先' not in ' '.join(s['tags']),s['name']))
  for s in src:
   rows.append([s['name'],s['source_type'],'；'.join(s['tags']),f'[打开]({link(s["copy_path"],folder)})',f'[原始文件]({link(s["original_path"].split("!/")[0],folder)})',f'[全文]({link(s["md_path"],folder)})',','.join(s['lectures'])+(' / '+str(s['pages'])+' 页' if s['pages'] else ''),s['content_verification']])
  text=f'# {topic["name_zh"]}_{topic["name_en"]}\n\n{topic["question"]}\n\n[返回考试首页](../考试首页_Exam Home.md) · [独立子脑图](子脑图_Topic Map.html)\n\n{WARN}\n\n'+mdtable(rows)+'\n'
  if num=='00':text+='\n## 考试控制台\n\n[打开离线控制台](考试控制台_Exam%20Dashboard.html)\n'
  if num=='13':text+='\n## 可筛选速查表\n\n[重点案例速查](重点案例速查_Case%20Index.xlsx) · [法律条文速查](法律条文速查_Legislation%20Index.xlsx)\n'
  if num=='14':
   text+='\n## 答题辅助工具\n\n'
   for filename in ['考试题目识别表_Issue Spotting.xlsx','仲裁机构费用计算器_Arbitration Cost Calculator.xlsx','易混法律概念对照_Key Distinctions.pdf','考试时间规划_Exam Schedule.md','AI使用记录_AI Usage Log.xlsx','考试答题框架_IRAC Framework.docx']:text+=f'- [{filename}]({quote(filename)})\n'
  save(folder+'/INDEX.md',text)
  for sub in dict.fromkeys(TYPES.values()):
   ss=[s for s in src if TYPES.get(s['source_type'])==sub]
   if not ss:continue
   subrows=[['资料','来源类型','副本','AI_READABLE','说明']]+[[s['name'],s['source_type'],f'[打开原件]({link(s["copy_path"],folder+"/"+sub)})',f'[全文]({link(s["md_path"],folder+"/"+sub)})','；'.join(s['tags']) or WARN] for s in ss]
   save(folder+'/'+sub+'/索引_Index.md',f'# {sub}\n\n[主题索引](../INDEX.md)\n\n'+mdtable(subrows)+'\n')
 data['knowledge_node_files']={}
 for topic in data['topics']:
  path=topic['directory']+'/知识节点_Knowledge Nodes.json'
  dump(path,[n for n in data['knowledge_nodes'] if n['id'].startswith('T'+topic['id']+'.')]);data['knowledge_node_files'][topic['id']]=path
 dump('KNOWLEDGE_MAP.json',data)
 columns=['source_id','topic_id','source_type','original_path','copy_path','markdown_path','pages','lecture','conversion_status','content_verification','sha256','version_notes','classification_status','content_status','topic_focus_pages','official_original_verified']
 with (OUT/'SOURCE_MAPPING.csv').open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.writer(f);writer.writerow(columns)
  for s in data['sources']:
   for t in s['topics']:writer.writerow([s['id'],t,s['source_type'],s['original_path'],s['copy_path'],s['md_path'],s['pages'],','.join(s['lectures']),s['conversion_status'],s['content_verification'],s['sha256'],'；'.join(s['tags']),s.get('classification_status','候选分类'),';'.join(s.get('content_status',[])),s.get('topic_pages',{}).get(t,[]),s.get('official_original_verified',False)])

def entry_markdown(data):
 topicrows=[['知识点','法律问题','主题入口']]+[[t['id']+' '+t['name_zh'],t['question'],f'[打开]({quote(t["directory"],safe="/")}/INDEX.md)'] for t in data['topics']]
 dashboard=DIRS['00']+'/考试控制台_Exam Dashboard.html'
 text='# 考试首页_Exam Home\n\n[离线考试控制台]('+quote(dashboard,safe='/')+') · [总知识脑图](全课程知识脑图_Knowledge%20Map.html) · [AI 检索入口](AI_EXAM_INDEX.md)\n\n'
 text+='现有原文检索可立即使用。此前 ChatGPT 的六大模块和二三级知识点正文未取得：六大模块暂保留导入位，当前二级节点及跨主题匹配均为候选索引，不冒充已核验法律体系。\n\n'
 text+='考试原始说明：2026-11-29 香港时间 10:00 发布、18:00 截止，8 小时，最高 4,400 字；请以原始考试说明为准。\n\n'+mdtable(topicrows)+'\n\n## 快速入口\n\n'
 for label,selector in [('老师课件',lambda s:s['source_type']=='老师课件'),('课堂录音',lambda s:s['source_type']=='课堂录音'),('考试要求',lambda s:s['source_type']=='考试要求'),('综合复习笔记',lambda s:'Class1-9' in s['name'])]:
  text+='### '+label+'\n\n'
  text+='\n'.join(f'- [{s["name"]}]({link(s["md_path"],"")})'+(' — '+'；'.join(s['tags']) if s['tags'] else '') for s in data['sources'] if selector(s))+'\n\n'
 text+='[交付与未完成事项](制作报告_Build Report.md) · [完整性核验](完整性验证_Integrity Verification.json)\n'
 save('考试首页_Exam Home.md',text)
 ai='# AI_EXAM_INDEX\n\n机器主索引：[KNOWLEDGE_MAP.json](KNOWLEDGE_MAP.json)；多对多路径：[SOURCE_MAPPING.csv](SOURCE_MAPPING.csv)。\n\n首先检查 specification_status 和 content_verification。source_id 关联 search_units、案例和条文候选；知识节点关联多份 source，source 可属于多个主题。PDF page 是可靠物理页；DOCX 和 PPTX 内部部件不得冒充已核实页序。不要把索引匹配当作法律内容核验。\n\n'
 ai+='## 按主题读取机器索引\n\n主 JSON 较大，可优先读取以下分主题节点文件，再按 source_id 查询 SOURCE_MAPPING.csv，避免一次加载全部检索语料。\n\n'
 for topic,path in data.get('knowledge_node_files',{}).items():ai+=f'- [{topic} 知识节点 JSON]({quote(path,safe="/")})\n'
 ai+='\n'
 ai+=mdtable([['唯一编号','中文/英文名称','核心法律问题','层级','关联主题','课次','来源 ID','核验状态']]+[[n['id'],n['name_zh']+' / '+n['name_en'],n['legal_question'],n['level'],','.join(n['related_topics']),','.join(n['lectures']),','.join(n['sources']),n['content_verification']] for n in data['knowledge_nodes']])
 ai+='\n\n各 source 记录完整 original_path、copy_path、md_path、md_parts、转换状态、版本及 OCR 限制。案例及条文只保留机械提取原文和出处，不自动补写裁判要旨或推断条文归属。\n'
 save('AI_EXAM_INDEX.md',ai)

def workbook(path,headers,rows):
 w=openpyxl.Workbook();s=w.active;s.title='检索_Index';s.append(headers)
 for row in rows:s.append([str(x)[:32000] if isinstance(x,(dict,list)) else x for x in row])
 s.freeze_panes='A2';s.auto_filter.ref=s.dimensions
 if s.max_row>1:
  t=Table(displayName='IndexTable',ref=s.dimensions);t.tableStyleInfo=TableStyleInfo(name='TableStyleMedium2',showRowStripes=True);s.add_table(t)
 for c in s[1]:c.font=Font(name='Microsoft YaHei',bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='123B4A')
 for col in s.columns:
  letter=col[0].column_letter;s.column_dimensions[letter].width=min(80,max(17,max(len(str(c.value or '')) for c in col[:40])+2))
 for row in s.iter_rows(min_row=2):
  for c in row:c.font=Font(name='Microsoft YaHei',size=10);c.alignment=Alignment(wrap_text=True,vertical='top')
 s.sheet_view.showGridLines=False
 w.save(OUT/path);return w

def office_tools(data):
 byid={s['id']:s for s in data['sources']};auth=DIRS['13'];tools=DIRS['14']
 headers=['编号 ID','名称 Name','引注 Citation','原文片段 Verbatim','来源 Source','页码/幻灯片 Page/Slide','AI_READABLE','主题 Topics','核验状态 Verification']
 workbook(auth+'/重点案例速查_Case Index.xlsx',headers,[[x['id'],x['name'],x['citation'],x['excerpt'],byid[x['source_id']]['original_path'],x['page'],byid[x['source_id']]['md_path'],','.join(x['topics']),x['verified']] for x in data['cases']])
 workbook(auth+'/法律条文速查_Legislation Index.xlsx',headers,[[x['id'],x['name'],x['reference'],x['excerpt'],byid[x['source_id']]['original_path'],x['page'],byid[x['source_id']]['md_path'],','.join(x['topics']),x['verified']] for x in data['legislation']])
 workbook(tools+'/考试题目识别表_Issue Spotting.xlsx',['知识点 ID','主题 Topic','题目触发词 Keywords','需要识别的问题 Issue','原文入口','核验状态'],[[n['id'],n['name_zh'],','.join(n['keywords_zh']+n['keywords_en']),n['legal_question'],','.join(n['sources']),n['content_verification']] for n in data['knowledge_nodes']])
 workbook(tools+'/AI使用记录_AI Usage Log.xlsx',['工具 Tool','日期 Date','用途 Purpose','对应问题 Question','输入/输出摘要 Log','贡献程度 Contribution','人工核对 Verification','最终采用部分 Adopted'],[['ChatGPT / Codex','2026-11-29','制作检索与导航工具；不预写考试答案','','','','','']]+[['']*8 for _ in range(30)])
 w=openpyxl.Workbook();s=w.active;s.title='课堂示例_Classroom';s.append(['项目 Item','数值 Value','单位/假设 Assumption','来源及版本 Source'])
 rows=[['收费版本','2025 SIAC 课堂材料','未核验为最新官方收费','SIAC-Arbitration-Costs-2025.pdf pp 1–2'],['币种 Currency','SGD','不得与 USD 直接相加','课堂材料 p1'],['争议金额 Amount in dispute',0,'输入；本工具没有完整阶梯费率表','课堂材料 p1'],['新加坡当事人 Singapore party',0,'1=新加坡；0=海外','课堂材料 p1'],['仲裁员人数 Arbitrators',1,'输入人数','课堂材料 p1'],['紧急仲裁 Emergency',0,'1=申请；0=不申请','课堂材料 p1'],['立案费 Filing fee','=IF(B5=1,3270,3000)','课堂示例金额；非最新官方核验','课堂材料 p1'],['紧急申请费 EA application','=IF(B7=1,IF(B5=1,5350,5000),0)','新加坡 5350 / 海外 5000','课堂材料 p1'],['紧急程序押金 EA deposit','=IF(B7=1,30000,0)','押金不是最终费用；不计入费用合计','课堂材料 p1–2'],['管理费 Admin fee',None,'用户据适用版本另行输入；留空时不计算完整合计','完整收费表未提供'],['每位仲裁员费用 Arbitrator fee',None,'用户据适用版本另行输入','完整收费表未提供'],['律师费 Legal fees',None,'输入同币种预算','课堂材料 p2'],['专家费 Expert fees',None,'输入同币种预算','课堂材料 p2'],['听证费 Hearing costs',None,'需换算至 SGD；原文示例 USD 1500–15000 不自动换算','课堂材料 p2'],['其他费用 Other costs',None,'输入同币种预算','课堂材料 p2'],['已知费用小计 Known subtotal','=SUM(B8:B9)','仅立案和紧急申请费；不包含押金','本工具算术公式'],['预算总额 Budget total','=IF(COUNT(B11:B16)<6,"待补齐预算输入",SUM(B8:B9)+B11+B6*B12+SUM(B13:B16))','所有输入齐备才合计；仲裁员费用乘人数','本工具算术公式'],['资金需求 Cash requirement','=IF(ISNUMBER(B18),B18+B10,"待补齐预算输入")','预算费用加押金；非最终账单','本工具算术公式']]
 for row in rows:s.append(row)
 s.freeze_panes='A2';s.column_dimensions['A'].width=38;s.column_dimensions['B'].width=42;s.column_dimensions['C'].width=76;s.column_dimensions['D'].width=54
 for row in s:
  for c in row:c.alignment=Alignment(wrap_text=True,vertical='top')
 s.row_dimensions[1].height=25;w.calculation=openpyxl.workbook.properties.CalcProperties(fullCalcOnLoad=True)
 w.save(OUT/(tools+'/仲裁机构费用计算器_Arbitration Cost Calculator.xlsx'))
 exam=[s for s in data['sources'] if s['source_type']=='考试要求']
 src=exam[0] if exam else None
 schedule='# 考试时间规划_Exam Schedule\n\n原始考试说明：2026-11-29 10:00–18:00（香港/上海时间，UTC+8）；8 小时、开卷、总字数上限 4,400。以下按原文建议时长顺排，具体作答顺序自行调整。\n\n'+mdtable([['阶段','原文建议时长','示例时间（顺排）'],['Q1','45 分钟','10:00–10:45'],['Q2','60 分钟','10:45–11:45'],['Q3','135 分钟','11:45–14:00'],['Part B / Q4','30 分钟','14:00–14:30'],['Part C / 三选一','90 分钟','14:30–16:00'],['核对、润色、休息及技术缓冲','120 分钟','16:00–18:00']])+'\n\n各题限字以试题为准；标题、脚注、参考文献、重拟条款及 AI 声明不计入字数（考试说明 p1）。每题末标注字数，封面标注总字数。单份 Word、标准封面、页眉学号及页码、Moodle 提交要求见原始说明 p2。AI 使用记录包括翻译、语法与润色工具。\n'
 if src:schedule+='\n[考试说明原文]('+link(src['md_path'],tools)+')\n'
 save(tools+'/考试时间规划_Exam Schedule.md',schedule)
 make_docx(OUT/(tools+'/考试答题框架_IRAC Framework.docx'))
 # Keep provenance links and the classroom arithmetic discrepancy reproducible.
 for filename in ['重点案例速查_Case Index.xlsx','法律条文速查_Legislation Index.xlsx']:
  p=OUT/auth/filename;wb=openpyxl.load_workbook(p)
  for row in wb.active.iter_rows(min_row=2):
   for i in (4,6):
    if row[i].value:row[i].hyperlink=os.path.relpath(ROOT/row[i].value.split('!/')[0],p.parent).replace('\\','/');row[i].style='Hyperlink'
  wb.save(p)
 p=OUT/tools/'仲裁机构费用计算器_Arbitration Cost Calculator.xlsx';wb=openpyxl.load_workbook(p)
 wb.active['C9']='原文 5350 且称含9% GST，与5000×1.09=5450不一致；保留课堂原文数值，不视为最新官方收费';wb.active.row_dimensions[9].height=50
 ws=wb.create_sheet('来源_Source');ws.append(['字段 Field','来源 Path'])
 source=next(s for s in data['sources'] if s['name']=='SIAC-Arbitration-Costs-2025.pdf')
 for key in ('original_path','copy_path','md_path'):
  ws.append([key,source[key]])
  if source[key]:ws.cell(ws.max_row,2).hyperlink=os.path.relpath(ROOT/source[key],p.parent).replace('\\','/')
 ws.append(['核验状态 Verification','仅课堂材料，未核验最新官方阶梯收费；其他机构费率未取得'])
 ws.column_dimensions['A'].width=25;ws.column_dimensions['B'].width=110;wb.save(p)

def make_docx(path):
 W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
 def p(text,bold=False):return '<w:p><w:r>'+('<w:rPr><w:b/></w:rPr>' if bold else '')+'<w:t xml:space="preserve">'+html.escape(text)+'</w:t></w:r></w:p>'
 paragraphs=[('考试答题框架_IRAC Framework',True),('仅为作答结构；没有预设考试问题、事实或答案。',False),('题号 Question [ ]　字数 Word count [ ]',True),('I｜争点 Issue',True),('本题明确给定的事实：[ ]；需要回答的法律问题：[ ]；相关当事人与阶段：[ ]。',False),('R｜规则 Rule',True),('法律文件/规则及适用版本：[ ]；条文：[ ]；案例名称与准确引注：[ ]；来源页码：[ ]；适用条件与例外：[ ]。',False),('A｜适用 Application',True),('把每一规则条件与题目事实逐项对应：[ ]；双方论点：[ ]；证据或事实缺口：[ ]；区分不利案例：[ ]。',False),('C｜结论 Conclusion',True),('对本题问题作有限、清晰结论：[ ]；若取决于未给事实，列明条件：[ ]。',False),('引用与提交核对 Citation / Submission',True),('核验每一案例、条文、引语和金额；注明适用法律层次和版本；标注每题及总字数；完成标准封面 AI 声明。',False)]
 doc='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="'+W+'"><w:body>'+''.join(p(t,b) for t,b in paragraphs)+'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/></w:sectPr></w:body></w:document>'
 ct='<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'
 rel='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:z.writestr('[Content_Types].xml',ct);z.writestr('_rels/.rels',rel);z.writestr('word/document.xml',doc)

def main():
 spec=OUT/'既有内容规格_Content Specification.json'
 if spec.exists() and json.loads(spec.read_text(encoding='utf-8')).get('status')=='provided_applied':
  import importlib.util
  p=importlib.util.spec_from_file_location('apply_specification',OUT/'落实规格_Apply Specification.py');m=importlib.util.module_from_spec(p);p.loader.exec_module(m);m.main();return
 for folder in DIRS.values():(OUT/folder).mkdir(exist_ok=True)
 data=make_data();dump('KNOWLEDGE_MAP.json',data);entry_markdown(data)
 from 导航界面_Offline_UI import render_all
 render_all(data,OUT,DIRS)
 office_tools(data)
 copies_and_indexes(data);entry_markdown(data);render_all(data,OUT,DIRS)
 print(json.dumps({'sources':len(data['sources']),'search_units':len(data['search_units']),'nodes':len(data['knowledge_nodes']),'case_occurrences':len(data['cases']),'legislation_occurrences':len(data['legislation']),'specification_status':data['specification_status']},ensure_ascii=True))
if __name__=='__main__':main()
