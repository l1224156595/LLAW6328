"""Local Windows OCR preparation/cache. All generated files stay in AI_READABLE."""
import hashlib,io,json,sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'_work/deps'))
import pymupdf as fitz
from PIL import Image,ImageOps

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
WORK=OUT/'_work'
TASKS={}

def image_ocr(data,label='',extension=''):
    key=hashlib.sha256(data).hexdigest()
    directory=WORK/'ocr_images'; directory.mkdir(exist_ok=True)
    results=WORK/'ocr_results'; results.mkdir(exist_ok=True)
    result=results/(key+'.json')
    target=directory/(key+'.png')
    error=None
    if not target.exists() and not result.exists():
        try:
            if extension.lower()=='.svg' or data.lstrip().startswith((b'<svg',b'<?xml')):
                d=fitz.open(stream=data,filetype='svg');p=d[0]
                pix=p.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
                im=Image.open(io.BytesIO(pix.tobytes('png')))
            else: im=Image.open(io.BytesIO(data))
            im=ImageOps.exif_transpose(im)
            rgba=im.convert('RGBA'); bg=Image.new('RGBA',rgba.size,'white');bg.alpha_composite(rgba);im=bg.convert('RGB')
            factor=min(3,2300/max(im.size))
            if factor!=1: im=im.resize((max(1,round(im.width*factor)),max(1,round(im.height*factor))),Image.Resampling.LANCZOS)
            im.save(target)
        except Exception as ex:
            if extension.lower()=='.wdp':
                target=directory/(key+'.wdp');target.write_bytes(data)
            else: error=type(ex).__name__+': '+str(ex)
    task={'id':key,'image':str(target),'result':str(result),'label':label}
    TASKS[key]=task
    if error:
        record={'id':key,'status':'error','error':error}
        result.write_text(json.dumps(record),encoding='utf-8')
    if result.exists(): return json.loads(result.read_text(encoding='utf-8-sig'))
    return {'id':key,'status':'not_run','error':'OCR preparation exists; run ocr_windows.ps1 with the manifest'}

def ocr_markdown(record):
    if record['status']!='ok':return '[OCR 技术失败：'+record.get('error','unknown')+']'
    lines=record.get('lines',[])
    text='\n'.join(x['text'] for x in lines)
    return ('> Windows OCR（'+record.get('language','')+'）；以下为机器识别原文，可能存在字符、标点及阅读顺序错误；未翻译、改写或替代原有文字层。\n\n'+
            (text if text else '[OCR 已执行，未识别到文字；可能为纯图形、照片或低可辨识度文字。]'))

def source_entries():
    baseline=json.loads((OUT/'SOURCE_BASELINE.json').read_text(encoding='utf-8'))
    for item in baseline['files']:
        data=(ROOT/item['path']).read_bytes()
        if item['path'].lower().endswith('.zip'):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for n in z.infolist():
                    if not n.is_dir(): yield item['path']+'!/'+n.filename,z.read(n)
        else:yield item['path'],data

def prepare():
    seen=set();documents=0
    for name,data in source_entries():
        digest=hashlib.sha256(data).hexdigest()
        if digest in seen:continue
        seen.add(digest);ext=Path(name).suffix.lower()
        if ext in ('.png','.jpg','.jpeg'):
            image_ocr(data,name,ext)
        elif ext in ('.docx','.pptx','.xlsx'):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for p in z.namelist():
                    if '/media/' in p and not p.endswith('/') and not p.endswith(('.mp4','.mp3','.wav','.m4a')):
                        image_ocr(z.read(p),name+'!/'+p,Path(p).suffix)
        elif ext=='.pdf':
            d=fitz.open(stream=data,filetype='pdf');xrefs=set()
            for i,p in enumerate(d,1):
                for image in p.get_images(full=True):
                    if image[0] in xrefs:continue
                    xrefs.add(image[0])
                    try:
                        asset=d.extract_image(image[0])
                        image_ocr(asset['image'],name+f' page {i} xref {image[0]}','.'+asset['ext'])
                    except Exception:pass
                if len(p.get_text().strip())<40:
                    pix=p.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
                    image_ocr(pix.tobytes('png'),name+f' page {i} full page','.png')
        documents+=1
    manifest=list(TASKS.values())
    (WORK/'ocr_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'documents':documents,'unique_images':len(manifest),'already_processed':sum(Path(x['result']).exists() for x in manifest)},ensure_ascii=True))

if __name__=='__main__':prepare()
