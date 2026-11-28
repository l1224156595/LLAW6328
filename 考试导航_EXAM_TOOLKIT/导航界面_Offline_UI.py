"""Self-contained offline UI and deterministic printable vector maps."""
import html,json,math,os,re,sys
from pathlib import Path
from urllib.parse import quote
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'AI_READABLE/_work/deps'))
import pymupdf as fitz

CSS='''*{box-sizing:border-box}body{margin:0;background:#f4f1e9;color:#18343c;font:15px/1.65 "Microsoft YaHei",system-ui,sans-serif}a{color:#14677a;text-decoration:none}a:hover{text-decoration:underline}header{background:#153b46;color:#fff;padding:34px max(24px,5vw)}header a{color:#d7edf1}.eyebrow{font-size:12px;letter-spacing:.18em;color:#a9d8d9}h1{font-size:32px;line-height:1.3;margin:8px 0}h2{font-size:20px;margin:0 0 14px}h3{font-size:17px;margin:0}p{margin:8px 0}main{max-width:1480px;margin:auto;padding:24px}.banner{padding:14px 18px;background:#fff2cc;border-left:4px solid #bc8131;margin-bottom:20px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}.card{background:#fff;border:1px solid #d9dfdc;border-radius:10px;padding:18px}.module{background:#e8efec}.muted{color:#667b7d;font-size:13px}.controls{position:sticky;top:0;background:#f4f1e9ef;padding:16px 0;z-index:5;display:flex;gap:10px;flex-wrap:wrap}input,select,button{font:inherit;border:1px solid #aabcb9;border-radius:7px;padding:10px;background:#fff;color:#18343c}input[type=search]{flex:1;min-width:250px}button{cursor:pointer}button:hover{background:#deebe8}.tag{display:inline-block;background:#e5eff0;color:#315e69;padding:2px 7px;border-radius:4px;font-size:12px;margin:2px}#results .card{margin:12px 0}.snippet{white-space:pre-wrap;font-size:14px;color:#334c50;max-height:180px;overflow:auto}.paths{word-break:break-word;font-size:12px}details{background:#fff;padding:12px;margin:8px 0;border:1px solid #d9dfdc;border-radius:6px}summary{cursor:pointer;font-weight:600}.tree{transform-origin:top left;transition:transform .1s}.tree .children{margin-left:22px;border-left:2px solid #acc5c5;padding-left:18px}.toolbar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}mark{background:#ffe8a2}footer{padding:24px 5vw;background:#e1e8e3;color:#527074}#qa{white-space:pre-wrap}body[data-qa=pass] #qa{background:#daf3da} @media(max-width:600px){h1{font-size:25px}main{padding:15px}.controls{position:static}.tree .children{margin-left:7px;padding-left:8px}}@media print{.controls,.toolbar{display:none}details{break-inside:avoid}.tree{transform:none!important}header{background:#fff;color:#18343c}body{background:#fff}}'''
def frame(title,body,script='',data=None):
 payload='' if data is None else '<script id="dataset" type="application/json">'+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+'</script>'
 return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><style>'+CSS+'</style><header><div class="eyebrow">LLAW6328 · MARITIME ARBITRATION · OFFLINE EXAM TOOLKIT</div><h1>'+title+'</h1><div>原文定位 · 课次筛选 · 案例与法条检索</div></header><main>'+body+'</main><footer>课程原文和候选索引分开标识；法律命题须核对来源及适用版本。离线页面不发出网络请求。</footer>'+payload+'<script>'+script+'</script></html>'

DASH_JS=r'''
const D=JSON.parse(document.getElementById('dataset').textContent),byId=Object.fromEntries(D.sources.map(s=>[s.id,s]));window.TOOLKIT=D;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const url=s=>s.split('/').map(encodeURIComponent).join('/');
const topicNames=Object.fromEntries(D.topics.map(t=>[t.id,t]));
const rootPath=p=>'../../'+url(p),copyPath=p=>'../'+url(p.split('/').slice(1).join('/'));
function filterRows(){const q=document.getElementById('q').value.trim().toLocaleLowerCase(),topic=document.getElementById('topic').value,lesson=document.getElementById('lecture').value,kind=document.getElementById('kind').value,scope=document.getElementById('scope').value;
let rows=scope==='cases'?D.cases.map(x=>({...x,title:x.name,text:x.excerpt,kind:'案例判决'})):scope==='laws'?D.legislation.map(x=>({...x,title:x.reference,text:x.excerpt,kind:'法律原文'})):D.search_units;
return rows.filter(x=>{const s=byId[x.source_id];if(topic&&!x.topics.includes(topic))return false;if(lesson&&!s.lectures.includes(lesson))return false;if(kind&&s.source_type!==kind)return false;return !q||[x.title,x.text,s.name,s.id,...s.tags,...x.topics.map(t=>topicNames[t].name_zh+' '+topicNames[t].name_en)].join(' ').toLocaleLowerCase().includes(q)});}
function render(){const all=filterRows(),q=document.getElementById('q').value.trim().toLocaleLowerCase();document.getElementById('count').textContent=`${all.length} 条匹配 · 显示前 ${Math.min(all.length,100)} 条`;document.getElementById('results').innerHTML=all.slice(0,100).map(x=>{const s=byId[x.source_id],text=x.text||'',i=q?text.toLocaleLowerCase().indexOf(q):-1,snippet=text.slice(Math.max(0,i-100),Math.max(0,i-100)+650),questions=x.topics.map(t=>topicNames[t].question).join(' / ');return `<article class="card"><h3>${esc(x.title)}</h3><p>${esc(questions)}</p><p>${s.lectures.map(t=>`<span class="tag">${esc(t)}</span>`).join('')}<span class="tag">${esc(s.source_type)}</span><span class="tag">${x.page?esc(x.page_kind||'原文页')+' '+x.page:esc(x.page_kind||'页码见原文')}</span></p><p class="muted">${esc(s.tags.join('；'))}</p><div class="snippet">${esc(snippet)}</div><p><a href="${copyPath(s.copy_path)}${s.format==='PDF'&&x.page?'#page='+x.page:''}">打开原件副本</a> · <a href="${rootPath(s.md_path)}">AI_READABLE 全文</a> · <a href="${rootPath(s.original_path.split('!/')[0])}">原始来源</a></p><div class="paths">${esc(s.original_path)}<br>${esc(s.md_path)}</div><p class="muted">${esc(s.content_verification)} · ${esc(s.conversion_status)}</p></article>`}).join('')||'<div class="card">没有匹配。可减少筛选条件或搜索英文术语。</div>';return all;}
for(const el of document.querySelectorAll('.controls input,.controls select'))el.addEventListener('input',render);
document.getElementById('reset').onclick=()=>{document.querySelectorAll('.controls input,.controls select').forEach(x=>x.value='');render()};
for(const button of document.querySelectorAll('[data-kind]'))button.onclick=()=>{document.getElementById('reset').click();document.getElementById('kind').value=button.dataset.kind;render()};
for(const button of document.querySelectorAll('[data-query]'))button.onclick=()=>{document.getElementById('reset').click();document.getElementById('q').value=button.dataset.query;render()};
document.addEventListener('keydown',e=>{if(e.key==='/'&&!/INPUT|TEXTAREA/.test(document.activeElement.tagName)){e.preventDefault();document.getElementById('q').focus()}});
window.ToolkitSearch={render,filterRows};render();
if(location.search.includes('qa=1')){const tests=[];function test(n,f){try{if(!f())throw Error('false');tests.push({name:n,pass:true})}catch(e){tests.push({name:n,pass:false,error:String(e)})}};
test('sources loaded',()=>D.sources.length>80);test('search units loaded',()=>D.search_units.length>100);const q=document.getElementById('q');q.value='Septo';let rows=render();test('Septo search',()=>rows.length>0&&rows.every(x=>(x.text+' '+x.title+' '+byId[x.source_id].name).toLowerCase().includes('septo')));q.value='Shagang';test('separate Shagang search',()=>render().length>0);q.value='';document.getElementById('kind').value='课堂录音';test('transcript filter',()=>render().every(x=>byId[x.source_id].source_type==='课堂录音'));document.getElementById('kind').value='';document.getElementById('lecture').value='LEC08';test('lesson filter',()=>render().every(x=>byId[x.source_id].lectures.includes('LEC08')));document.getElementById('lecture').value='';document.getElementById('scope').value='laws';q.value='Article';test('article search',()=>render().length>0);document.getElementById('reset').click();const p=document.createElement('pre');p.id='qa';p.textContent=JSON.stringify(tests);document.body.append(p);document.body.dataset.qa=tests.every(x=>x.pass)?'pass':'fail';}
'''

def dashboard(data,out,dirs):
 topics=''.join(f'<option value="{t["id"]}">{t["id"]} {t["name_zh"]}</option>' for t in data['topics'])
 lessons=sorted({x for s in data['sources'] for x in s['lectures']})
 kinds=sorted({s['source_type'] for s in data['sources']})
 modules=''.join('<div class="card module"><h3>'+html.escape(m.get('name_zh') or m['id']+' 六大模块规格待导入')+'</h3><p class="muted">'+html.escape(m.get('name_en') or 'Awaiting supplied specification')+'</p>'+''.join(f'<a href="../{quote(dirs[t],safe="/")}/INDEX.md">{t}</a> ' for t in m.get('topic_ids',[]) if t in dirs)+'</div>' for m in data['modules'])
 body='<div class="banner">当前六大模块、二三级知识点及法律速查表的既有 ChatGPT 规格未取得。原文检索可以使用；候选匹配不代表法律命题已核验。</div><div class="toolbar"><a href="../考试首页_Exam%20Home.md">Markdown 首页</a> · <a href="../全课程知识脑图_Knowledge%20Map.html">可交互总脑图</a> · <a href="../AI_EXAM_INDEX.md">AI 索引</a> · <a href="../'+quote(dirs['14'],safe='/')+'/考试时间规划_Exam%20Schedule.md">考试时间规划</a></div><section><h2>六大知识模块</h2><div class="grid">'+modules+'</div></section><section style="margin-top:24px"><h2>所有主题及法律问题</h2><div class="grid">'+''.join(f'<a class="card" href="../{quote(t["directory"],safe="/")}/INDEX.md"><h3>{t["id"]} {t["name_zh"]}</h3><div class="muted">{t["name_en"]}</div><p>{t["question"]}</p></a>' for t in data['topics'])+'</div></section>'
 body+='<h2 style="margin-top:28px">原文检索 <span class="muted">按 / 聚焦搜索</span></h2><div class="controls"><input id="q" type="search" placeholder="中文 / English / Septo / Article 8" aria-label="中英文检索"><select id="scope" aria-label="检索范围"><option value="">全部原文</option><option value="cases">案例候选</option><option value="laws">法条候选</option></select><select id="topic" aria-label="主题"><option value="">全部主题</option>'+topics+'</select><select id="lecture" aria-label="课次"><option value="">全部课次</option>'+''.join(f'<option>{x}</option>' for x in lessons)+'</select><select id="kind" aria-label="来源类型"><option value="">全部来源类型</option>'+''.join(f'<option>{x}</option>' for x in kinds)+'</select><button id="reset">清除筛选</button></div><p id="count" role="status"></p><section id="results"></section>'
 start=body.index('<h2 style="margin-top:28px">原文检索');section=body.index('<section><h2>六大知识模块')
 body=body[:section]+'<details><summary>六大模块及全部知识主题导航（展开）</summary>'+body[section:start]+'</details><div class="toolbar"><button data-kind="老师课件">老师课件</button><button data-kind="课堂录音">课堂录音</button><button data-kind="考试要求">考试要求</button><button data-query="Class1-9">综合复习笔记</button></div>'+body[start:]
 light={k:data[k] for k in ('modules','topics','sources','search_units','cases','legislation')}
 (out/dirs['00']/'考试控制台_Exam Dashboard.html').write_text(frame('考试控制台_Exam Dashboard',body,DASH_JS,light),encoding='utf-8')

MAP_JS=r'''
let scale=1;const tree=document.getElementById('tree');function zoom(n){scale=Math.max(.5,Math.min(2,scale+n));tree.style.transform=`scale(${scale})`;document.getElementById('zoomvalue').textContent=Math.round(scale*100)+'%'}
document.getElementById('expand').onclick=()=>document.querySelectorAll('details').forEach(x=>x.open=true);document.getElementById('collapse').onclick=()=>document.querySelectorAll('details').forEach(x=>x.open=false);document.getElementById('plus').onclick=()=>zoom(.1);document.getElementById('minus').onclick=()=>zoom(-.1);document.getElementById('search').oninput=e=>{const q=e.target.value.toLowerCase();document.querySelectorAll('.topic').forEach(x=>{x.hidden=q&&!x.textContent.toLowerCase().includes(q);if(q&&!x.hidden)x.querySelectorAll('details').forEach(d=>d.open=true)})};
if(location.search.includes('qa=1')){const test=[];document.getElementById('collapse').click();test.push({name:'collapse',pass:[...document.querySelectorAll('details')].every(x=>!x.open)});document.getElementById('expand').click();test.push({name:'expand',pass:[...document.querySelectorAll('details')].every(x=>x.open)});document.getElementById('plus').click();test.push({name:'zoom',pass:scale>1});let q=document.getElementById('search');q.value='仲裁';q.dispatchEvent(new Event('input'));test.push({name:'search',pass:[...document.querySelectorAll('.topic')].some(x=>!x.hidden)});q.value='';q.dispatchEvent(new Event('input'));const p=document.createElement('pre');p.id='qa';p.textContent=JSON.stringify(test);document.body.append(p);document.body.dataset.qa=test.every(x=>x.pass)?'pass':'fail';}
'''
def map_html(data,out,dirs,topic=None):
 root=topic is None;prefix='' if root else '../'
 subset=data['topics'] if root else [topic]
 body='<div class="banner">15 个主题遵照用户目录。六大模块及二三级法律命题的既有规格未取得；以下检索分支只标识资料类别和候选来源。</div><div class="toolbar"><button id="expand">全部展开</button><button id="collapse">全部折叠</button><button id="minus">− 缩小</button><button id="plus">＋ 放大</button><span id="zoomvalue">100%</span><input id="search" type="search" placeholder="搜索节点 / Search nodes" aria-label="搜索节点"><a href="'+prefix+'考试首页_Exam%20Home.md">Markdown 首页</a></div><div id="tree" class="tree">'
 if root:
  body+='<h2>六大模块（等待导入既有规格）</h2><div class="grid">'+''.join('<div class="card module">'+html.escape(m.get('name_zh') or m['id']+' 待导入')+'</div>' for m in data['modules'])+'</div><h2 style="margin-top:20px">已明确的 15 个主题</h2>'
 for t in subset:
  folder=t['directory'];sources=[s for s in data['sources'] if t['id'] in s['topics']]
  body+='<section class="topic"><details open><summary>'+t['id']+' '+html.escape(t['name_zh']+' / '+t['name_en'])+'</summary><p>'+t['question']+'</p><p><a href="'+(quote(folder,safe='/')+'/' if root else '')+'INDEX.md">主题索引</a></p><div class="children">'
  for kind in sorted({s['source_type'] for s in sources}):
   ss=[s for s in sources if s['source_type']==kind]
   body+='<details><summary>'+kind+'：如何讨论“'+t['name_zh']+'”？</summary>'
   for s in ss:
    path=quote(os.path.relpath(out.parent/s['md_path'],out if root else out/folder).replace('\\','/'),safe='/')
    body+='<p><a href="'+path+'">'+html.escape(s['name'])+'</a><br><span class="muted">'+html.escape('；'.join(s['tags']) or '候选匹配；法律命题未核验')+'</span></p>'
   body+='</details>'
  body+='</div></details></section>'
 body+='</div>'
 title='全课程知识脑图_Knowledge Map' if root else '子脑图_Topic Map'
 path=out/(title+'.html') if root else out/folder/(title+'.html')
 path.write_text(frame(title,body,MAP_JS),encoding='utf-8')

def wrap(text,font,size,width):
 lines=[];line=''
 for char in text:
  if char=='\n' or font.text_length(line+char,fontsize=size)>width:
   lines.append(line);line='' if char=='\n' else char
  else:line+=char
 if line:lines.append(line)
 return lines

def vector_map(out,title,topics,allmap=False):
 comparison=title.startswith('易混')
 width,height=(2384,1684) if allmap and not comparison else (1190,842)
 doc=fitz.open();page=doc.new_page(width=width,height=height);font=fitz.Font(fontfile='C:/Windows/Fonts/msyh.ttc');page.insert_font(fontname='CN',fontbuffer=font.buffer)
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><rect width="100%" height="100%" fill="#f4f1e9"/>']
 boxes=[];checks=[]
 def rect(x,y,w,h,fill):
  page.draw_rect(fitz.Rect(x,y,x+w,y+h),color=(.7,.78,.77),fill=tuple(int(fill[i:i+2],16)/255 for i in (1,3,5)),width=1)
  svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="#b4c6c4"/>');boxes.append((x,y,w,h))
 def text(x,y,s,size=15,maxwidth=1000,color='#18343c'):
  lines=wrap(s,font,size,maxwidth)
  for i,line in enumerate(lines):
   yy=y+i*size*1.45
   page.insert_text((x,yy),line,fontname='CN',fontsize=size,color=tuple(int(color[j:j+2],16)/255 for j in (1,3,5)))
   svg.append(f'<text x="{x}" y="{yy}" font-size="{size}" font-family="Microsoft YaHei,SimSun,sans-serif" fill="{color}">{html.escape(line)}</text>')
   checks.append({'text':line,'x':x,'y':yy,'width':font.text_length(line,fontsize=size),'font_size':size})
  return len(lines)*size*1.45
 page.draw_rect(page.rect,fill=(.957,.945,.914),overlay=False)
 text(32,50,title,28,width-64)
 text(32,86,'尚未取得既有对照表正文；以下仅为结构性检索问题，不冒充核验过的法律命题。' if comparison else '目录来源：用户明确的 15 主题；六大模块及二三级法律命题规格待导入。候选索引不是已核验法律规则。',15,width-64)
 def line(points):
  shape=page.new_shape()
  for a,b in zip(points,points[1:]):shape.draw_line(fitz.Point(*a),fitz.Point(*b))
  shape.finish(color=(.46,.63,.64),width=2);shape.commit()
  svg.append('<polyline fill="none" stroke="#75a1a3" stroke-width="2" points="'+' '.join(f'{x},{y}' for x,y in points)+'"/>')
 if comparison:
  for i,t in enumerate(topics):
   x=32+(i%2)*574;y=130+(i//2)*220;rect(x,y,552,196,'#ffffff')
   text(x+16,y+35,t['id']+' '+t['name_zh'],20,520)
   h=text(x+16,y+73,t['name_en'],15,520)
   text(x+16,y+100+h,t['question'],16,520)
 elif allmap:
  for i in range(6):
   x=32+i*390;rect(x,112,370,76,'#e3eeeb');text(x+14,143,f'M{i+1:02} 六大模块规格待导入',18,342)
  rect(32,720,420,205,'#e3eeeb');text(54,765,'15 主题检索导航',26,372);text(54,813,'按明确目录建立；未绑定缺失的六大模块规格。',19,372)
  line([(452,820),(510,820)]);line([(510,270),(510,1530)])
  for i,t in enumerate(topics):
   x=560;y=230+i*90;line([(510,y+40),(560,y+40)]);rect(x,y,1790,80,'#ffffff')
   text(x+20,y+29,t['id']+' '+t['name_zh']+' / '+t['name_en'],22,1745)
   text(x+20,y+61,t['question'],19,1745)
 else:
  t=topics[0];rect(32,332,410,205,'#e3eeeb');text(52,370,t['name_zh'],23,368);text(52,405,t['name_en'],15,368);text(52,465,t['question'],17,368)
  branches=['老师课件：老师如何讲解此问题？','指定阅读：阅读如何讨论此问题？','法律条文：原始条文在哪里？','重点判例：判决事实及推理在哪里？','课堂录音：老师及课堂讨论如何表述？','学生展示：学生如何讨论此问题？','复习笔记：已有中英笔记如何定位？']
  line([(442,434),(475,434)]);line([(475,162),(475,738)])
  for i,s in enumerate(branches):
   x=510;y=122+i*96;line([(475,y+40),(510,y+40)]);rect(x,y,648,80,'#ffffff');text(x+16,y+30,s,18,616);text(x+16,y+62,'资料检索分支；既有法律知识点规格待导入。',13,616)
 svg.append('</svg>')
 (out/(title+'.svg')).write_text(''.join(svg),encoding='utf-8')
 doc.subset_fonts();doc.save(out/(title+'.pdf'),garbage=4,deflate=True)
 assert all(c['x']>=0 and c['y']<height and c['x']+c['width']<width for c in checks)
 return {'file':str((out/(title+'.pdf')).name),'width':width,'height':height,'text_lines':len(checks),'bounds_check':'pass','node_boxes':len(boxes)}

def render_all(data,out,dirs):
 dashboard(data,out,dirs);map_html(data,out,dirs)
 layouts=[vector_map(out,'全课程知识脑图_Knowledge Map',data['topics'],True)]
 for t in data['topics']:
  map_html(data,out,dirs,t);layouts.append(vector_map(out/t['directory'],'子脑图_Topic Map',[t]))
 # A comparison sheet that asks distinctions, without inventing absent supplied legal propositions.
 distinctions=[('D1','仲裁地与开庭地点','Seat / hearing venue','分别查明法律上的仲裁地和实际开庭地点，并核对课程原文。'),('D2','协议准据法与实体准据法','Arbitration agreement law / substantive law','分别填写来源、选择条款及对应法律问题。'),('D3','扣船与临时措施','Ship arrest / interim measures','分别核对请求、程序、主管机关及适用条件。'),('D4','撤销与拒绝执行','Setting aside / refusal of enforcement','分别核对审查法院、程序阶段及法定依据。'),('D5','机构管理费与仲裁员费','Administration / tribunal fees','分别核对收费版本、币种及计费方式。'),('D6','生效规则与草案/改革建议','In-force rules / draft or reform proposal','先核对文件身份和适用日期，不能把建议写成生效法律。')]
 ts=[{'id':i,'name_zh':cn,'name_en':en,'question':q} for i,cn,en,q in distinctions]
 vector_map(out/dirs['14'],'易混法律概念对照_Key Distinctions',ts,True)
 (out/'版面验证_Layout Checks.json').write_text(json.dumps(layouts,ensure_ascii=False,indent=2),encoding='utf-8')
