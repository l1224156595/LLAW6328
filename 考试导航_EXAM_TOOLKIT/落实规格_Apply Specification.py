"""Apply the supplied 2026-11-29 specification without changing protected files."""
import collections,csv,difflib,hashlib,html,importlib.util,json,os,re,sys,unicodedata
from pathlib import Path
from urllib.parse import quote
OUT=Path(__file__).resolve().parent;ROOT=OUT.parent;sys.path.insert(0,str(OUT))
cp=importlib.util.spec_from_file_location('course_spec',OUT/'内容规格_Course Specification.py');cs=importlib.util.module_from_spec(cp);cp.loader.exec_module(cs)
for key in ('MODULES','QUESTIONS','TREE','CASES','LAWS','ISSUES','DISTINCTIONS','EDGES','OFFICIAL','TEACHERS','mappings','lines'):globals()[key]=getattr(cs,key)
sp=importlib.util.spec_from_file_location('builder',OUT/'制作脚本_Build Toolkit.py');b=importlib.util.module_from_spec(sp);sp.loader.exec_module(b)
SUPPLIED='用户提供 ChatGPT 课程摘要；官方法律/判决原文未独立核验'
def norm(p):return re.sub(r'[\s_\-–—―]','',unicodedata.normalize('NFKC',p).casefold())
def main():
 d=json.loads((OUT/'KNOWLEDGE_MAP.json').read_text(encoding='utf-8'));inventory=json.loads((ROOT/'AI_READABLE/INVENTORY.json').read_text(encoding='utf-8'))
 byid={s['id']:s for s in d['sources']};byout={norm(s['md_path']):s for s in d['sources']};bysha={s['sha256']:s for s in d['sources']};diffs=[];unmatched=[];explicit=set();bindings=[]
 # Remove only a task-created copy of an explicitly excluded unrelated course.
 excluded=[s for s in d['sources'] if 'LLAW6338' in s['name']]
 for s in excluded:
  p=(ROOT/s['copy_path']).resolve();assert p.is_relative_to(OUT/'资料副本_Source Copies') and hashlib.sha256(p.read_bytes()).hexdigest()==s['sha256'];p.unlink()
 d['sources']=[s for s in d['sources'] if s not in excluded];byid={s['id']:s for s in d['sources']};byout={norm(s['md_path']):s for s in d['sources']}
 for s in d['sources']:s['topics']=[];s['topic_pages']={};s['mapping_requests']=[];s['classification_status']='候选分类';s['content_status']=['正文已获取','仅索引路径匹配'];s['official_original_verified']=False
 def resolve(request):
  target='AI_READABLE/'+request
  if norm(target) in byout:s=byout[norm(target)]
  else:
   candidates=[r for r in inventory if r.get('output') and (norm(r['output'])==norm(target) or norm(r['source'].rsplit('/',1)[-1]+'.md')==norm(request.rsplit('/',1)[-1]))]
   s=next((bysha[r['sha256']] for r in candidates if r['sha256'] in bysha and bysha[r['sha256']] in d['sources']),None)
   if not s:
    best=sorted(((difflib.SequenceMatcher(None,norm(target),norm(x['md_path'])).ratio(),x) for x in d['sources']),key=lambda p:p[0],reverse=True)
    if best and best[0][0]>.91:s=best[0][1]
   if not s:unmatched.append(request);return None
  if target!=s['md_path']:diffs.append({'requested':target,'actual':s['md_path'],'reason':'按库存匹配大小写、空格、破折号或完全重复文件的规范正文'})
  return s
 def bind(topic,request,pages=None,teacher=False):
  s=resolve(request)
  if not s:return
  if topic not in s['topics']:s['topics'].append(topic)
  s['classification_status']='已按用户映射分类';s['mapping_requests'].append(request);explicit.add(s['id'])
  if pages:
   if pages=='全文':valid=[[1,s['pages']]] if s['pages'] else []
   else:
    valid=[]
    for interval in pages.split(','):
     a,z=map(int,interval.split('-'))
     if s['pages'] and z>s['pages']:
      diffs.append({'requested':request+' pp '+interval,'actual':'原 PDF '+str(s['pages'])+' 页','reason':'请求页码超出物理页数；记录差异，仅索引实际存在页码'});z=s['pages']
     if a<=z:valid.append([a,z])
   s['topic_pages'][topic]=valid
  if teacher:s['source_type']='老师课件';s['content_status']=['正文已获取','课程内容已进行针对性阅读（用户提供的 ChatGPT 规格）']
  bindings.append({'topic':topic,'requested':request,'source_id':s['id'],'actual':s['md_path'],'pages':s['topic_pages'].get(topic),'classification':'用户明确映射'})
 for topic,path,pages in TEACHERS:bind(topic,path,pages,True)
 for topic,path in mappings():bind(topic,path)
 default={'LEC01':['01'],'LEC02':['02'],'LEC03':['03'],'LEC04':['04'],'LEC05':['05'],'LEC06':['06'],'LEC07':['07'],'LEC08':['08'],'LEC09':['09'],'LEC10':['10'],'LEC11':['11','12']}
 for s in d['sources']:
  if not s['topics']:s['topics']=next((default[x] for x in s['lectures'] if x in default),['12']);s['classification_status']='候选分类（课次/标题定位；非用户逐文件映射）'
  if re.search(r'(?i)(reading.*list|class\s*[2-9]|class\s*1[01])',s['name']) and 'reading' in s['name'].lower() and ('list' in s['name'].lower() or re.match(r'class\s*(8|9|10|11)[ _]+reading',s['name'],re.I)):
   s['content_status']=['正文已获取','课程内容已进行针对性阅读（Reading List；用户提供的规格）']
  if 'Class1-9_' in s['name']:s['content_status']=['正文已获取','课程内容已进行针对性阅读（综合笔记；用户提供的规格）']
  if 'Court of Appeal case' in s['name']:s['content_status']=['正文已获取','用户确认身份：Septo Trading v Tintrade 判决文件','课程内容已进行针对性阅读'];s['source_type']='案例判决';s['tags'].append('Septo 判决；不是 Shagang v Daewoo')
  if 'Case study-note' in s['name']:s['tags'].append('主要是 Case6 学生分析；不是七案完整老师答案')
  if 'ARIAS' in s['name'].upper() and 'Draft' in s['name']:s['tags']=list(set(s['tags']+['草案 Draft，非生效正式规则']))
  if s['conversion_status']=='部分转换':s['content_status'].append('存在 OCR/图形或其他转换限制，见 reliability_issues')
  if 'Team_Sian' in s['name']:s['content_status'].append('OCR质量不足，需人工查看原始 PDF')
  if 'Tribunal and Court Support' in s['name']:s['topics']=['08'];s['content_status'].append('历史版本：2025-10-30')
  s['topics']=sorted(set(s['topics']));s['content_verification']='；'.join(s['content_status'])+'；官方法律原文待核验（未声称已核验）'
 d['search_units']=[x for x in d['search_units'] if x['source_id'] in byid]
 for u in d['search_units']:u['topics']=byid[u['source_id']]['topics'];u['kind']=byid[u['source_id']]['source_type']
 d['modules']=[{'id':i,'name_zh':cn,'name_en':en,'question':q,'topic_ids':tt} for i,cn,en,q,tt in MODULES]
 for t in d['topics']:
  if t['id'] in QUESTIONS:t['question']=QUESTIONS[t['id']]
 d['specification_status']='provided_applied';d['verification_note']=SUPPLIED;d['cross_links']=[{'from':a,'to':z,'origin':'用户第六部分'} for a,z in EDGES]
 cases=[]
 for i,(name,cite,triggers,rule,topics,course,aliases) in enumerate(lines(CASES),1):
  keys=[k.casefold() for k in aliases.split(',')];hits=[u for u in d['search_units'] if any(k in u['text'].casefold() for k in keys)]
  if 'Septo' in name:hits.sort(key=lambda u:'Court of Appeal case' not in byid[u['source_id']]['name'])
  elif 'Shagang' in name:hits.sort(key=lambda u:'Case study-note' not in byid[u['source_id']]['name'])
  else:
   m=re.search(r'Class(\d+)',course)
   if m:hits.sort(key=lambda u:f'LEC{int(m[1]):02}' not in u['lectures'])
  ss=[s for s in d['sources'] if any(t in s['topics'] for t in topics.split(','))];hit=hits[0] if hits else {'source_id':ss[0]['id'],'page':None}
  cases.append({'id':f'C{i:03}','name':name,'citation':cite or '用户未提供完整引注；不得补造','trigger_words':triggers,'core_rule':rule,'excerpt':rule,'topics':topics.split(','),'course':course,'source_id':hit['source_id'],'page':hit['page'],'source_ids':list(dict.fromkeys(u['source_id'] for u in hits)) or [hit['source_id']],'occurrences':[{'source_id':u['source_id'],'page':u['page'],'page_kind':u.get('page_kind')} for u in hits],'verified':SUPPLIED,'official_judgment_verified':False,'locator_status':'原文关键词匹配' if hits else '课程来源映射；未定位原文出现页'})
 d['cases']=cases
 laws=[]
 for i,(name,ref,q,topics) in enumerate(lines(LAWS),1):
  topicids=topics.split(',');ss=[s for s in d['sources'] if s['source_type']=='老师课件' and any(t in s['topics'] for t in topicids)]
  if not ss:ss=[s for s in d['sources'] if any(t in s['topics'] for t in topicids)]
  official=next((url for key,url in sorted(OFFICIAL.items(),key=lambda kv:-len(kv[0])) if key in name),None)
  laws.append({'id':f'L{i:03}','name':name,'reference':ref,'question':q,'excerpt':q,'topics':topicids,'source_id':ss[0]['id'],'source_ids':[s['id'] for s in ss],'page':None,'official_url':official,'verified':'用户提供法条映射；官方法律原文待核验；不是最新版本独立核验','official_original_verified':False})
 for law in laws:
  ref=law['reference'];numbers=set(re.findall(r'\d+[A-Za-z]?',ref))
  for m in re.finditer(r'(\d+)([A-Z]?)[–-](\d+)([A-Z]?)',ref):
   a,aa,z,zz=m.groups()
   if a==z and (aa or zz):numbers.update(a+chr(c) for c in range(ord(aa or 'A'),ord(zz or aa)+1))
   elif int(z)-int(a)<150:numbers.update(str(i) for i in range(int(a),int(z)+1))
  numbers.update(re.findall(r'\b[IVX]+\b',ref))
  law['search_terms']=' '.join(f'Article {n} Art. {n} section {n} s. {n} Rule {n}' for n in sorted(numbers))
 d['legislation']=laws;nodes=[]
 def enrich(n):
  tt=n['related_topics'];ss=[s for s in d['sources'] if tt[0] in s['topics']]
  n.update(sources=[s['id'] for s in ss],lectures=sorted({l for s in ss for l in s['lectures']}),case_ids=[x['id'] for x in cases if any(t in x['topics'] for t in tt)],law_ids=[x['id'] for x in laws if any(t in x['topics'] for t in tt)],original_paths=[s['original_path'] for s in ss],markdown_paths=[s['md_path'] for s in ss],source_types=sorted({s['source_type'] for s in ss}),conversion_status={s['id']:s['conversion_status'] for s in ss},teacher_slide_pages=[{'source_id':s['id'],'topic_id':t,'page_ranges':s['topic_pages'][t],'reliability':'用户指定重点页码，已核对原 PDF 页数'} for s in ss for t in tt if t in s['topic_pages']],content_verification=SUPPLIED,official_original_verified=False,ocr_limitations=[{'source_id':s['id'],'issues':s['tags'] or s['reliability_issues']} for s in ss if s['conversion_status']=='部分转换'],chapter_locator=n['id'])
  n['ocr_limitations']=[{'source_id':s['id'],'status':'转换限制详见 source.reliability_issues','flags':s['tags']} for s in ss if s['conversion_status']=='部分转换']
  if n['id'].startswith('T12.07') or n['id'].startswith('T12.08'):
   page=15 if n['id'].startswith('T12.07') else 16
   n['teacher_slide_pages']=[dict(v,page_ranges=[[page,page]]) for v in n['teacher_slide_pages'] if byid[v['source_id']]['name']=='Class 11 Slides.pdf']
  nodes.append(n)
 for t in d['topics']:
  if t['id'] not in QUESTIONS:continue
  enrich({'id':'T'+t['id'],'name_zh':t['name_zh'],'name_en':t['name_en'],'legal_question':t['question'],'keywords_zh':[t['name_zh']],'keywords_en':t['name_en'].split(),'level':1,'related_topics':[t['id']],'core_rule_summary':'见所列二级、三级知识点；课程总逻辑：取得仲裁权 → 选择仲裁制度 → 有效启动程序 → 保护请求权及财产 → 取得并实现裁决 → 从商业角度优化争议解决方案。','related_nodes':[e['to'] for e in d['cross_links'] if e['from']=='T'+t['id']]})
 for nid,cn,en,points in lines(TREE):
  topic=nid[1:3];bullets=points.split('；');extra=re.findall(r'T(\d{2})',points);tt=list(dict.fromkeys([topic]+extra))
  kw=re.findall(r'[A-Za-z][A-Za-z0-9&. -]{2,55}',en+' '+points)
  enrich({'id':nid,'name_zh':cn,'name_en':en,'legal_question':f'如何分析“{cn}”这一法律问题？','keywords_zh':[cn]+[x for x in bullets if re.search('[\u4e00-\u9fff]',x)],'keywords_en':kw,'level':2,'parent_id':'T'+topic,'related_topics':tt,'core_rule_summary':points,'points':bullets,'related_nodes':['T'+t for t in tt if t!=topic]})
  for j,point in enumerate(bullets,1):
   english=' / '.join(re.findall(r'[A-Za-z][A-Za-z0-9&. -]{1,65}',point)) or en
   enrich({'id':nid+f'.{j:02}','name_zh':point,'name_en':english,'legal_question':f'在“{cn}”中如何分析：{point}','keywords_zh':[cn,point],'keywords_en':[english],'level':3,'parent_id':nid,'related_topics':tt,'core_rule_summary':point,'related_nodes':[nid]})
 d['knowledge_nodes']=nodes;d['issue_spotting']=[{'trigger':a,'issue':z,'knowledge_ids':t.split(',')} for a,z,t in lines(ISSUES)];d['distinctions']=[{'terms':a,'explanation':z} for a,z in lines(DISTINCTIONS)];d['mapping_differences']=diffs;d['unmatched_mapping_requests']=list(dict.fromkeys(unmatched))
 d['mapping_bindings']=bindings;d['official_sources']=OFFICIAL
 b.dump('既有内容规格_Content Specification.json',{'status':'provided_applied','origin':'用户 2026-11-29 完整内容规格','modules':d['modules'],'tree':lines(TREE),'cases':cases,'legislation':laws,'issue_spotting':d['issue_spotting'],'distinctions':d['distinctions'],'mapping_requests':mappings(),'teacher_pages':TEACHERS})
 b.TYPES={'老师课件':'03_老师课件_Lecture Slides','指定阅读':'04_指定阅读_Required Readings','法律原文':'05_法律条文_Legislation','案例判决':'06_重点判例_Cases','课堂录音':'07_课堂录音_Transcripts','学生展示':'08_小组展示_Presentations','复习笔记':'09_中英复习笔记_Bilingual Notes','嘉宾观点':'04_指定阅读_Required Readings','考试要求':'09_中英复习笔记_Bilingual Notes'}
 b.WARN='按用户完整规格分类；补充资料及官方原文核验状态见各条目'
 # Remove only generated former category indexes; copied source bytes are untouched.
 for topic in d['topics']:
  folder=OUT/topic['directory']
  for sub in list(folder.iterdir()):
   if sub.is_dir() and sub.name in ['老师原始课件_Lecture Slides','指定阅读_Required Readings','法律条文_Legislation','重点判例_Cases','课堂录音_Transcripts','小组展示_Presentations','中英复习笔记_Bilingual Notes']:
    assert sub.resolve().is_relative_to(OUT)
    for p in sub.iterdir():assert p.name=='索引_Index.md';p.unlink()
    sub.rmdir()
 b.copies_and_indexes(d)
 rp=importlib.util.spec_from_file_location('specified_ui',OUT/'规格界面_Specified UI.py');ui=importlib.util.module_from_spec(rp);rp.loader.exec_module(ui)
 ui.deliver(d,b)
 print(json.dumps({'sources':len(d['sources']),'classified':sum(s['classification_status']=='已按用户映射分类' for s in d['sources']),'candidate':sum(s['classification_status']!='已按用户映射分类' for s in d['sources']),'nodes':len(nodes),'second_level':sum(n['level']==2 for n in nodes),'cases':len(cases),'laws':len(laws),'unmatched_requests':d['unmatched_mapping_requests'],'path_differences':len(diffs)},ensure_ascii=True))
if __name__=='__main__':main()
