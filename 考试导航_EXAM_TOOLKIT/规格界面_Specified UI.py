"""Render the supplied six-module hierarchy and canonical exam tools."""
import csv,hashlib,html,importlib.util,json,math,os,re,shutil,sys,zipfile
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET
sp=importlib.util.spec_from_file_location('course_spec',Path(__file__).resolve().parent/'内容规格_Course Specification.py');cs=importlib.util.module_from_spec(sp);sp.loader.exec_module(cs)
lines,ISSUES,DISTINCTIONS=cs.lines,cs.ISSUES,cs.DISTINCTIONS
from 导航界面_Offline_UI import frame,CSS,MAP_JS,wrap,dashboard
import openpyxl
import pymupdf as fitz

def deliver(d,b):
 out=b.OUT;dirs=b.DIRS;byid={s['id']:s for s in d['sources']};nodes=d['knowledge_nodes'];lookup={n['id']:n for n in nodes}
 def rel(path,folder=''):return quote(os.path.relpath(b.ROOT/path,out/folder).replace('\\','/'),safe='/')
 def save(p,s):b.save(p,s)
 def npath(n):return dirs[n['id'][1:3]]+'/01_知识脑图_Knowledge Map/主题脑图_Topic Map.html#'+n['id']
 for n in nodes:n['knowledge_path']=npath(n);n['sources'].sort(key=lambda sid:byid[sid]['source_type']!='老师课件')
 # Canonical tables contain exactly the supplied cases, legislation and issue triggers.
 auth=dirs['13'];tools=dirs['14'];cv='课程摘要来自用户提供规格；官方原文未独立核验'
 headers=['编号 ID','案例名称 Case','引证 Citation','事实触发词 Triggers','核心法律命题 Course rule','知识编号 Topics','课程来源 Course','可靠页码 Page/Slide','原始文件 Original','转换正文 Markdown','核验状态 Verification']
 b.workbook(auth+'/案例速查_Case Index.xlsx',headers,[[x['id'],x['name'],x['citation'],x['trigger_words'],x['core_rule'],','.join('T'+t for t in x['topics']),x['course'],x['page'],byid[x['source_id']]['original_path'],byid[x['source_id']]['md_path'],cv] for x in d['cases']])
 b.workbook(auth+'/法条速查_Legislation Index.xlsx',['编号 ID','法律名称 Law','条文 Provision','解决的问题 Issue','知识编号 Topics','课程原文入口','官方检索入口（未核验最新版本）','核验状态'],[[x['id'],x['name'],x['reference'],x['question'],','.join('T'+t for t in x['topics']),byid[x['source_id']]['md_path'],x['official_url'],x['verified']] for x in d['legislation']])
 b.workbook(tools+'/题目识别表_Issue Spotting.xlsx',['事实触发词 Triggers','应识别法律问题 Issue','知识编号 Knowledge IDs','内容来源'],[[x['trigger'],x['issue'],','.join(x['knowledge_ids']),'用户提供规格第七部分'] for x in d['issue_spotting']])
 b.workbook(tools+'/AI使用记录_AI Usage Log.xlsx',['使用日期 Date','AI工具 Tool','对应考试题号 Question','使用目的 Purpose','输入内容摘要 Input','AI贡献程度 Contribution','人工修改情况 Edits','已核验法律来源 Verified sources','待核验内容 Pending'],[['2026-11-29','ChatGPT / Codex','','制作课程检索与考试导航，不表示已用于具体考试答案','','','','','']]+[['']*9 for _ in range(30)])
 b.make_docx(out/tools/'答题模板_IRAC Framework.docx')
 p=out/tools/'答题模板_IRAC Framework.docx'
 with zipfile.ZipFile(p) as z:parts={n:z.read(n) for n in z.namelist()}
 extra=['法律咨询题 Legal advice：增加商业成本、执行可能性及客户利益分析。','比较题 Comparison：先确定统一比较维度，再比较各法域或规则。','起草题 Drafting：提供条款文字及选择理由。','本模板只提供结构，不预先虚构考试题目、事实或答案。']
 text=parts['word/document.xml'].decode();text=text.replace('<w:sectPr>',''.join('<w:p><w:r><w:t>'+html.escape(x)+'</w:t></w:r></w:p>' for x in extra)+'<w:sectPr>');parts['word/document.xml']=text.encode()
 with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
  for n,v in parts.items():z.writestr(n,v)
 cost_workbook(d,b)
 schedule='# 考试时间规划_Exam Schedule\n\n香港时间（UTC+8）：2026-11-29 10:00 发布、18:00 截止；开卷 8 小时，总成绩 100 分、占课程 50%，最多 4,400 英文单词。Part A 三道必答、Part B 一道必答、Part C 三选一。\n\n'+b.mdtable([['时间 HKT','建议安排'],['10:00–10:20','阅读全部题目及选择 Part C'],['10:20–11:05','Q1'],['11:05–12:05','Q2'],['12:05–14:20','Q3'],['14:20–14:50','Q4'],['14:50–16:20','Part C'],['16:20–17:40','核验、补充、休息、字数检查'],['17:40–18:00','封面、AI声明及提交']])+'\n\n以上按用户规格第9.2节，属于可调整的建议安排，不是强制顺序。每题字数以试卷为准；每题末记录字数、封面记录总字数；标题、脚注、参考文献、重新起草条款及 AI 声明不计入。单一 Word，指定封面，每页右上角课程代码及学号、页脚页码。技术故障应在截止前联系 lawpaper@hku.hk。包括翻译、语法检查和润色在内的 AI 使用须披露；正式声明以学校指定表格为准。所有引用、数字、来源须人工核验。\n'
 for s in d['sources']:
  if s['source_type']=='考试要求':schedule+='\n[考试说明原文]('+rel(s['md_path'],tools)+')\n'
 save(tools+'/考试时间规划_Exam Schedule.md',schedule)
 # Full per-topic principles and framework, with shared source files linked once.
 for t in d['topics']:
  num=t['id'];folder=t['directory'];nn=[n for n in nodes if n['id'].startswith('T'+num)]
  principles=f'# {t["name_zh"]}：核心法律规则_Key Legal Principles\n\n内容按用户提供的 ChatGPT 课程规格制作；不等于所有官方法律原文均已独立核验。\n\n'
  for n in nn:
   if n['level']>2:continue
   principles+='## '+n['id']+' '+n['name_zh']+' / '+n['name_en']+'\n\n'+n['legal_question']+'\n\n'
   if n['level']==2:
    for child in (x for x in nn if x.get('parent_id')==n['id']):principles+='- **'+child['id']+'** '+child['core_rule_summary']+'\n'
   else:principles+=n['core_rule_summary']+'\n'
   principles+='\n相关案例：'+', '.join(n['case_ids'])+'；相关法条：'+', '.join(n['law_ids'])+'。\n\n'
   for ref in n['teacher_slide_pages']:principles+='- 老师课件：['+byid[ref['source_id']]['name']+']('+rel(byid[ref['source_id']]['md_path'],folder)+')；重点物理页 '+str(ref['page_ranges'])+'。\n'
   principles+='\n'
  if not nn:principles+='本目录为考试入口或工具区；具体法律知识树为 T01–T12。\n'
  save(folder+'/02_核心法律规则_Key Legal Principles.md',principles)
  fw=f'# {t["name_zh"]}：考试问题与答题框架_Exam Framework\n\n'+t['question']+'\n\n'
  for x in d['issue_spotting']:
   if any(i.startswith('T'+num) for i in x['knowledge_ids']):fw+='- '+x['trigger']+' → '+x['issue']+'（'+', '.join(x['knowledge_ids'])+'）。\n'
  fw+='\nIssue：识别具体争点；Rule：说明适用法律、规则和判例及条件；Application：代入题目事实，分析双方观点和例外；Conclusion：给出有条件结论和实际建议。法律咨询题增加商业成本和执行分析；比较题统一维度；起草题说明条款及选择理由。这里只提供框架，不编造考试题目和答案。\n'
  save(folder+'/10_考试题目与答题框架_Exam Framework.md',fw)
  p=out/folder/'INDEX.md';idx=p.read_text(encoding='utf-8').replace('(子脑图_Topic Map.html)','(01_知识脑图_Knowledge%20Map/主题脑图_Topic%20Map.html)')
  idx+='\n[核心法律规则](02_核心法律规则_Key%20Legal%20Principles.md) · [考试框架](10_考试题目与答题框架_Exam%20Framework.md)\n'
  save(folder+'/INDEX.md',idx);save(folder+'/00_主题索引_Topic Index.md',idx)
 save(auth+'/案例摘要_Case Summaries.md','# 重点案例摘要_Case Summaries\n\n'+b.mdtable([['ID','案例与引注','触发词','课程规则摘要','知识点','真实原文','核验状态']]+[[x['id'],x['name']+' '+x['citation'],x['trigger_words'],x['core_rule'],','.join('T'+v for v in x['topics']),'[原文]('+rel(byid[x['source_id']]['md_path'],auth)+')',cv] for x in d['cases']])+'\n')
 save(auth+'/法条摘要_Legislation Summaries.md','# 法条摘要_Legislation Summaries\n\n'+b.mdtable([['ID','法律','条文','问题','知识点','官方检索入口','核验状态']]+[[x['id'],x['name'],x['reference'],x['question'],','.join('T'+v for v in x['topics']),('[检索]('+x['official_url']+')') if x['official_url'] else '见用户规格；未补造入口',x['verified']] for x in d['legislation']])+'\n')
 save(auth+'/法律原文缺口_Legislation Gaps.md','# 法律原文核验缺口_Legislation Gaps\n\n课程法条映射已按用户完整规格的 '+str(len(d['legislation']))+' 条记录制作。官方入口均为用户提供的检索链接，不代表最新版本或每条全文已独立核验。原文待核验、草案、咨询、历史版本及 OCR 限制分别记录，未合并为“已核验”。\n\n[法条摘要](法条摘要_Legislation%20Summaries.md) · [法条速查](法条速查_Legislation%20Index.xlsx)\n')
 # Authoritative core-file names, with compatible older links pointing to identical content.
 for old,new in [(auth+'/重点案例速查_Case Index.xlsx',auth+'/案例速查_Case Index.xlsx'),(auth+'/法律条文速查_Legislation Index.xlsx',auth+'/法条速查_Legislation Index.xlsx'),(tools+'/考试题目识别表_Issue Spotting.xlsx',tools+'/题目识别表_Issue Spotting.xlsx'),(tools+'/仲裁机构费用计算器_Arbitration Cost Calculator.xlsx',tools+'/费用计算器_Arbitration Cost Calculator.xlsx'),(tools+'/考试答题框架_IRAC Framework.docx',tools+'/答题模板_IRAC Framework.docx')]:
  (out/old).write_bytes((out/new).read_bytes())
 # Readable homepage and machine entry preserve primary actual source paths per node.
 home='# LLAW6328 考试知识库_Exam Toolkit\n\n[离线考试控制台]('+quote(dirs['00']+'/考试控制台_Exam Dashboard.html',safe='/')+') · [全课程脑图]('+quote(dirs['00']+'/全课程知识脑图_Knowledge Map.html',safe='/')+') · [AI_EXAM_INDEX](AI_EXAM_INDEX.md)\n\n课程总逻辑：取得仲裁权 → 选择仲裁制度 → 有效启动程序 → 保护请求权及财产 → 取得并实现裁决 → 从商业角度优化争议解决方案。\n\n'
 for m in d['modules']:
  home+='## '+m['name_zh']+' / '+m['name_en']+'\n\n'+m['question']+'\n\n'
  for num in m['topic_ids']:home+='- [T'+num+' '+next(t['name_zh'] for t in d['topics'] if t['id']==num)+']('+quote(dirs[num]+'/00_主题索引_Topic Index.md',safe='/')+')\n'
 home+='\n## 快速资料入口\n\n'
 for label,test in [('老师课件',lambda s:s['source_type']=='老师课件'),('课堂录音',lambda s:s['source_type']=='课堂录音'),('考试要求',lambda s:s['source_type']=='考试要求'),('综合笔记',lambda s:'Class1-9' in s['name'])]:
  home+='### '+label+'\n\n'+'\n'.join('- ['+s['name']+']('+rel(s['md_path'])+')'+(' — '+'；'.join(s['tags']) if s['tags'] else '') for s in d['sources'] if test(s))+'\n\n'
 home+='## 工具与核验\n\n- [重点案例](13_案例与法条速查_Authorities/案例速查_Case%20Index.xlsx) · [法条](13_案例与法条速查_Authorities/法条速查_Legislation%20Index.xlsx)\n- [考试时间规划]('+quote(tools+'/考试时间规划_Exam Schedule.md',safe='/')+')\n- [制作报告](制作报告_Build%20Report.md) · [完整性验证](完整性验证_Integrity%20Verification.json)\n\n内容核验分层：正文已获取、课程针对性阅读、路径匹配、候选分类、官方原文待核验、OCR 不足、历史版本、草案/咨询；具体状态见各资料。考试 2026-11-29 香港时间 10:00–18:00，8小时、4,400英文单词，以原始试卷及说明为准。\n'
 home+='\n[AI_READABLE 总索引](../AI_READABLE/MASTER_INDEX.md) · [原转换清单](../AI_READABLE/INVENTORY.json)\n'
 inventory=json.loads((b.ROOT/'AI_READABLE/INVENTORY.json').read_text(encoding='utf-8'))
 cover=next((r for r in inventory if r['source'].endswith('Cover page.docx')),None)
 if cover:home+='\n[仓库原有封面（仅链接，不重复复制个人信息）]('+rel(cover['source'])+')；正式封面以学校指定版本为准。\n'
 save('README.md',home);save('考试首页_Exam Home.md',home)
 ai='# AI_EXAM_INDEX\n\n按用户完整知识规格制作。课程摘要与官方原文独立核验有区别。完整来源关系见 [SOURCE_MAPPING.csv](SOURCE_MAPPING.csv)，机器主图见 [KNOWLEDGE_MAP.json](KNOWLEDGE_MAP.json)。分主题 JSON 包含每个节点所有关联原始路径、正文路径、案例、法条、重点页码、转换限制及核验状态。\n\n'
 for t in d['topics']:
  if t['id'] in d['knowledge_node_files']:ai+='- [T'+t['id']+' 全字段节点 JSON]('+quote(d['knowledge_node_files'][t['id']],safe='/')+')\n'
 ai+='\n'+b.mdtable([['编号','中文名称','英文名称','法律问题','关键词','规则摘要','案例','法条','课程/可靠重点页码','原始路径','Markdown路径','关联知识点','来源类型','核验及转换限制']]+[[n['id'],n['name_zh'],n['name_en'],n['legal_question'],' / '.join(n['keywords_zh'][:2]+n['keywords_en'][:3]),n['core_rule_summary'],','.join(n['case_ids']),','.join(n['law_ids']),','.join(n['lectures'])+' / '+str(n['teacher_slide_pages']),byid[n['sources'][0]]['original_path'] if n['sources'] else '见主题索引',byid[n['sources'][0]]['md_path'] if n['sources'] else '见主题索引',','.join(n['related_nodes']),','.join(n['source_types']),n['content_verification']+'；转换限制按 source_id 查 source.reliability_issues'] for n in nodes])+'\n'
 save('AI_EXAM_INDEX.md',ai)
 render(d,b,print_maps=os.environ.get('EXAM_TOOLKIT_SKIP_PRINT')!='1')
 report(d,b)
 # Save detailed graph after all generated links and content statuses are established.
 b.dump('KNOWLEDGE_MAP.json',d)
 for t in d['topics']:b.dump(t['directory']+'/知识节点_Knowledge Nodes.json',[n for n in nodes if n['id'].startswith('T'+t['id'])])

def cost_workbook(d,b):
 p=b.OUT/b.DIRS['14']/'费用计算器_Arbitration Cost Calculator.xlsx';w=openpyxl.Workbook();s=w.active;s.title='费用模型_Cost Model'
 rows=[['输入/输出 Input/Output','数值 Value','假设、公式、版本或来源'],['请求金额 Claim',70000,'默认取课堂70,000美元示例；可改'],['反请求 Counterclaim',0,'输入'],['货币 Currency','USD','原币；不要混币种合计'],['每原币单位折美元 FX to USD',1,'用户输入汇率及日期；非实时汇率'],['仲裁员人数 Arbitrators',1,'输入'],['预估工时 Hours',20,'可编辑课堂假设'],['小时费率 Hourly rate',400,'可编辑课堂假设，非通用官方费率'],['程序 Procedure','待按适用规则核对','普通/小额/快速/简化/紧急；适用条件需核对'],['立案费 Filing',None,'待核验费率输入'],['管理费 Administration',None,'待核验完整收费原文'],['每位固定仲裁员费 Fixed per arbitrator',None,'如填入，优先于工时模型'],['其他费用 Other',None,'必须与原币一致'],['收费表版本 Version','','必须填写版本'],['费率来源 Source','','必须填写可靠来源'],['争议金额 Claim+counterclaim','=SUM(B2:B3)','请求与反请求之和'],['仲裁员费用 Tribunal','=IF(ISNUMBER(B12),B6*B12,IF(COUNT(B6:B8)=3,B6*B7*B8,"待补输入"))','固定金额优先，否则人数×工时×时薪'],['原币总额 Total','=IF(AND(COUNT(B10:B11,B13)=3,ISNUMBER(B17)),SUM(B10:B11,B13,B17),"待核验/补齐费率")','空白不是零费用'],['美元总额 USD','=IF(AND(ISNUMBER(B18),ISNUMBER(B5)),B18*B5,"待补汇率或费率")','原币总额×美元/原币汇率'],['适用程序条件 Conditions','','SCP、Expedited等不得仅凭金额强制适用，需查协议及规则'],['核验状态 Status','=IF(OR(B14="",B15=""),"待核验：缺版本或来源","按输入算术估算；不代表官方确认")','未取得收费原文时保留待核验']]
 for row in rows:s.append(row)
 s.freeze_panes='A2';s.column_dimensions['A'].width=45;s.column_dimensions['B'].width=44;s.column_dimensions['C'].width=100
 x=w.create_sheet('课堂70k_Classroom');x.append(['机构/版本','程序/人数','币种','课堂原文金额或范围','公式/假设','状态'])
 examples=[['SIAC 2025','普通/1','SGD',18000,'3000+5000+10000；USD70000≈SGD90324.50，1USD=1.29035SGD','课堂估算，非最新官方核验'],['SIAC 2025','普通/3','SGD',38000,'3000+5000+10000*3','课堂估算'],['SIAC 2025','简化/1','SGD',10500,'3000+5000*0.5+10000*0.5；Rule13、Schedule2条件待核对','课堂估算'],['ICC 2026','普通/1','USD','8821–17014','管理费5290.70；采用原文总额范围，不虚构阶梯公式','课堂材料自述官方表，本任务未独立核验'],['ICC 2026','普通/3','USD','15881–40462','课堂原文范围','课堂估算'],['ICC 2026','快速/1','USD','8115–14670','程序条件须核对','课堂估算'],['LCIA 2023','普通/1','GBP',12550,'1950+400*20+220*10+400*20*0.05；复现课堂金额，5%基数属算术假设待核对','非最新官方核验'],['LCIA 2023','普通/3','GBP',29350,'1950+400*20*3+220*10+400*20*3*0.05','课堂假设'],['SCMA 2022','普通/1','USD',8000,'400*20；无固定最终总额','课堂假设'],['SCMA 2022','普通/3','USD',24000,'400*20*3','课堂假设'],['SCMA 2022','快速/1','USD','10000（上限）','上限不是必然实际收费；Rule44条件待核对','课堂原文'],['LMAA','待选','待核验',None,'未取得可靠费率原文，保留空白','待核验']]
 for row in examples:x.append(row)
 for col in ['A','B','C','D','E','F']:x.column_dimensions[col].width=25 if col!='E' else 100
 src=next(s for s in d['sources'] if 'Task-' in s['name']);o=w.create_sheet('来源及原文_Source');o.append(['字段','内容'])
 for key in ('original_path','copy_path','md_path'):
  o.append([key,src[key]]);o.cell(o.max_row,2).hyperlink=os.path.relpath(b.ROOT/src[key],p.parent).replace('\\','/')
 o.append(['原文说明','课堂资料使用不同币种、年份、费率及工时；不能直接比较总额。原文自述“official”不等于本工具已独立核验。'])
 for u in d['search_units']:
  if u['source_id']==src['id']:o.append(['课堂原文',u['text']])
 o.column_dimensions['A'].width=25;o.column_dimensions['B'].width=110
 for ws in w:
  ws.auto_filter.ref=ws.dimensions
  for row in ws:
   for c in row:c.alignment=openpyxl.styles.Alignment(wrap_text=True,vertical='top')
 w.calculation=openpyxl.workbook.properties.CalcProperties(fullCalcOnLoad=True);w.save(p)

class Canvas:
 def __init__(self,width,height):
  self.width=width;self.height=height;self.doc=fitz.open();self.font=fitz.Font(fontfile='C:/Windows/Fonts/msyh.ttc');self.svg=[];self.checks=[];self.newpage()
 def newpage(self):
  self.page=self.doc.new_page(width=self.width,height=self.height);self.page.insert_font(fontname='CN',fontbuffer=self.font.buffer);self.svg.append([])
 def box(self,x,y,w,h,fill='#ffffff'):
  rgb=tuple(int(fill[i:i+2],16)/255 for i in (1,3,5));self.page.draw_rect(fitz.Rect(x,y,x+w,y+h),color=(.65,.75,.75),fill=rgb,width=.8);self.svg[-1].append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="#a6bfbf"/>')
 def text(self,x,y,value,size,width):
  ll=wrap(value,self.font,size,width)
  for i,line in enumerate(ll):
   yy=y+i*size*1.65;self.page.insert_text((x,yy),line,fontname='CN',fontsize=size,color=(.08,.22,.27));self.svg[-1].append(f'<text x="{x}" y="{yy}" font-family="Microsoft YaHei,SimSun,sans-serif" font-size="{size}" fill="#163b45">{html.escape(line)}</text>');self.checks.append({'x':x,'y':yy,'w':self.font.text_length(line,fontsize=size),'text':line})
  return len(ll)*size*1.65
 def line(self,pts):
  sh=self.page.new_shape()
  for a,z in zip(pts,pts[1:]):sh.draw_line(fitz.Point(*a),fitz.Point(*z))
  sh.finish(color=(.35,.57,.59),width=1.5,closePath=False);sh.commit();self.svg[-1].append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+'" fill="none" stroke="#599196" stroke-width="1.5"/>')
 def write(self,prefix):
  prefix=Path(prefix);prefix.parent.mkdir(parents=True,exist_ok=True)
  assert all(x['x']>=0 and x['x']+x['w']<self.width+.1 and 0<x['y']<self.height for x in self.checks)
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height*len(self.svg)}" viewBox="0 0 {self.width} {self.height*len(self.svg)}">'+''.join(f'<g transform="translate(0,{i*self.height})"><rect width="{self.width}" height="{self.height}" fill="#f8f7f2"/>'+''.join(parts)+'</g>' for i,parts in enumerate(self.svg))+'</svg>'
  prefix.with_suffix('.svg').write_text(svg,encoding='utf-8');self.doc.subset_fonts();self.doc.save(prefix.with_suffix('.pdf'),garbage=4,deflate=True)
  return {'file':prefix.name,'pages':len(self.svg),'text_lines':len(self.checks),'bounds_check':'pass'}

def map_markup(d,b,path,topic=None):
 lookup={n['id']:n for n in d['knowledge_nodes']};byid={s['id']:s for s in d['sources']}
 def show(n):
  href=quote(os.path.relpath(b.OUT/n['knowledge_path'].split('#')[0],path.parent).replace('\\','/'),safe='/')+'#'+n['id']
  text='<details class="topic knode" id="'+n['id']+'"'+(' open' if n['level']<3 else '')+'><summary>'+html.escape(n['id']+' '+n['name_zh']+' / '+n['name_en'])+'</summary><p>'+html.escape(n['legal_question'])+'</p>'
  text+='<p class="snippet">'+html.escape(n['core_rule_summary'])+'</p><div class="children">'
  for child in d['knowledge_nodes']:
   if child.get('parent_id')==n['id']:text+=show(child)
  text+='</div><p class="muted">'+html.escape(n['content_verification'])+'</p><p>'
  for sid in n['sources'][:2]:
   s=byid[sid];url=quote(os.path.relpath(b.ROOT/s['md_path'],path.parent).replace('\\','/'),safe='/');text+='<a href="'+url+'">'+html.escape(s['name'])+'</a> · '
  text+='<a href="'+href+'">知识点永久定位</a></p></details>';return text
 body='<div class="banner">内容依据用户提供的完整 ChatGPT 课程规格。课程摘要、针对性阅读、候选资料、官方原文待核验及 OCR 限制分别标识。</div><div class="toolbar"><button id="expand">全部展开</button><button id="collapse">全部折叠</button><button id="minus">− 缩小</button><button id="plus">＋ 放大</button><span id="zoomvalue">100%</span><input id="search" type="search" placeholder="知识编号 / 中文 / English" aria-label="搜索节点"></div><div class="tree" id="tree">'
 if topic:
  root=lookup.get('T'+topic['id']);target=quote(os.path.relpath(b.OUT/topic['directory']/'00_主题索引_Topic Index.md',path.parent).replace('\\','/'),safe='/');body+=show(root) if root else '<section class="topic"><p>'+topic['question']+'</p><a href="'+target+'">工具索引</a></section>'
 else:
  for m in d['modules']:
   body+='<section class="topic"><details open><summary>'+m['name_zh']+' / '+m['name_en']+'</summary><p>'+m['question']+'</p><div class="children">'+''.join(show(lookup['T'+t]) for t in m['topic_ids'])+'</div></details></section>'
 body+='</div>'
 script=MAP_JS+"\nif(location.hash){const el=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(el){for(let p=el;p;p=p.parentElement){if(p.tagName==='DETAILS')p.open=true}el.scrollIntoView()}}"
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(frame('全课程知识脑图_Knowledge Map' if not topic else topic['name_zh']+'_Knowledge Map',body,script),encoding='utf-8')

def render(d,b,print_maps=True):
 out=b.OUT;dirs=b.DIRS;dd=dict(d);dd['search_units']=list(d['search_units'])
 for n in d['knowledge_nodes']:
  dd['search_units'].append({'id':n['id'],'source_id':n['sources'][0],'title':n['id']+' '+n['name_zh']+' / '+n['name_en'],'text':n['core_rule_summary']+'\n'+n['legal_question'],'topics':n['related_topics'],'lectures':n['lectures'],'kind':'知识节点','page':None,'page_kind':'知识点 '+n['id'],'is_knowledge':True,'knowledge_path':n['knowledge_path'],'verified':n['content_verification']})
 dashboard(dd,out,dirs);p=out/dirs['00']/'考试控制台_Exam Dashboard.html';text=p.read_text(encoding='utf-8')
 text=text.replace('当前六大模块、二三级知识点及法律速查表的既有 ChatGPT 规格未取得。原文检索可以使用；候选匹配不代表法律命题已核验。','已落实六大模块及完整知识树；课程规则摘要取自用户提供规格。补充资料、官方原文和 OCR 核验状态分别标注。')
 text=text.replace('案例候选','重点案例（课程摘要）').replace('法条候选','法条（官方原文待核验）').replace('<option value="cases">','<option value="knowledge">知识点</option><option value="cases">')
 text=text.replace("title:x.name,text:x.excerpt","title:x.name+' '+x.citation,text:x.excerpt").replace("title:x.reference,text:x.excerpt","title:x.name+' '+x.reference,text:x.excerpt")
 text=text.replace("title:x.name+' '+x.reference,text:x.excerpt","title:x.name+' '+x.reference,text:x.excerpt+' '+(x.search_terms||'')")
 text=text.replace(':D.search_units;',":scope==='knowledge'?D.search_units.filter(x=>x.is_knowledge):D.search_units;")
 text=text.replace("const esc=s=>",r"const norm=s=>String(s).toLocaleLowerCase().replace(/\barticles?\b/g,'art').replace(/\bsections?\b/g,'s').replace(/\barts?\./g,'art').replace(/\bss?\./g,'s').replace(/[\s.\-]/g,''); const esc=s=>")
 text=text.replace("].join(' ').toLocaleLowerCase().includes(q)","].join(' ')&&norm([x.title,x.text,s.name,s.id,...s.tags,...x.topics.map(t=>topicNames[t].name_zh+' '+topicNames[t].name_en)].join(' ')).includes(norm(q))")
 replacement=r'''function filterRows(){const q=document.getElementById('q').value.trim(),topic=document.getElementById('topic').value,lesson=document.getElementById('lecture').value,kind=document.getElementById('kind').value,scope=document.getElementById('scope').value;
let rows=scope==='cases'?D.cases.map(x=>({...x,title:x.name+' '+x.citation,text:x.excerpt})):scope==='laws'?D.legislation.map(x=>({...x,title:x.name+' '+x.reference,text:x.excerpt+' '+(x.search_terms||'')})):scope==='knowledge'?D.search_units.filter(x=>x.is_knowledge):D.search_units;
return rows.filter(x=>{const s=byId[x.source_id];if(topic&&!x.topics.includes(topic))return false;if(lesson&&!s.lectures.includes(lesson))return false;if(kind&&s.source_type!==kind)return false;const hay=scope==='cases'||scope==='laws'?[x.title,x.text,x.trigger_words||''].join(' '):[x.title,x.text,s.name,s.id,...s.tags,...x.topics.map(t=>topicNames[t].name_zh+' '+topicNames[t].name_en)].join(' ');return !q||norm(hay).includes(norm(q))});}
'''
 start=text.index('function filterRows(){');end=text.index('function render(){',start);text=text[:start]+replacement+text[end:]
 text=text.replace('<h3>${esc(x.title)}</h3>',"<h3>${x.knowledge_path?'<a href=\"../'+url(x.knowledge_path.split('#')[0])+'#'+encodeURIComponent(x.id)+'\">'+esc(x.title)+'</a>':esc(x.title)}</h3>")
 # Include a full expandable knowledge hierarchy, independent from the source-only topic cards.
 panel='<details><summary>完整知识点目录：六模块 → T01–T12 → 二级与三级节点</summary>'
 for m in d['modules']:
  panel+='<details><summary>'+m['name_zh']+' / '+m['name_en']+'</summary><p>'+m['question']+'</p>'
  for num in m['topic_ids']:
   for n in [x for x in d['knowledge_nodes'] if x['id']=='T'+num or x.get('parent_id')=='T'+num]:
    path='../'+quote(n['knowledge_path'].split('#')[0],safe='/')+'#'+n['id'];panel+='<details><summary><a href="'+path+'">'+html.escape(n['id']+' '+n['name_zh'])+'</a></summary><p>'+html.escape(n['legal_question'])+'</p>'
    for child in (x for x in d['knowledge_nodes'] if x.get('parent_id')==n['id'] and x['level']==3):panel+='<p><a href="../'+quote(child['knowledge_path'].split('#')[0],safe='/')+'#'+child['id']+'">'+html.escape(child['id']+' '+child['name_zh'])+'</a></p>'
    panel+='</details>'
  panel+='</details>'
 panel+='</details>';text=text.replace('<h2 style="margin-top:28px">原文检索',panel+'<h2 style="margin-top:28px">原文检索')
 qa="""if(location.search.includes('qa=1')){const tests=[];function test(name,f){try{tests.push({name,pass:!!f()})}catch(e){tests.push({name,pass:false,error:String(e)})}}const q=document.getElementById('q'),scope=document.getElementById('scope');test('six supplied modules',()=>D.modules.length===6&&D.modules.every(m=>m.name_zh&&!m.name_zh.includes('待')));test('24 supplied cases',()=>D.cases.length===24);scope.value='knowledge';q.value='T07.02';test('knowledge ID search',()=>render().some(x=>x.id==='T07.02'));scope.value='cases';q.value='Septo';const septo=render();test('Septo specific case',()=>septo.length===1&&septo[0].name.includes('Tintrade'));q.value='Shagang';const shagang=render();test('separate Shagang',()=>shagang.length===1&&shagang[0].id!==septo[0].id);q.value='[2021] EWCA Civ 718';test('neutral citation search',()=>render().some(x=>x.name.includes('Septo')));scope.value='laws';q.value='Article 8';test('article alias and range search',()=>render().some(x=>x.name==='Model Law'));document.getElementById('reset').click();document.getElementById('kind').value='课堂录音';test('transcript filter',()=>render().every(x=>byId[x.source_id].source_type==='课堂录音'));document.getElementById('kind').value='';document.getElementById('lecture').value='LEC08';test('lesson filter',()=>render().every(x=>byId[x.source_id].lectures.includes('LEC08')));document.getElementById('reset').click();const p=document.createElement('pre');p.id='qa';p.textContent=JSON.stringify(tests);document.body.append(p);document.body.dataset.qa=tests.every(x=>x.pass)?'pass':'fail';}\n"""
 start=text.rfind("if(location.search.includes('qa=1'))")
 if start>=0:text=text[:start]+qa+text[text.find('</script>',start):]
 p.write_text(text,encoding='utf-8')
 map_markup(d,b,out/'全课程知识脑图_Knowledge Map.html');map_markup(d,b,out/dirs['00']/'全课程知识脑图_Knowledge Map.html')
 if not print_maps:return
 layouts=[];c=Canvas(2384,1684);c.text(32,50,'LLAW6328 全课程知识脑图_Knowledge Map',30,2320);c.text(32,94,'取得仲裁权 → 选择仲裁制度 → 有效启动程序 → 保护权利与财产 → 实现裁决 → 商业优化',20,2320)
 tt={t['id']:t for t in d['topics']}
 for i,m in enumerate(d['modules']):
  y=135+i*245;c.box(32,y,400,205,'#e1efec');c.text(50,y+34,m['name_zh'],23,362);h=c.text(50,y+73,m['name_en'],15,362);c.text(50,y+88+h,m['question'],17,362)
  c.line([(432,y+102),(467,y+102),(467,y+223)])
  for j,t in enumerate(m['topic_ids']):
   x=505+j*610;c.line([(467,y+223),(x+285,y+223),(x+285,y+205)]);c.box(x,y,575,205,'#ffffff');c.text(x+16,y+35,'T'+t+' '+tt[t]['name_zh'],23,543);h=c.text(x+16,y+78,tt[t]['name_en'],15,543);c.text(x+16,y+100+h,tt[t]['question'],18,543)
 layouts.append(c.write(out/dirs['00']/'全课程知识脑图_Knowledge Map'))
 for suffix in ('.svg','.pdf'):(out/('全课程知识脑图_Knowledge Map'+suffix)).write_bytes((out/dirs['00']/('全课程知识脑图_Knowledge Map'+suffix)).read_bytes())
 for topic in d['topics']:
  folder=out/topic['directory'];path=folder/'01_知识脑图_Knowledge Map/主题脑图_Topic Map.html';map_markup(d,b,path,topic);map_markup(d,b,folder/'子脑图_Topic Map.html',topic)
  nn=[n for n in d['knowledge_nodes'] if n['id'].startswith('T'+topic['id'])];c=Canvas(1190,842);column=0;y=88
  def header():c.text(30,35,topic['id']+' '+topic['name_zh']+' / '+topic['name_en'],21,1130);c.text(30,65,'课程摘要按用户完整规格；官方原文未独立核验，转换缺陷见来源记录。',12,1130)
  header()
  if not nn:nn=[{'id':topic['id'],'name_zh':topic['name_zh'],'name_en':topic['name_en'],'core_rule_summary':topic['question'],'level':1}]
  for n in nn:
   label=n['id']+' '+n['name_zh'];body=n.get('legal_question',topic['question'])+'\n'+n['name_en']+'\n'+n['core_rule_summary'];size=11.5 if n['level']==3 else 13
   lines1=wrap(label,c.font,size,510);lines2=wrap(body,c.font,11,510);height=20+len(lines1)*size*1.65+len(lines2)*11*1.65
   if y+height>815:
    column+=1;y=88
    if column>1:c.newpage();column=0;header()
   x=30+column*575;c.box(x,y,550,height,'#e1efec' if n['level']<3 else '#ffffff');h=c.text(x+14,y+20,label,size,520);c.text(x+14,y+24+h,body,11,520);y+=height+9
  prefix=folder/'01_知识脑图_Knowledge Map/主题脑图_Topic Map';layouts.append(c.write(prefix))
  for suffix in ('.svg','.pdf'):(folder/('子脑图_Topic Map'+suffix)).write_bytes(prefix.with_suffix(suffix).read_bytes())
 # Three-page distinction sheet, exactly the supplied comparison content.
 c=Canvas(1190,842)
 for i,x in enumerate(d['distinctions']):
  if i and i%7==0:c.newpage()
  if i%7==0:c.text(32,42,'易混概念_Key Distinctions',25,1120);c.text(32,73,'用户提供的课程对照摘要；正式引用仍须核对来源及适用条件。',13,1120)
  y=100+(i%7)*99;c.box(32,y,1126,88);c.text(48,y+28,x['terms'],18,1088);c.text(48,y+61,x['explanation'],15,1088)
 layouts.append(c.write(out/dirs['14']/'易混概念_Key Distinctions'))
 for suffix in ('.pdf','.svg'):(out/dirs['14']/('易混法律概念对照_Key Distinctions'+suffix)).write_bytes((out/dirs['14']/('易混概念_Key Distinctions'+suffix)).read_bytes())
 b.dump('版面验证_Layout Checks.json',layouts)

def report(d,b):
 out=b.OUT;classified=sum(s['classification_status']=='已按用户映射分类' for s in d['sources']);candidate=len(d['sources'])-classified
 text='# 制作报告_Build Report\n\n日期：2026-11-29。开始 HEAD：f0e47b54e294f91ea03b9d8d9a582ed6f40f5efa。分支：ai-readable-conversion。\n\n用户已补充完整内容规格；本轮已按该规格替换此前临时候选骨架，未继续寻找旧对话。\n\n'
 text+=f'## 实际内容\n\n- 六大模块：{len(d["modules"])}；知识主题：T01–T12；工具目录：00、13、14。\n- 二级节点：{sum(n["level"]==2 for n in d["knowledge_nodes"])}；三级节点：{sum(n["level"]==3 for n in d["knowledge_nodes"])}；总节点：{len(d["knowledge_nodes"])}。编号在 HTML、Markdown、JSON、静态图中一致。\n- 重点案例：{len(d["cases"])}；法条记录：{len(d["legislation"])}；题目识别：{len(d["issue_spotting"])}；易混概念：{len(d["distinctions"])}。\n- 独立课程资料副本：{len(d["sources"])}；用户映射分类：{classified}；候选分类：{candidate}；核心材料未分类：0。未纳入核心的材料仍保留原位置并登记。\n- 原文检索段落：{len(d["search_units"])}。大型原件按 SHA-256 去重仅复制一次，各主题交叉链接。\n\n'
 text+='## 核验状态不混同\n\n课程规则及案例命题来自用户提供的 ChatGPT 规格，不代表本任务独立核验了全部官方法律或判决全文。主要老师课件、Reading List、综合笔记的针对性阅读状态按规格声明；其余补充材料区分正文已获取、路径匹配、候选分类。官方入口未被当作最新版本核验。OCR、历史版本、草案和咨询另行标注。\n\n'
 text+='## 特殊处理\n\nClass1、Class4 正式课件从幻灯片合集定位；Class8 67页更新版优先、64页保留；2025-10-30 Tribunal and Court Support 仅归临时措施历史版本；Septo 判决文件与 Shagang 案例笔记分别索引；Team Sian Notes 提示人工查看原PDF；ARIAS Asia 标为草案；香港2026咨询标为改革建议。Case6香港仲裁地方案属于学生分析，HKMAG SCP需双方同意；Case7完整题干指向Class11物理第15页。\n\n'
 text+='## 路径与页码差异\n\n'+b.mdtable([['规格请求','真实路径/证据','处理理由']]+[[x['requested'],x['actual'],x['reason']] for x in d['mapping_differences']])+'\n\n'
 text+='## 尚未完成/待核验\n\n'
 if d['unmatched_mapping_requests']:text+='未匹配到的规格路径：\n\n'+'\n'.join('- '+x for x in d['unmatched_mapping_requests'])+'\n\n'
 else:text+='所有明确列出的课程材料路径已找到真实来源或完全重复文件的规范正文；空格、大小写和破折号差异已记录。\n\n'
 text+='完整官方法律/收费原文、适用时点、裁判全文及补充阅读逐篇精读没有被冒称完成。费用表包含全部要求的输入和输出字段；70,000美元案例保留SIAC/ICC/LCIA/SCMA的课堂币种、年份及工时假设，LMAA缺可靠费率时留待核验，不编造收费。原课堂材料自称official不等于本次已独立核验；原有SIAC资料5350与9%GST算术矛盾作为源材料差异保留，不改写原文件。\n\n'
 text+='## 技术验证\n\n[完整性验证](完整性验证_Integrity%20Verification.json)检查开始时2,177个已有文件的SHA-256及104个目录，原始文件和AI_READABLE保持不变；所有新增内容仅在本目录。复制件逐文件比对，内部链接、JSON、CSV、Excel、Word、PDF和文字边界/重叠均检查。实际离线浏览器结果见[测试记录](离线浏览器测试_Offline%20Browser%20Tests.json)。不合并main。\n'
 b.save('制作报告_Build Report.md',text)
 # Every original inventory entry remains accounted for, including excluded/unclassified material.
 inv=json.loads((b.ROOT/'AI_READABLE/INVENTORY.json').read_text(encoding='utf-8'));bys={s['sha256']:s for s in d['sources']}
 with (out/'来源清单_Source Register.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['原始路径','格式','转换状态','核心分类状态','主题','真实正文','保留说明'])
  for r in inv:
   s=bys.get(r['sha256']);w.writerow([r['source'],r['type'],r['status'],s['classification_status'] if s else '不纳入核心；原位置保留',','.join(s['topics']) if s else '',r['output'],'' if s else '字体、缓存、技术文件、重复渲染、身份/名单、无关课程或容器等不在核心复制池；未删除原资料'])
