"""Build current indexes/report; no content-review filters."""
import collections,json,os,re
from pathlib import Path
from urllib.parse import quote
OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
GROUPS=[f'LEC{i:02}' for i in range(1,12)]+['作业','幻灯片合集','笔记','考试','其他']
CATEGORIES=['Slides','Reading','Cases','Transcripts','Presentations','Notes','Other']
def save(p,s):
    target=(OUT/p).resolve();assert target.is_relative_to(OUT)
    target.parent.mkdir(parents=True,exist_ok=True);target.write_text(s,encoding='utf-8')
def table(rows):
    def c(s):return str('—' if s is None else s).replace('|','\\|').replace('\n','<br>')
    return '\n'.join(['| '+' | '.join(c(x) for x in rows[0])+' |','| '+' | '.join('---' for x in rows[0])+' |']+['| '+' | '.join(c(x) for x in row)+' |' for row in rows[1:]])
def lessons(r):
    if r['group'].startswith('LEC'):return [r['group']]
    name=r['source'].rsplit('/',1)[-1];found=set()
    for a,b in re.findall(r'Class\s*(\d+)\s*[-–]\s*(\d+)',name,re.I):found.update(range(int(a),int(b)+1))
    found.update(int(x) for x in re.findall(r'(?:Class|Lec)\s*_?\s*(\d+)',name,re.I))
    return [f'LEC{i:02}' for i in sorted(found) if 1<=i<=11]
def row(r,folder=''):
    link='—'
    if r['output']:
        dest=os.path.relpath(ROOT/r['output'],OUT/folder).replace('\\','/')
        link='[读取原文]('+quote(dest,safe='/')+')'
    status=r['status']+(' → '+r.get('canonical_status','') if r['duplicate_of'] else '')
    return [r['source'],link,r['type'],r['category'],r['pages'],status,r['duplicate_of'] or '—']
def write_catalog(records,baseline):
    for r in records:r['lessons']=lessons(r)
    save('INVENTORY.json',json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    header=['原始完整路径（ZIP !/ 表示成员）','Markdown 正文','格式','类别','页数/幻灯片','状态','完全重复对应路径']
    index='# LLAW6328 原文总索引\n\n用户已完成全部材料审核，本轮取消关键词、姓名、考试及文件类别审核拦截，待审核数量为 0。全部可提取正文均生成；不总结、不翻译、不脱敏、不改写法律观点。\n\n[转换报告](CONVERSION_REPORT.md) · [逐文件清单](INVENTORY.json) · [OCR 核验记录](OCR_AUDIT.json) · [最终核验](FINAL_VERIFICATION.json)\n\nPDF 为物理页码；DOCX 页数是缓存值，可能过时。重复文件直接链接相同字节文件的正文。OCR 补充原文可能有识别误差。较长原文按顺序分卷，每卷小于 900 KB，入口提供全部链接。\n\n'
    for g in GROUPS:
        subset=[r for r in records if r['group']==g]
        index+=f'## [{g}]({quote(g)}/INDEX.md)\n\n'+table([header]+[row(r) for r in subset])+'\n\n'
        related=[r for r in records if g in r['lessons']] if g.startswith('LEC') else subset
        text=f'# {g} 原文索引\n\n[返回总索引](../MASTER_INDEX.md)\n\n含本节原目录及按文件名明确关联本节的合集、笔记和作业；重复条目链接主文件正文。部分转换也提供已提取的全部正文，并逐项列明技术限制。\n\n'
        for cat in CATEGORIES:
            rs=[r for r in related if r['category']==cat]
            text+=f'## {cat}\n\n'+(table([header]+[row(r,g) for r in rs]) if rs else '无对应原始资料。')+'\n\n'
        save(g+'/INDEX.md',text)
    save('MASTER_INDEX.md',index)
    counts=collections.Counter(r['status'] for r in records);assert counts['待审核']==0
    prior=json.loads((OUT/'PRIOR_SCOPE.json').read_text(encoding='utf-8'));lookup={r['source']:r for r in records}
    ocr={}
    for p in (OUT/'_work/ocr_results').glob('*.json'):
        if p.stem=='test':continue
        v=json.loads(p.read_text(encoding='utf-8-sig'));ocr[v['id']]=v
    batches=[];batch=[];size=0
    for result in ocr.values():
        n=len(json.dumps(result,ensure_ascii=False).encode('utf-8'))
        if batch and size+n>650000:batches.append(batch);batch=[];size=0
        batch.append(result);size+=n
    if batch:batches.append(batch)
    summaries=[]
    for i,batch in enumerate(batches,1):
        path=f'OCR_DETAILS/batch-{i:03}.json'
        save(path,json.dumps(batch,ensure_ascii=False,separators=(',',':'))+'\n')
        for r in batch:summaries.append({'id':r['id'],'status':r['status'],'characters':len(r.get('text','')),'detail_file':path,'error':r.get('error')})
    save('OCR_AUDIT.json',json.dumps({'engine':'Windows.Media.Ocr','language':'zh-Hans-CN (Chinese and Latin text)','method':'Native text kept; image content hashes deduplicated; OCR appended as original supplementary text. No redaction, translation or summarization.','results':summaries},ensure_ascii=False,indent=2)+'\n')
    errors=[x for x in ocr.values() if x['status']!='ok']
    report='# LLAW6328 转换报告\n\n日期：2026-11-28（Asia/Shanghai）。目标仓库：l1224156595/LLAW6328；分支：ai-readable-conversion；继续更新现有 PR #1。\n\n## 用户审核结果\n\n用户明确确认全部材料可转换。本轮已删除上一轮隐私、版权、保密关键词及文件类别正文拦截逻辑；姓名、学号、考试及小组作业均保留原文。没有脱敏、删减、总结、改写或翻译。原文限制词不再触发停止转换。\n\n## 数量\n\n'
    report+=f'- 原始仓库文件：{len(baseline["files"])}\n- ZIP 容器：{counts["容器已核验"]}；成员：{sum("archive" in r for r in records)}\n- 逐文件清单条目：{len(records)}\n- 应转换条目：{sum(r["status"] not in ("跳过","容器已核验") for r in records)}（含重复及 ZIP 成员）\n'
    for status in ['完整转换','部分转换','失败','待审核','重复','跳过']:report+=f'- {status}：{counts[status]}\n'
    report+=f'- 独立正文入口：{sum(bool(r["output"]) and not r["duplicate_of"] for r in records)}\n- 分卷正文：{sum(len(r.get("parts",[])) for r in records)}\n- 逐页读取的独立 PDF 页数：{sum(r.get("pages") or 0 for r in records if r["type"]=="PDF" and not r["duplicate_of"])}\n- 图片 OCR 缓存：{len(ocr)}；引擎成功返回：{len(ocr)-len(errors)}；技术失败：{len(errors)}\n\n## 上轮条目逐项落实\n\n'
    for key,label in [('pending','原 76 份待审核'),('partial','原 9 份部分转换'),('duplicates','原 27 份重复'),('skipped','原 40 份跳过')]:
        c=collections.Counter(lookup[r['source']]['status'] for r in prior[key])
        report+=f'- {label}：'+'；'.join(f'{s} {n}' for s,n in c.items())+'。\n'
    report+='\n原 76 份现在均有正文或有效分卷正文，不再存在定位占位页。原 27 份重复文件按 SHA-256 链接主文件全部可读正文，技术状态与主文件一致。原 40 份逐项复查：预览/渲染图片、模板文本、课程内容脚本和含幻灯片文字的布局数据均纳入正文，剩余跳过理由如下。\n\n'
    report+=table([['上轮跳过路径','本轮状态','正文','核验/处理理由']]+[[lookup[x['source']][k] for k in ['source','status','output','reason']] for x in prior['skipped']])
    report+='\n\n## 提取与质量核验方法\n\nPDF 保留每页完整文字、物理页码及页标签；附加表格结构、批注、图片 OCR、文字稀少页全页 OCR 和图表文字位置，不以表格或 OCR 替换原文字层。DOCX 按 XML 顺序保留正文、标题、编号定义、表格、脚注、尾注、批注、页眉页脚、修订及数学公式 XML；图片 OCR 单列。PPTX 遍历全部幻灯片（含隐藏页）及 Speaker Notes，保留表格、替代文字、媒体关系、图表/SmartArt 底层数据和连接器端点；图片 OCR 按部件补充。XLSX 逐工作表保留行列坐标、合并区域、公式、数组公式区域、批注及缓存值，未自行重算。已有 Markdown/TXT 保留正文，辅助代码和 JSON 原样保存为代码块。\n\nWindows OCR 对按内容哈希去重的图像执行本机识别，原始结果按行保留并注明可能有字符、标点及阅读顺序误差。OCR 成功返回不代表文字全对，空结果不代表无文字。图片非文字信息、颜色、复杂连线和动态图像无法由 OCR 保证完整表达，因此如实标为部分转换。没有以完成 OCR 冒充人工逐字校对。逐文件结构与节点检查见 INVENTORY.json；OCR 结果及词框坐标见 OCR_AUDIT.json。\n\n## 每个未完整转换文件的具体技术原因\n\n'
    report+=table([['原始路径','状态','技术原因']]+[[r['source'],r['status'],r['reason']] for r in records if r['status'] in ('部分转换','失败')])
    report+='\n\n## OCR 技术失败逐项记录\n\n'
    report+=table([['图像 SHA-256','具体原因']]+[[r['id'],r.get('error','')] for r in errors]) if errors else '无 OCR 引擎技术失败。识别误差及视觉语义限制另见各文件。'
    report+='\n\n## 原始文件保护与 Git 检查\n\n按最初 SOURCE_BASELINE.json 重算全部原始文件 SHA-256；任何不符均使验证失败。最终结果见 FINAL_VERIFICATION.json。仅允许 AI_READABLE 内新增或更新；不修改、删除、移动、重命名原始文件，不调整原始目录结构，不改变原 README 或仓库权限。在现有分支提交并推送，更新 PR #1，不新建分支或 PR，不合并 main。\n'
    content_report=OUT/'CONTENT_VERIFICATION.json'
    if content_report.exists():
        v=json.loads(content_report.read_text(encoding='utf-8'))
        report+='\n\n## 独立原文覆盖核验\n\n'
        report+=f'独立验证脚本重新读取源文件，与最终 Markdown 正文逐项比对：{v["independent_document_checks"]} 份独立正文检查通过；{v["pdf_pages_verified"]} 页 PDF 的每页完整文字层在对应页段落中逐字存在；{v["xml_text_nodes_verified"]} 个去重 DOCX/PPTX 文本节点按重复次数核对；TXT/Markdown/辅助代码/JSON 核对全文，XLSX 核对每个非空单元格及公式。详见 [CONTENT_VERIFICATION.json](CONTENT_VERIFICATION.json)。该核验不能证明 OCR 图像文字全部无误，也不替代视觉语义人工核对。\n'
    save('CONVERSION_REPORT.md',report)
if __name__=='__main__':
    write_catalog(json.loads((OUT/'INVENTORY.json').read_text(encoding='utf-8')),json.loads((OUT/'SOURCE_BASELINE.json').read_text(encoding='utf-8')))
