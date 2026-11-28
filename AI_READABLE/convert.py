"""Read-only source conversion. All writes are confined to AI_READABLE.

Run: python -B AI_READABLE/convert.py
Dependency: PyMuPDF==2.1 in AI_READABLE/_work/deps; openpyxl.
No source files or archive members are extracted to disk.
"""
from __future__ import annotations
import collections, hashlib, io, itertools, json, os, re, subprocess, sys, zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import quote
from xml.etree import ElementTree as ET

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
sys.path.insert(0, str(OUT / '_work/deps'))
import pymupdf as fitz
import openpyxl

NS = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
SUPPORTED = {'.pdf','.docx','.pptx','.xlsx','.txt','.md'}
GROUPS = [f'LEC{i:02}' for i in range(1,12)] + ['作业','幻灯片合集','笔记','考试','其他']
CATEGORIES = ['Slides','Reading','Cases','Transcripts','Presentations','Notes','Other']
STUDENT_NAMES = []  # Loaded in memory only from the student allocation workbook.

def save(path, text):
    target = (OUT / path).resolve()
    assert target.is_relative_to(OUT) and target != OUT
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding='utf-8', newline='\n')

def sha(data): return hashlib.sha256(data).hexdigest()
def xml(z, path): return ET.fromstring(z.read(path))
def local(e): return e.tag.rsplit('}',1)[-1]
def cell(v): return str(v if v is not None else '').replace('|','\\|').replace('\n','<br>')
def table(rows):
    if not rows: return ''
    n = max(map(len, rows))
    padded = [r + ['']*(n-len(r)) for r in rows]
    return '\n'.join(['| '+' | '.join(cell(x) for x in padded[0])+' |',
                     '| '+' | '.join(['---']*n)+' |'] +
                    ['| '+' | '.join(cell(x) for x in r)+' |' for r in padded[1:]])
def texts(e, kind): return [t.text or '' for t in e.findall('.//'+kind,NS)]
def rels(z, path):
    if path not in z.namelist(): return {}
    return {e.attrib['Id']:e.attrib.get('Target','') for e in xml(z,path)}
def resolve(base, target):
    import posixpath
    return posixpath.normpath(posixpath.join(base, target)).lstrip('/')

def docx(data):
    z = zipfile.ZipFile(io.BytesIO(data)); issues=[]; chunks=[]; units=[]; expected=[]
    counters=collections.defaultdict(int)
    styles={}
    if 'word/styles.xml' in z.namelist():
        for style in xml(z,'word/styles.xml').findall('w:style',NS):
            name=style.find('w:name',NS)
            if name is not None: styles[style.get('{'+NS['w']+'}styleId')]=name.get('{'+NS['w']+'}val','')
    nums={}; abstracts={}
    if 'word/numbering.xml' in z.namelist():
        nr=xml(z,'word/numbering.xml')
        for abstract in nr.findall('w:abstractNum',NS):
            aid=abstract.get('{'+NS['w']+'}abstractNumId')
            for lvl in abstract.findall('w:lvl',NS):
                def val(tag,default):
                    e=lvl.find('w:'+tag,NS)
                    return e.get('{'+NS['w']+'}val',default) if e is not None else default
                abstracts[aid,lvl.get('{'+NS['w']+'}ilvl')]=(val('numFmt','decimal'),val('lvlText','%1.'),int(val('start','1')))
        for n in nr.findall('w:num',NS):
            a=n.find('w:abstractNumId',NS)
            if a is not None: nums[n.get('{'+NS['w']+'}numId')]=a.get('{'+NS['w']+'}val')
    def para(e):
        s=''
        for t in e.iter():
            k=local(t)
            if k in ('t','delText'): s+=t.text or ''
            elif k=='tab': s+='\t'
            elif k in ('br','cr'): s+='\n'
            elif k in ('footnoteReference','endnoteReference'):
                s+=f" [{k}:{t.get('{'+NS['w']+'}id','?')}] "
            elif k=='sym':
                s+=f" [symbol {t.attrib}] "
        st=e.find('w:pPr/w:pStyle',NS)
        if st is not None:
            sid=st.get('{'+NS['w']+'}val','')
            m=re.search(r'(?:Heading|标题)\s*(\d)',styles.get(sid,sid),re.I)
            if m: s='#'*min(int(m[1])+2,6)+' '+s
        np=e.find('w:pPr/w:numPr',NS)
        if np is not None:
            ni=np.find('w:numId',NS); il=np.find('w:ilvl',NS)
            nid=ni.get('{'+NS['w']+'}val') if ni is not None else '?'
            level=il.get('{'+NS['w']+'}val','0') if il is not None else '0'
            fmt,pattern,start=abstracts.get((nums.get(nid),level),('unknown','',1))
            key=(nid,level); counters[key]+=1
            marker=pattern
            for lev in range(9): marker=marker.replace('%'+str(lev+1),str(counters.get((nid,str(lev)),0)+start-1))
            s=f"[编号 numId={nid}, level={level}, format={fmt}, label={marker}] "+s
            if fmt not in ('decimal','bullet'): issues.append('自动编号保留编号定义及序号；字母/罗马数字等显示形式需对照原文')
        return s
    def walk(e):
        if local(e)=='p': return para(e)
        if local(e)=='tbl':
            rows=[]
            for tr in e.findall('w:tr',NS):
                row=[]
                for tc in tr.findall('w:tc',NS):
                    value='\n'.join(walk(x) for x in tc if local(x)!='tcPr')
                    pr=tc.find('w:tcPr',NS)
                    if pr is not None and any(local(x) in ('vMerge','gridSpan') for x in pr):
                        value='[合并单元格 '+ET.tostring(pr,encoding='unicode')+'] '+value
                    row.append(value)
                rows.append(row)
            return table(rows)
        return '\n\n'.join(walk(x) for x in e)
    parts=['word/document.xml']+sorted(n for n in z.namelist() if re.match(r'word/(footnotes|endnotes|comments|header\d+|footer\d+)\.xml$',n))
    for part in parts:
        e=xml(z,part); expected += texts(e,'w:t')+texts(e,'w:delText')
        if part.endswith('document.xml'): content=walk(e.find('w:body',NS))
        else:
            content='\n\n'.join((f"[原始条目 ID={x.get('{'+NS['w']+'}id','')}]\n"+walk(x)) for x in e)
        chunks += [f'## OOXML 部件：{part}',content]
        if e.findall('.//w:drawing',NS) or e.findall('.//w:pict',NS): issues.append(part+'：图片/图形信息未完整提取，需查看原文件')
        if e.findall('.//w:altChunk',NS): issues.append(part+'：存在外部嵌入内容，未完整提取')
        if any(local(x) in ('ins','del') for x in e.iter()): issues.append(part+'：包含修订；新增/删除文字均保留，最终显示版本需核对')
        for tx in e.findall('.//w:txbxContent',NS):
            # Text boxes nested in a paragraph need a block representation as well.
            chunks += ['### 文本框（原始位置附录）',walk(tx)]
        for math in e.iter():
            if local(math) in ('oMathPara','oMath'):
                issues.append(part+'：数学公式结构未完全转换')
    body='\n\n'.join(chunks)
    if 'word/numbering.xml' in z.namelist():
        body+='\n\n## 原始自动编号定义（含编号覆盖设置）\n\n```xml\n'+z.read('word/numbering.xml').decode('utf-8-sig')+'\n```'
    units=[{'part':p,'text_nodes':len(texts(xml(z,p),'w:t'))} for p in parts]
    # Verify every text run, including long case reasoning, appears in rendered text.
    missing=[s for s in expected if s.strip() and s.replace('|','\\|').replace('\n','<br>') not in body and s not in body]
    if missing: issues.append(f'逐文本节点核验：{len(missing)} 段未能在输出中精确定位')
    pages=None
    if 'docProps/app.xml' in z.namelist():
        for e in xml(z,'docProps/app.xml').iter():
            if local(e)=='Pages' and e.text and e.text.isdigit(): pages=int(e.text)
    return body,pages,issues,{'kind':'docx','parts':units,'text_nodes':len(expected),'missing_text_nodes':len(missing),'page_count_source':'OOXML 缓存属性；DOCX 页数依赖排版，可能过时'}

def pptx(data):
    z=zipfile.ZipFile(io.BytesIO(data)); issues=[]; chunks=[]; units=[]; expected=[]
    pr=xml(z,'ppt/presentation.xml'); rr=rels(z,'ppt/_rels/presentation.xml.rels')
    slides=[resolve('ppt',rr[x.get('{'+NS['r']+'}id')]) for x in pr.findall('p:sldIdLst/p:sldId',NS)]
    for i,part in enumerate(slides,1):
        e=xml(z,part); ts=texts(e,'a:t'); expected+=ts
        chunks.append(f'## Slide {i}')
        for shape in e.findall('.//p:spTree/*',NS):
            if shape.findall('.//a:tbl',NS):
                for tb in shape.findall('.//a:tbl',NS):
                    chunks.append(table([['\n'.join(texts(c,'a:t')) for c in row.findall('a:tc',NS)] for row in tb.findall('a:tr',NS)]))
            else:
                chunks.append('\n\n'.join(''.join(texts(p,'a:t')) for p in shape.findall('.//a:p',NS)))
            if shape.findall('.//p:pic',NS) or local(shape)=='pic':
                chunks.append('[未提取：本页含图片，图片内文字及视觉信息需查看原幻灯片]')
                issues.append(f'Slide {i}：图片未作 OCR/视觉转录')
        relations=rels(z,str(PurePosixPath(part).parent/'_rels'/(PurePosixPath(part).name+'.rels')))
        nc=0
        for target in relations.values():
            path=resolve(str(PurePosixPath(part).parent),target)
            if 'notesSlides/notesSlide' in path and path.endswith('.xml'):
                ne=xml(z,path); nt=texts(ne,'a:t'); expected+=nt; nc=len(nt)
                chunks += ['### Speaker Notes（含原备注占位符）','\n\n'.join(''.join(texts(p,'a:t')) for p in ne.findall('.//a:p',NS))]
            elif any(x in path for x in ('/charts/','/diagrams/')) and path.endswith('.xml') and path in z.namelist():
                ce=xml(z,path)
                chunks += ['### 图表/SmartArt 底层数据：'+path,'\n'.join(x.text for x in ce.iter() if local(x) in ('t','v') and x.text)]
                issues.append(f'Slide {i}：图表/SmartArt 已提取底层数据，视觉关系需对照原稿')
        units.append({'slide':i,'text_nodes':len(ts),'note_nodes':nc})
    body='\n\n'.join(chunks)
    missing=[s for s in expected if s.strip() and s not in body and cell(s) not in body]
    if missing: issues.append(f'{len(missing)} 个文本节点未定位')
    if any('/embeddings/' in p for p in z.namelist()): issues.append('存在嵌入对象，未完整转换对象内部内容')
    return body,len(slides),issues,{'kind':'pptx','units':units,'text_nodes':len(expected),'missing_text_nodes':len(missing)}

def pdf(data):
    d=fitz.open(stream=data,filetype='pdf'); chunks=[]; issues=[]; units=[]
    for i,p in enumerate(d,1):
        s=p.get_text('text',sort=True)
        images=p.get_images(full=True); drawings=p.get_drawings()
        label=p.get_label()
        chunks += [f'## Page {i}'+(f'（PDF 页标签：{label}）' if label else ''),s]
        if images:
            msg=f'Page {i}：{len(images)} 个栅格图像对象，视觉信息/图中文字未完整转录'
            issues.append(msg); chunks.append('[未提取：'+msg+']')
        if len(s.strip())<40:
            msg=f'Page {i}：文字稀少或疑似扫描页；未安装 OCR 引擎，需人工 OCR 并核验'
            issues.append(msg); chunks.append('[待 OCR：'+msg+']')
        if '\ufffd' in s: issues.append(f'Page {i}：存在 Unicode 替代字符，需核对字体映射')
        # Preserve the linear extraction AND supplementary tables; never discard original text.
        tc=0
        try:
            tabs=p.find_tables(use_layout=False).tables
            for j,t in enumerate(tabs,1):
                chunks += [f'### Page {i} 表格 {j}（结构化补充；正文文字仍完整保留）',table(t.extract())]
            tc=len(tabs)
        except Exception as ex: issues.append(f'Page {i}：表格结构检测失败 {type(ex).__name__}')
        if drawings:
            issues.append(f'Page {i}：存在 {len(drawings)} 个矢量绘图对象，图表/连线/版面语义需人工核验')
        units.append({'page':i,'characters':len(s),'images':len(images),'drawings':len(drawings),'tables':tc,'scan_candidate':len(s.strip())<40})
    if d.embfile_count(): issues.append('PDF 含嵌入附件，未转换附件内容')
    return '\n\n'.join(chunks),len(d),issues,{'kind':'pdf','units':units,'page_labels':d.get_page_labels(),'verification':'逐页提取；原始物理页码；表格补充不替换正文。标题/脚注保留在线性文字，版面与阅读顺序仍需人工核验。'}

def xlsx(data):
    a=openpyxl.load_workbook(io.BytesIO(data),data_only=False)
    b=openpyxl.load_workbook(io.BytesIO(data),data_only=True)
    chunks=[]; units=[]; issues=[]
    for ws in a:
        chunks += [f'## 工作表：{ws.title}',f'可见性：{ws.sheet_state}；合并区域：{list(map(str,ws.merged_cells.ranges))}']
        rows=[['行号']+[openpyxl.utils.get_column_letter(c) for c in range(1,ws.max_column+1)]]
        count=0
        for row in ws:
            vals=[]
            for c in row:
                v=c.value
                if c.data_type=='f': v=f'公式：{v}；缓存计算结果：{b[ws.title][c.coordinate].value!r}'
                if c.comment: v=str(v or '')+'\n[批注] '+c.comment.text
                vals.append(v); count+=c.value is not None
            rows.append([row[0].row]+vals)
        chunks.append(table(rows)); units.append({'sheet':ws.title,'rows':ws.max_row,'columns':ws.max_column,'nonempty_cells':count})
        if ws._images or ws._charts: issues.append(ws.title+'：图片/图表未完整转换')
    return '\n\n'.join(chunks),None,issues,{'kind':'xlsx','units':units}

def classify(path):
    m=re.search(r'(?:^|/)lec(\d+)(?:/|$)',path,re.I)
    group=f'LEC{int(m[1]):02}' if m else next((x for x in GROUPS[11:] if x in path),'其他')
    low=path.lower()
    cat='Other'
    if re.search(r'转写|转录|录音|transcript|同步',low): cat='Transcripts'
    elif re.search(r'case|案例|court of appeal',low): cat='Cases'
    elif re.search(r'present|group|evaluation|小组|口述稿|我的部分',low) or low.endswith('.pptx'): cat='Presentations'
    elif re.search(r'slide|幻灯|ppt',low): cat='Slides'
    elif re.search(r'reading|article|clanchy|clancy|mayer|reyes|rules',low): cat='Reading'
    elif re.search(r'note|笔记|复习|翻译|中英',low) or low.endswith('.docx'): cat='Notes'
    return group,cat

def privacy(path,body):
    reasons=[]; low=path.lower()
    normalized=' '.join(body.casefold().split())
    if any(name in normalized for name in STUDENT_NAMES): reasons.append('正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核')
    if low.endswith('.pptx') and re.search(r'\bgroup\s*\d+\b',body,re.I): reasons.append('幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核')
    if re.search(r'exam|考试|cover page|student_group_allocation',low): reasons.append('考试内容或学生身份/分组信息；须隐私及使用权限审核')
    if re.search(r'\b(?:student\s*(?:id|number|no\.?|name)|university\s*(?:id|number))\b|学号|学生姓名',body,re.I): reasons.append('正文出现学生身份字段')
    if re.search(r'\b(?:303|203)\d{7}\b',body): reasons.append('正文出现疑似学生编号')
    if re.search(r'[\w.+-]+@(?:connect\.hku\.hk|hku\.hk|gmail\.com|outlook\.com)',body,re.I): reasons.append('正文出现个人或校内邮箱地址')
    if re.search(r'all rights reserved|不得转载|未经.{0,12}(?:许可|授权)|not (?:be )?(?:distributed|reproduced)|personal use only|for (?:class|course|teaching|educational) use only|confidential|保密',body,re.I): reasons.append('正文存在版权、保密或用途限制提示；需人工判定适用范围')
    # Student-authored group submissions usually contain member names; do not publish
    # a second searchable copy before the requested privacy review.
    if re.search(r'group\s*\d|group_|team_|小组|其他组员|by sandra|作业|presentations?|evaluation',low): reasons.append('小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文')
    return sorted(set(reasons))

def skip_reason(path):
    parts=path.split('/'); suffix=PurePosixPath(path).suffix.lower()
    if any(x in parts for x in ['_build','_template_preview','__pycache__']): return '字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值'
    if suffix in ['.ttf','.otf','.pyc','.png','.jpg','.jpeg','.py','.ps1','.json']: return '辅助图像/字体/代码/构建数据；非独立课程文本'
    return ''

def main():
    baseline=json.loads((OUT/'SOURCE_BASELINE.json').read_text(encoding='utf-8'))
    refresh={}
    if '--refresh-generated' in sys.argv and (OUT/'INVENTORY.json').exists():
        refresh={r['output']:r['source'] for r in json.loads((OUT/'INVENTORY.json').read_text(encoding='utf-8')) if r.get('output') and not r.get('duplicate_of')}
    for item in baseline['files']:
        if 'student_group_allocation' in item['path'].lower():
            wb=openpyxl.load_workbook(io.BytesIO((ROOT/item['path']).read_bytes()),data_only=True)
            for ws in wb:
                if str(ws.cell(1,1).value).lower()=='student':
                    for row in ws.iter_rows(min_row=2):
                        value=row[0].value
                        if isinstance(value,str) and len(value.strip())>=4:
                            STUDENT_NAMES.append(' '.join(value.casefold().split()))
                            tokens=value.casefold().split()
                            if 1<len(tokens)<=4:
                                STUDENT_NAMES.extend(' '.join(parts) for parts in itertools.permutations(tokens))
    records=[]; entries=[]; containers=[]
    for item in baseline['files']:
        path=item['path']; data=(ROOT/path).read_bytes()
        assert sha(data)==item['sha256'], 'Source changed before conversion: '+path
        if PurePosixPath(path).suffix.lower()=='.zip':
            rec={'source':path,'type':'ZIP','sha256':sha(data),'size':len(data),'group':classify(path)[0],'category':'Transcripts','status':'容器已核验','reason':'逐成员读取并以 SHA-256 对比；不向原目录解压','pages':None,'output':None,'duplicate_of':None}
            records.append(rec); containers.append(rec)
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    bad=z.testzip()
                    if bad: raise ValueError('ZIP CRC check failed')
                    for info in z.infolist():
                        if info.is_dir(): continue
                        name=info.filename
                        if not info.flag_bits & 0x800:
                            try: name=name.encode('cp437').decode('gb18030')
                            except (UnicodeError,LookupError): pass
                        entries.append((path+'!/'+name,z.read(info),{'archive':path,'raw_member_name':info.filename,'crc32':info.CRC}))
            except Exception as ex: rec.update(status='失败',reason=type(ex).__name__+': '+str(ex))
        else: entries.append((path,data,{}))
    # Determine duplicates globally, favour original regular files over ZIP members.
    canonical={}
    entries.sort(key=lambda e:('!/' in e[0],e[0]))
    for path,data,extra in entries:
        group,cat=classify(path); suffix=PurePosixPath(path).suffix.lower(); digest=sha(data)
        rec={'source':path,'type':suffix.lstrip('.').upper() or '无后缀','sha256':digest,'size':len(data),'group':group,'category':cat,'pages':None,'status':'','output':None,'duplicate_of':None,**extra}
        records.append(rec)
        skip=skip_reason(path)
        if skip or suffix not in SUPPORTED:
            rec.update(status='跳过',reason=skip or '未支持/无课程文本价值的文件类型'); continue
        if digest in canonical:
            rec.update(status='重复',duplicate_of=canonical[digest]['source'],reason='文件字节 SHA-256 完全相同；沿用对应转换/审核记录'); continue
        canonical[digest]=rec
        try:
            if suffix in ['.md','.txt']:
                try: body=data.decode('utf-8-sig'); enc='UTF-8'
                except UnicodeDecodeError: body=data.decode('gb18030'); enc='GB18030'
                pages=None; issues=[]; audit={'kind':'text','characters':len(body),'encoding':enc}
            else: body,pages,issues,audit={'.pdf':pdf,'.docx':docx,'.pptx':pptx,'.xlsx':xlsx}[suffix](data)
            reasons=privacy(path,body)
            # Avoid accidental student name disclosure in recording speaker labels.
            if cat=='Transcripts' and re.search(r'同学[：:]|学生[：:]|\b(?:student|speaker)\s*\d*\s*:',body,re.I): reasons.append('课堂转写含学生/说话人标识，需确认个人信息及录音使用权限')
            rec.update(pages=pages,audit=audit,issues=sorted(set(issues)),review_reasons=reasons,extracted_characters=len(body))
            rec['status']='待审核' if reasons else ('部分转换' if issues else '完整转换')
            rec['reason']='；'.join(reasons or sorted(set(issues))) or '逐结构单元与文本节点检查通过'
            # Mirror the path after its category root, keeping all nested structure.
            pieces=path.replace('!/','/__ZIP__/').split('/')
            pos=next((i for i,x in enumerate(pieces) if re.fullmatch(r'lec\d+',x,re.I) or x in GROUPS[11:]),-1)
            tail=pieces[pos+1:] if pos>=0 else pieces
            rel=PurePosixPath(group,*tail).as_posix()+'.md'
            if (OUT/rel).exists() and refresh.get('AI_READABLE/'+rel)!=path:
                raise FileExistsError('Refuse to overwrite generated path: '+rel)
            rec['output']='AI_READABLE/'+rel
            missing='；'.join(sorted(set(issues))) or '未检测到文字提取缺口（不等同于人工校对完成）'
            metadata=f'# {PurePosixPath(path).name}\n\n- 原始文件名称：`{PurePosixPath(path).name}`\n- 原始完整相对路径：`{path}`\n- 所属课程节次/类别：{group} / {cat}\n- 文件格式：{rec["type"]}\n- 原始页数/幻灯片数量：{pages if pages is not None else "不适用或无法可靠确定"}\n- SHA-256：`{digest}`\n- 转换状态：**{rec["status"]}**\n- 未能提取的内容：{missing}\n\n'
            if reasons:
                # No sensitive text, matched excerpts, names, or extracted content are persisted.
                content='> 待隐私及版权审核。此文件仅为定位记录，不含原文提取结果。\n\n审核原因：'+'；'.join(reasons)+'\n'
                rec.pop('extracted_characters',None)
            else: content='---\n\n'+body
            save(rel,metadata+content+'\n')
        except Exception as ex:
            rec.update(status='失败',reason=type(ex).__name__+': '+str(ex))
        print(json.dumps({'source':path,'status':rec['status'],'pages':rec.get('pages')},ensure_ascii=True),flush=True)
    lookup={r['source']:r for r in records}
    for r in records:
        if r['duplicate_of']:
            c=lookup[r['duplicate_of']]; r.update(output=c['output'],pages=c['pages'],canonical_status=c['status'])
    for c in containers:
        members=[r for r in records if r.get('archive')==c['source']]
        c['members']=len(members)
    save('INVENTORY.json',json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    def row(r,from_dir=''):
        out=r['output']
        if out:
            dest=os.path.relpath(ROOT/out,OUT/from_dir).replace('\\','/')
            link='[读取 Markdown]('+quote(dest,safe='/')+')'
        else: link='—'
        return [r['source'],link,r['type'],r['category'],r['pages'] if r['pages'] is not None else '—',r['status']+(' → '+r.get('canonical_status','') if r['duplicate_of'] else ''),r['duplicate_of'] or '—']
    header=['原始文件完整路径（ZIP !/ 表示成员）','Markdown','类型','类别','页数/幻灯片','状态','完全重复对应原始路径']
    intro='# LLAW6328 原文总索引\n\n所有路径相对仓库根目录。仅原文提取与格式转换；未作总结、翻译、法律观点纠正。待审核条目仅提供元数据，不含正文；重复条目沿用完全相同字节文件的转换状态。PDF 为物理页码；DOCX 页数为缓存值，可能过时。\n\n[转换报告](CONVERSION_REPORT.md) · [逐文件核验数据](INVENTORY.json)\n\n'
    for g in GROUPS:
        subset=[r for r in records if r['group']==g]
        intro+=f'## [{g}]({quote(g)}/INDEX.md)\n\n'+table([header]+[row(r) for r in subset])+'\n\n'
        index=f'# {g} 原文索引\n\n[返回总索引](../MASTER_INDEX.md)\n\n'
        for cat in CATEGORIES:
            rs=[r for r in subset if r['category']==cat]
            index+=f'## {cat}\n\n'+(table([header]+[row(r,g) for r in rs]) if rs else '无对应原始资料。')+'\n\n'
        save(g+'/INDEX.md',index)
    save('MASTER_INDEX.md',intro)
    counts=collections.Counter(r['status'] for r in records)
    report='# 转换报告\n\n日期：2026-11-28（Asia/Shanghai）。目标仓库：l1224156595/LLAW6328。\n\n'
    report+=f'- 原始仓库文件：{len(baseline["files"])}（不含 .git 和 AI_READABLE）\n- ZIP 成员文件：{sum("archive" in r for r in records)}（额外单列，不重复计入原始仓库文件）\n- 应转换文件：{sum(r["type"].lower() in {x[1:] for x in SUPPORTED} and r["status"]!="跳过" for r in records)}（包含重复及待审核，含 ZIP 成员）\n'
    for status in ['完整转换','部分转换','失败','待审核','重复','跳过','容器已核验']: report+=f'- {status}：{counts[status]}\n'
    report+='\n## 提取与核验方法\n\n递归扫描原始文件并在内存中读取 ZIP 每个成员，核对 CRC32；SHA-256 完全相同时才判为重复。所有原始文件转换前后均以基线 SHA-256 核验。逐文件诊断见 INVENTORY.json，含逐页/逐幻灯片/工作表及 DOCX 文本节点检查。所有文本以 UTF-8 写出。\n\nPDF 保留逐页完整文本，并额外提取表格，不以表格替换正文。脚注与标题文字保留，但复杂版面、阅读顺序、图形语义仍需人工核对；含图像或矢量绘图一律保守标为部分转换。检测扫描候选页并明确标记；当前无 OCR 引擎，未伪称 OCR 完成。DOCX 按 XML 顺序保留正文、编号信息、表格、脚注、尾注、页眉页脚、批注和修订文字；不依据文件扩展名判成功。PPTX 按 presentation.xml 的顺序遍历幻灯片及备注关系，包括隐藏幻灯片；表格与图表底层数据保留，图片/图形另标缺口。XLSX 逐表输出行列坐标、公式和缓存值，缓存缺失不等同于计算结果为零。已有 Markdown/TXT 保留正文，不改写。\n\n## 隐私及版权审核\n\n公开仓库中不保存待审核文件的正文；仅保留定位元数据与审核原因。检查学生字段、疑似学号、邮箱、考试文件及版权/保密限制；小组和作业资料保守待审核。限制词可能来自案例或引文，属于候选审核而非法律结论。未使用姓名识别模型；未触发规则不代表已取得版权许可，发布前仍需材料权利人确认。\n\n## 每个未完整转换文件及原因\n\n'
    report+=table([['原始路径','状态','原因']]+[[r['source'],r['status'],r['reason']] for r in records if r['status']!='完整转换'])
    report+='\n\n## 需要人工处理\n\n1. 审核待审核材料的学生信息、录音及受限文本使用许可，获准后再释放完整原文。\n2. 对图像、矢量图及 SmartArt、复杂表格和数学公式逐页核对；需要 OCR 的页必须 OCR 后对照原图，保留误差说明。\n3. DOCX 页数取自文档缓存，不保证与特定 Word 环境排版一致；复杂编号和合并单元格需对照原文。\n4. 自动核验检查结构覆盖及文本节点，不能替代全部页面的人工视觉校对；“完整转换”表示自动检查范围内无已知缺口。\n\n## 最终 Git 与源文件保护检查\n\n见 [FINAL_VERIFICATION.json](FINAL_VERIFICATION.json)，记录源文件哈希、增加/修改/删除/重命名检查和 Markdown 链接检查。分支 ai-readable-conversion，仅提交 AI_READABLE 路径；不修改仓库可见性或权限、不修改原 README。\n'
    save('CONVERSION_REPORT.md',report)
    print(json.dumps(dict(counts),ensure_ascii=True))

if __name__=='__main__': main()
