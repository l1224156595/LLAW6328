"""Independent source-to-Markdown coverage checks, including repeated XML runs."""
import collections,hashlib,io,json,re,sys,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
OUT=Path(__file__).resolve().parent;ROOT=OUT.parent
sys.path.insert(0,str(OUT/'_work/deps'))
import pymupdf
import openpyxl

def source_bytes(source):
    if '!/' not in source:return (ROOT/source).read_bytes()
    archive,member=source.split('!/',1)
    with zipfile.ZipFile(ROOT/archive) as z:
        for info in z.infolist():
            name=info.filename
            if not info.flag_bits&0x800:
                try:name=name.encode('cp437').decode('gb18030')
                except UnicodeError:pass
            if name==member:return z.read(info)
    raise KeyError(source)
def body(r):
    paths=r.get('parts') or [r['output']]
    chunks=[(ROOT/p).read_bytes().decode('utf-8').split('\n---\n\n',1)[1] for p in paths]
    return ''.join(chunks) if r.get('parts') else chunks[0][:-1]
def main():
    records=json.loads((OUT/'INVENTORY.json').read_text(encoding='utf-8'));checks=[]
    for r in records:
        if not r['output'] or r['duplicate_of']:continue
        content=body(r);data=source_bytes(r['source']);assert hashlib.sha256(data).hexdigest()==r['sha256']
        result={'source':r['source'],'type':r['type'],'body_characters':len(content),'status':'pass'}
        if r['type']=='PDF':
            doc=pymupdf.open(stream=data,filetype='pdf')
            marks=list(re.finditer(r'^## Page (\d+)\b',content,re.M));assert len(marks)==len(doc),r['source']
            for i,page in enumerate(doc):
                assert int(marks[i][1])==i+1
                section=content[marks[i].end():marks[i+1].start() if i+1<len(marks) else len(content)]
                assert page.get_text('text',sort=True) in section,(r['source'],i+1)
            result['pages_verified']=len(doc)
        elif r['type'] in ('DOCX','PPTX'):
            z=zipfile.ZipFile(io.BytesIO(data));runs=[]
            for name in z.namelist():
                if r['type']=='DOCX' and re.match(r'word/(document|footnotes|endnotes|comments|header\d+|footer\d+)\.xml$',name):
                    e=ET.fromstring(z.read(name));runs += [x.text or '' for x in e.iter() if x.tag in ('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t','{http://schemas.openxmlformats.org/wordprocessingml/2006/main}delText')]
                elif r['type']=='PPTX' and re.match(r'ppt/(slides/slide\d+|notesSlides/notesSlide\d+)\.xml$',name):
                    e=ET.fromstring(z.read(name));runs += [x.text or '' for x in e.iter() if x.tag=='{http://schemas.openxmlformats.org/drawingml/2006/main}t']
            normalized=content.replace('\\|','|').replace('<br>','\n')
            missing=[{'text':s,'expected':n,'found':normalized.count(s)} for s,n in collections.Counter(runs).items() if s.strip() and normalized.count(s)<n]
            assert not missing,(r['source'],missing[:3])
            result['text_nodes_verified']=len(runs)
        elif r['type'] in ('TXT','MD','PY','PS1','JSON'):
            try:original=data.decode('utf-8-sig')
            except UnicodeDecodeError:original=data.decode('gb18030')
            if r['type'] in ('PY','PS1','JSON'):assert content=='```'+r['type'].lower()+'\n'+original+'\n```'
            else:assert content==original
            result['source_characters_verified']=len(original)
        elif r['type']=='XLSX':
            workbook=openpyxl.load_workbook(io.BytesIO(data),data_only=False)
            normalized=content.replace('\\|','|').replace('<br>','\n');count=0
            for ws in workbook:
                assert '## 工作表：'+ws.title in content
                for row in ws:
                    for c in row:
                        if c.value is None:continue
                        value=str(getattr(c.value,'text',c.value))
                        assert value in normalized,(r['source'],ws.title,c.coordinate)
                        if c.comment:assert c.comment.text in normalized
                        count+=1
            result['nonempty_cells_verified']=count
        checks.append(result)
    report={'status':'pass','independent_document_checks':len(checks),'pdf_pages_verified':sum(x.get('pages_verified',0) for x in checks),'xml_text_nodes_verified':sum(x.get('text_nodes_verified',0) for x in checks),'checks':checks}
    (OUT/'CONTENT_VERIFICATION.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='checks'},ensure_ascii=True))
if __name__=='__main__':main()
