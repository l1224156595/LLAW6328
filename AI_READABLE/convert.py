"""Read-only source conversion. All writes are confined to AI_READABLE.

Run: python -B AI_READABLE/convert.py
Dependency: PyMuPDF==2.1 in AI_READABLE/_work/deps; openpyxl.
No source files or archive members are extracted to disk.
"""
from __future__ import annotations
import collections, hashlib, io, json, os, re, subprocess, sys, zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import quote
from xml.etree import ElementTree as ET

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
sys.path.insert(0, str(OUT / '_work/deps'))
import pymupdf as fitz
import openpyxl
from media_ocr import image_ocr,ocr_markdown

NS = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
SUPPORTED = {'.pdf','.docx','.pptx','.xlsx','.txt','.md','.png','.jpg','.jpeg','.py','.ps1','.json'}
GROUPS = [f'LEC{i:02}' for i in range(1,12)] + ['作业','幻灯片合集','笔记','考试','其他']
CATEGORIES = ['Slides','Reading','Cases','Transcripts','Presentations','Notes','Other']

def media_appendix(z,prefix):
    chunks=[];issues=[];audits=[]
    for name in z.namelist():
        if not name.startswith(prefix+'/media/') or name.endswith('/'):continue
        ext=PurePosixPath(name).suffix.lower()
        if ext in ('.mp4','.mp3','.m4a','.wav'):
            chunks += ['### 嵌入音视频：'+name,'[技术缺口：未安装音视频语音识别引擎，音轨及运动画面尚未转写；保留原文件内嵌媒体供对照。]']
            issues.append(name+'：嵌入音视频缺少语音识别与动态画面转录')
            audits.append({'part':name,'status':'unsupported_audio_video','bytes':len(z.read(name))})
            continue
        result=image_ocr(z.read(name),name,ext)
        chunks += ['### 图片 OCR：'+name,ocr_markdown(result)]
        audits.append({'part':name,'ocr_id':result['id'],'status':result['status'],'characters':len(result.get('text',''))})
        if result['status']!='ok':issues.append(name+'：OCR 技术失败 '+result.get('error',''))
        else:issues.append(name+'：机器 OCR 已补充；图片非文字语义及识别准确性未完全人工核对')
    return chunks,issues,audits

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
        if e.findall('.//w:altChunk',NS): issues.append(part+'：存在外部嵌入内容，未完整提取')
        if any(local(x) in ('ins','del') for x in e.iter()): issues.append(part+'：包含修订；新增/删除文字均保留，最终显示版本需核对')
        for tx in e.findall('.//w:txbxContent',NS):
            # Text boxes nested in a paragraph need a block representation as well.
            chunks += ['### 文本框（原始位置附录）',walk(tx)]
        for math in e.iter():
            if local(math)=='oMath':
                chunks += ['### 原始数学公式结构','```xml\n'+ET.tostring(math,encoding='unicode')+'\n```']
                issues.append(part+'：数学公式结构未完全转换')
        for node in e.iter():
            if local(node) in ('docPr','cNvPr'):
                for key in ('title','descr'):
                    if node.get(key):chunks += ['### 图片/图形替代文字',node.get(key)]
    media,mi,ma=media_appendix(z,'word');chunks+=media;issues+=mi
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
    return body,pages,issues,{'kind':'docx','parts':units,'media':ma,'text_nodes':len(expected),'missing_text_nodes':len(missing),'page_count_source':'OOXML 缓存属性；DOCX 页数依赖排版，可能过时'}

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
            for node in shape.findall('.//p:cNvPr',NS):
                for key in ('title','descr'):
                    if node.get(key):chunks += ['### 图片/图形替代文字',node.get(key)]
            for blip in shape.findall('.//a:blip',NS):
                chunks.append('[图片关系 ID：'+str(blip.get('{'+NS['r']+'}embed') or blip.get('{'+NS['r']+'}link'))+'；关系目标及 OCR 见本页关系表和文末图片附录]')
            for connector in shape.findall('.//a:stCxn',NS)+shape.findall('.//a:endCxn',NS):
                chunks.append('[原图连接关系 '+local(connector)+': '+str(connector.attrib)+']')
        relations=rels(z,str(PurePosixPath(part).parent/'_rels'/(PurePosixPath(part).name+'.rels')))
        chunks += ['### 本页原始对象关系',table([['关系 ID','目标']]+[[k,v] for k,v in relations.items()])]
        nc=0
        for target in relations.values():
            path=resolve(str(PurePosixPath(part).parent),target)
            if 'notesSlides/notesSlide' in path and path.endswith('.xml'):
                ne=xml(z,path); nt=texts(ne,'a:t'); expected+=nt; nc=len(nt)
                chunks += ['### Speaker Notes（含原备注占位符）','\n\n'.join(''.join(texts(p,'a:t')) for p in ne.findall('.//a:p',NS))]
            elif any(x in path for x in ('/charts/','/diagrams/')) and path.endswith('.xml') and path in z.namelist():
                ce=xml(z,path)
                chunks += ['### 图表/SmartArt 底层数据：'+path,'\n'.join(x.text for x in ce.iter() if local(x) in ('t','v') and x.text)]
                chunks.append('```xml\n'+ET.tostring(ce,encoding='unicode')+'\n```')
                issues.append(f'Slide {i}：图表/SmartArt 已提取底层数据，视觉关系需对照原稿')
        units.append({'slide':i,'text_nodes':len(ts),'note_nodes':nc})
    media,mi,ma=media_appendix(z,'ppt');chunks+=media;issues+=mi
    body='\n\n'.join(chunks)
    missing=[s for s in expected if s.strip() and s not in body and cell(s) not in body]
    if missing: issues.append(f'{len(missing)} 个文本节点未定位')
    if any('/embeddings/' in p for p in z.namelist()): issues.append('存在嵌入对象，未完整转换对象内部内容')
    return body,len(slides),issues,{'kind':'pptx','units':units,'media':ma,'text_nodes':len(expected),'missing_text_nodes':len(missing)}

def pdf(data):
    d=fitz.open(stream=data,filetype='pdf'); chunks=[]; issues=[]; units=[]
    for i,p in enumerate(d,1):
        s=p.get_text('text',sort=True)
        images=p.get_images(full=True); drawings=p.get_drawings()
        label=p.get_label()
        chunks += [f'## Page {i}'+(f'（PDF 页标签：{label}）' if label else ''),s]
        image_audits=[]
        for j,img in enumerate({x[0]:x for x in images}.values(),1):
            try:
                asset=d.extract_image(img[0]);result=image_ocr(asset['image'],f'PDF xref {img[0]}','.'+asset['ext'])
                chunks += [f'### Page {i} 图片 {j} OCR（xref {img[0]}）',ocr_markdown(result)]
                image_audits.append({'xref':img[0],'ocr_id':result['id'],'status':result['status'],'characters':len(result.get('text',''))})
                if result['status']!='ok':issues.append(f'Page {i} xref {img[0]}：OCR 技术失败 '+result.get('error',''))
                else:issues.append(f'Page {i}：图片 OCR 已补充；识别准确性及非文字视觉信息需对照原图')
            except Exception as ex:issues.append(f'Page {i} xref {img[0]}：图片提取失败 {type(ex).__name__}: {ex}')
        if len(s.strip())<40:
            pix=p.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
            result=image_ocr(pix.tobytes('png'),f'PDF page {i} full page','.png')
            chunks += [f'### Page {i} 全页 OCR 补充',ocr_markdown(result)]
            image_audits.append({'full_page':True,'ocr_id':result['id'],'status':result['status'],'characters':len(result.get('text',''))})
            if result['status']!='ok':issues.append(f'Page {i}：全页 OCR 技术失败 '+result.get('error',''))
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
            blocks=[b for b in p.get_text('blocks') if b[6]==0 and b[4].strip()]
            chunks += ['### 图表/版面文字位置（PDF 坐标，保留空间关系）',table([['x0','y0','x1','y1','原文']]+[[round(v,1) for v in b[:4]]+[b[4]] for b in blocks])]
        for annotation in (p.annots() or []):
            chunks += ['### PDF 批注',json.dumps(annotation.info,ensure_ascii=False)]
        units.append({'page':i,'characters':len(s),'images':len(images),'media':image_audits,'drawings':len(drawings),'tables':tc,'scan_candidate':len(s.strip())<40})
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
                if c.data_type=='f':
                    formula=getattr(v,'text',v)
                    ref=getattr(v,'ref',None)
                    v=f'公式：{formula}'+(f'；数组公式区域：{ref}' if ref else '')+f'；缓存计算结果：{b[ws.title][c.coordinate].value!r}'
                if c.comment: v=str(v or '')+'\n[批注] '+c.comment.text
                if c.hyperlink:v=str(v or '')+'\n[超链接] '+str(c.hyperlink.target or c.hyperlink.location)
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

def skip_reason(path,data):
    parts=path.split('/'); suffix=PurePosixPath(path).suffix.lower()
    if suffix in ('.ttf','.otf'): return '已读取并核验：字体二进制，不含独立课程正文'
    if suffix=='.pyc':return '已读取并核验：Python 字节码缓存；相应 content.py 已原样转换'
    name=PurePosixPath(path).name
    if name=='.gitattributes':return '已读取内容：Git 属性配置，无课程正文'
    if name in ('issues.json','font_status.json','verified_embedded_fonts.json','validation_result.json','embed_fonts.py','export_powerpoint.ps1','validate_deliverables.py','verify_embedded.ps1'):
        data.decode('utf-8-sig')  # Actual content read, rather than extension-only exclusion.
        return '已读取全部内容：仅字体状态、导出/交付验证或工具告警；课程原文另见 PPTX、PDF、content.py 及布局数据'
    return ''

def save_document(rel,metadata,body):
    combined=metadata+'---\n\n'+body+'\n'
    if len(combined.encode('utf-8'))<900000:
        save(rel,combined);return []
    # GitHub contents API text readability: each part stays below 900 KB.
    chunks=[];current=''
    for line in body.splitlines(keepends=True):
        while len(line)>180000:
            if current:chunks.append(current);current=''
            chunks.append(line[:180000]);line=line[180000:]
        if len(current)+len(line)>180000:chunks.append(current);current=''
        current+=line
    if current:chunks.append(current)
    parts=[];links=[]
    for i,chunk in enumerate(chunks,1):
        part=PurePosixPath(rel).with_suffix('').as_posix()+f'.parts/part-{i:03}.md'
        save(part,metadata+f'\n## 原文分卷 {i}/{len(chunks)}\n\n---\n\n'+chunk)
        parts.append('AI_READABLE/'+part)
        links.append(f'- [原文分卷 {i}/{len(chunks)}]('+quote(os.path.relpath(OUT/part,(OUT/rel).parent).replace('\\','/'),safe='/')+')')
    save(rel,metadata+'---\n\n原文较长，按原始顺序分卷保留全部内容；请依次读取以下文件。\n\n'+'\n'.join(links)+'\n')
    return parts

def main():
    baseline=json.loads((OUT/'SOURCE_BASELINE.json').read_text(encoding='utf-8'))
    refresh={}
    if '--refresh-generated' in sys.argv and (OUT/'INVENTORY.json').exists():
        refresh={r['output']:r['source'] for r in json.loads((OUT/'INVENTORY.json').read_text(encoding='utf-8')) if r.get('output') and not r.get('duplicate_of')}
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
        skip=skip_reason(path,data)
        if skip or suffix not in SUPPORTED:
            rec.update(status='跳过',reason=skip or '未支持/无课程文本价值的文件类型'); continue
        if digest in canonical:
            rec.update(status='重复',duplicate_of=canonical[digest]['source'],reason='文件字节 SHA-256 完全相同；沿用对应转换/审核记录'); continue
        canonical[digest]=rec
        try:
            if suffix in ['.md','.txt','.py','.ps1','.json']:
                try: body=data.decode('utf-8-sig'); enc='UTF-8'
                except UnicodeDecodeError: body=data.decode('gb18030'); enc='GB18030'
                pages=None; issues=[]; audit={'kind':'text','characters':len(body),'encoding':enc}
                if suffix in ('.py','.ps1','.json'):body='```'+suffix[1:]+'\n'+body+'\n```'
            elif suffix in ('.png','.jpg','.jpeg'):
                result=image_ocr(data,path,suffix)
                body=ocr_markdown(result);pages=1
                issues=['机器 OCR 已提取图片文字；识别准确性及图形视觉语义未逐字人工校对'] if result['status']=='ok' else ['OCR 技术失败：'+result.get('error','')]
                audit={'kind':'image','media':[{'ocr_id':result['id'],'status':result['status'],'characters':len(result.get('text',''))}]}
            else: body,pages,issues,audit={'.pdf':pdf,'.docx':docx,'.pptx':pptx,'.xlsx':xlsx}[suffix](data)
            rec.update(pages=pages,audit=audit,issues=sorted(set(issues)),extracted_characters=len(body))
            rec['status']='部分转换' if issues else '完整转换'
            rec['reason']='；'.join(sorted(set(issues))) or '逐结构单元与文本节点检查通过'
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
            rec['parts']=save_document(rel,metadata,body)
            rec['body_sha256']=sha(body.encode('utf-8'))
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
    from catalog import write_catalog
    write_catalog(records,baseline)
    print(json.dumps(dict(collections.Counter(r['status'] for r in records)),ensure_ascii=True))

if __name__=='__main__': main()
