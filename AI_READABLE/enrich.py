"""Add lesson cross references without duplicating or releasing source text."""
import json,os,re
from pathlib import Path
from urllib.parse import quote
from convert import OUT,ROOT,GROUPS,CATEGORIES,save,table

def lessons(r):
    if r['group'].startswith('LEC'): return [r['group']]
    name=r['source'].rsplit('/',1)[-1]
    found=set()
    for a,b in re.findall(r'Class\s*(\d+)\s*[-–]\s*(\d+)',name,re.I):
        found.update(range(int(a),int(b)+1))
    found.update(int(x) for x in re.findall(r'(?:Class|Lec)\s*_?\s*(\d+)',name,re.I))
    return [f'LEC{i:02}' for i in sorted(found) if 1<=i<=11]

def main():
    records=json.loads((OUT/'INVENTORY.json').read_text(encoding='utf-8'))
    for r in records:
        r['lessons']=lessons(r)
        if r['output'] and not r['duplicate_of'] and r['lessons'] and not r['group'].startswith('LEC'):
            p=ROOT/r['output']; text=p.read_text(encoding='utf-8')
            if '- 关联课次：' not in text:
                text=text.replace('- 文件格式：','- 关联课次：'+', '.join(r['lessons'])+'\n- 文件格式：',1)
                p.write_text(text,encoding='utf-8')
        audit=r.get('audit',{})
        for u in audit.get('units',[]):
            if not u.get('scan_candidate'):continue
            name=r['source'].rsplit('/',1)[-1]
            if name=='Group 4-China Arbitration Law Reform.pdf' and u['page']==1:
                u['visual_review']='已查看原页：整页栅格化的封面，含学生姓名。文件保持待审核，未公开转录文字。'
            elif name=='maritime arbitration in China (1).pdf' and u['page']==37:
                u['visual_review']='已查看原页：结束页，文字层很少，含大学标识；不是整页扫描缺失。'
            elif name=='Group 9-ARIAS Asia.pdf' and u['page'] in (13,23):
                u['visual_review']='已查看原页：短标题分隔页，标题存在文字层；不是整页扫描缺失。'
    save('INVENTORY.json',json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    header=['原始完整路径','Markdown','类型','类别','页数/幻灯片','状态','重复对应原始路径']
    for g in GROUPS[:11]:
        subset=[r for r in records if g in r['lessons']]
        text=f'# {g} 原文索引\n\n[返回总索引](../MASTER_INDEX.md)\n\n包含本节原目录及幻灯片合集、笔记、作业中按文件名明确关联本节的材料。跨节笔记可能同时出现于多个课次；原文仅保存一份。\n\n'
        for cat in CATEGORIES:
            rows=[header]
            for r in subset:
                if r['category']!=cat: continue
                link='—'
                if r['output']:
                    target=os.path.relpath(ROOT/r['output'],OUT/g).replace('\\','/')
                    link='[读取 Markdown]('+quote(target,safe='/')+')'
                rows.append([r['source'],link,r['type'],cat,r['pages'] if r['pages'] is not None else '—',r['status']+(' → '+r.get('canonical_status','') if r['duplicate_of'] else ''),r['duplicate_of'] or '—'])
            text+='## '+cat+'\n\n'+(table(rows) if len(rows)>1 else '无对应原始资料。')+'\n\n'
        save(g+'/INDEX.md',text)
    p=OUT/'CONVERSION_REPORT.md';text=p.read_text(encoding='utf-8')
    appendix='\n\n## 扫描候选页视觉复核与补充质量检查\n\n检测出 4 个文字稀少页，均已渲染并查看原页：LEC03 Group 4 PDF 第 1 页是含学生姓名的整页图片封面，保持待审核且未公开 OCR 文本；LEC03 maritime arbitration in China 第 37 页是结束页；LEC05 Group 9 第 13、23 页是短标题分隔页，主要标题已有文字层。后三页不是整页扫描遗漏。图片内其他内容依然列作提取缺口；不宣称已完成 OCR。\n\n全部 60 个 DOCX 和 17 个 PPTX 试提取覆盖 42,717 个文本节点，无缺失节点定位；PPTX 演讲者备注部件累计检查 1,084 个文本节点（含备注占位符）。所有 ZIP 逐成员 CRC32 通过；共 17 个成员。各节索引补充链接到幻灯片合集及明确关联课次的笔记/作业，避免遗漏跨目录材料。\n\n待审核数量按去重后的独立文件统计；重复条目另列，并继承主文件审核/转换状态。未执行人工逐字校对，未对待审核资料取得公开传播许可；本次结果保留这些未完成事项供 PR 审核。\n'
    if '## 扫描候选页视觉复核' not in text:p.write_text(text+appendix,encoding='utf-8')

if __name__=='__main__':main()
