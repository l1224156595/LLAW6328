"""Verify protection, exact copies, local links, formats, graph references and PDFs."""
import collections,csv,hashlib,html,json,os,re,subprocess,sys,zipfile
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
from xml.etree import ElementTree as ET
OUT=Path(__file__).resolve().parent;ROOT=OUT.parent
sys.path.insert(0,str(ROOT/'AI_READABLE/_work/deps'))
import pymupdf
import openpyxl
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ('href','src') and v:self.links.append(v)
def verify():
 result_path=OUT/'完整性验证_Integrity Verification.json'
 if not result_path.exists():result_path.write_text('{"technical_verification":"in_progress"}\n',encoding='utf-8')
 baseline=json.loads((OUT/'原有文件基线_Source Baseline.json').read_text(encoding='utf-8'))
 changed=[];missing=[]
 for f in baseline['files']:
  p=ROOT/f['path']
  if not p.exists():missing.append(f['path'])
  elif sha(p)!=f['sha256']:changed.append(f['path'])
 dirs=[];outside=[];old={x['path'] for x in baseline['files']}
 for base,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in ('.git',OUT.name)]
  dirs.extend((Path(base)/d).relative_to(ROOT).as_posix() for d in ds)
  for n in fs:
   p=(Path(base)/n).relative_to(ROOT).as_posix()
   if p not in old:outside.append(p)
 assert not changed and not missing and not outside,(changed,missing,outside)
 assert sorted(dirs)==baseline['directories'],'Original directory hierarchy changed'
 d=json.loads((OUT/'KNOWLEDGE_MAP.json').read_text(encoding='utf-8'));sources={s['id']:s for s in d['sources']}
 assert d['specification_status']=='provided_applied'
 assert len(d['modules'])==6 and len(d['cases'])==24 and len(d['legislation'])==53 and len(d['issue_spotting'])==20
 assert sum(n['level']==2 for n in d['knowledge_nodes'])==97
 assert all(s['name'].find('LLAW6338')<0 for s in d['sources'])
 assert len(sources)==len(d['sources']);ids={n['id'] for n in d['knowledge_nodes']};assert len(ids)==len(d['knowledge_nodes'])
 copy_checks=[]
 for s in d['sources']:
  p=ROOT/s['copy_path'];assert p.is_file() and sha(p)==s['sha256'],s['id']
  if p.suffix.lower() in ('.docx','.pptx','.xlsx'):
   with zipfile.ZipFile(p) as z:assert z.testzip() is None
  elif p.suffix.lower()=='.pdf':assert len(pymupdf.open(p))>0
  elif p.suffix.lower() in ('.md','.txt'):p.read_text(encoding='utf-8-sig')
  assert (ROOT/s['md_path']).is_file()
  for q in s.get('md_parts',[]):assert (ROOT/q).is_file()
  assert (ROOT/s['original_path'].split('!/')[0]).is_file()
  copy_checks.append({'source_id':s['id'],'sha256':s['sha256'],'copy':s['copy_path'],'status':'identical'})
 for n in d['knowledge_nodes']:
  assert all(x in sources for x in n['sources'])
  for k in ['name_zh','name_en','legal_question','level','related_topics','lectures','sources','case_ids','law_ids','content_verification','original_paths','markdown_paths','conversion_status','teacher_slide_pages']:assert k in n,(n['id'],k)
 broken=[];links_checked=0;formats=collections.Counter();pdf_checks=[];replacement=[];xlsx=[]
 files=[]
 for base,ds,fs in os.walk(OUT):
  ds[:]=[x for x in ds if x!='临时处理_Work' and x!='__pycache__']
  files.extend(Path(base)/x for x in fs)
 for p in files:
  ext=p.suffix.lower();formats[ext]+=1
  if '资料副本_Source Copies' in p.parts:continue
  targets=[]
  if ext in ('.md','.html','.svg','.json','.csv','.py','.ps1'):
   text=p.read_text(encoding='utf-8-sig')
   if ext in ('.svg','.html') and ('<meta charset="utf-8">' in text or ext=='.svg'):
    assert '�' not in re.sub(r'<script[\s\S]*?</script>','',text) or ext=='.html'
   if ext=='.md':targets=re.findall(r'\]\(([^\s)]+)\)',text)
   elif ext=='.html':
    parser=Links();parser.feed(text);targets=parser.links
    assert not re.search(r'<(?:script|link|img)[^>]+(?:src|href)=["\']https?://',text,re.I),'External asset'
   elif ext=='.svg':ET.fromstring(text)
   elif ext=='.json':json.loads(text)
  for target in targets:
   if target.startswith(('https:','http:','mailto:','data:','#','${')):continue
   path=unquote(urlsplit(html.unescape(target)).path)
   if path and not (p.parent/path).resolve().exists():broken.append({'file':p.relative_to(OUT).as_posix(),'target':target})
   links_checked+=1
  if ext=='.pdf':
   doc=pymupdf.open(p);assert len(doc)>0
   problems=[];overlaps=[]
   for pg in doc:
    spans=[s for b in pg.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans'] if s['text'].strip()]
    for s in spans:
     r=pymupdf.Rect(s['bbox'])
     if r.x0<-.5 or r.y0<-.5 or r.x1>pg.rect.width+.5 or r.y1>pg.rect.height+.5:problems.append(s['text'])
    for i,s in enumerate(spans):
     a=pymupdf.Rect(s['bbox'])
     for other in spans[i+1:]:
      b=pymupdf.Rect(other['bbox']);intersection=a&b
      if not intersection.is_empty and intersection.get_area()>min(a.get_area(),b.get_area())*.2:overlaps.append([s['text'],other['text']])
   assert not problems and not overlaps,(str(p),problems,overlaps[:3])
   pdf_checks.append({'file':p.relative_to(OUT).as_posix(),'pages':len(doc),'text_outside_page':0,'overlapping_text_spans':0})
  elif ext=='.xlsx':
   with zipfile.ZipFile(p) as z:assert z.testzip() is None
   w=openpyxl.load_workbook(p,data_only=False);assert w.sheetnames
   for ws in w:
    for row in ws:
     for c in row:
      if c.hyperlink and c.hyperlink.target and not c.hyperlink.target.startswith(('http:','https:')):
       target=unquote(c.hyperlink.target)
       assert (p.parent/target).resolve().exists(),(p,c.coordinate,target)
   xlsx.append({'file':p.relative_to(OUT).as_posix(),'sheets':w.sheetnames,'opened':'pass'})
  elif ext=='.docx':
   with zipfile.ZipFile(p) as z:assert z.testzip() is None;ET.fromstring(z.read('word/document.xml'))
 assert not broken,broken[:10]
 with (OUT/'SOURCE_MAPPING.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
 assert {(x['source_id'],x['topic_id']) for x in rows}=={(s['id'],t) for s in d['sources'] for t in s['topics']}
 browser=json.loads((OUT/'离线浏览器测试_Offline Browser Tests.json').read_text(encoding='utf-8'));assert all(x['status']=='pass' for x in browser)
 diff=subprocess.check_output(['git','diff','--name-only',baseline['head'],'--','.',':(exclude)'+OUT.name],cwd=ROOT).decode().strip();assert not diff
 result={'date':'2026-11-29','start_head':baseline['head'],'branch':subprocess.check_output(['git','branch','--show-current'],cwd=ROOT).decode().strip(),'original_files_sha256_verified':len(baseline['files']),'original_files_modified':changed,'original_files_deleted':missing,'original_hierarchy_unchanged':True,'new_files_outside_toolkit':outside,'AI_READABLE_unchanged':True,'copies_verified':len(copy_checks),'unique_copy_sha256':len({x['sha256'] for x in copy_checks}),'internal_links_checked':links_checked,'broken_links':broken,'formats':dict(formats),'generated_pdf_checks':pdf_checks,'xlsx_checks':xlsx,'browser_tests':browser,'sources':len(sources),'search_units':len(d['search_units']),'knowledge_nodes':len(ids),'specification_status':d['specification_status'],'legal_content_verification':d['verification_note'],'supplied_cases':len(d['cases']),'supplied_legislation_records':len(d['legislation']),'classified_sources':sum(s['classification_status']=='已按用户映射分类' for s in d['sources']),'candidate_sources':sum(s['classification_status']!='已按用户映射分类' for s in d['sources']),'technical_verification':'pass','copy_checks':copy_checks}
 (OUT/'完整性验证_Integrity Verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in result.items() if k not in ('copy_checks','generated_pdf_checks','xlsx_checks','browser_tests')},ensure_ascii=True))
if __name__=='__main__':verify()
