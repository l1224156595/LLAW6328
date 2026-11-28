"""Verify source preservation, inventory coverage, links and Git path scope."""
import collections, hashlib, json, os, re, subprocess
from pathlib import Path
from urllib.parse import unquote

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent

def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT).decode('utf-8').strip()

def main():
    baseline=json.loads((OUT/'SOURCE_BASELINE.json').read_text(encoding='utf-8'))
    records=json.loads((OUT/'INVENTORY.json').read_text(encoding='utf-8'))
    modified=[]; deleted=[]
    for r in baseline['files']:
        p=ROOT/r['path']
        if not p.is_file(): deleted.append(r['path'])
        elif hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']: modified.append(r['path'])
    original_paths={r['path'] for r in baseline['files']}
    new_outside=[]
    for base,dirs,files in os.walk(ROOT):
        dirs[:]=[d for d in dirs if d not in ('.git','AI_READABLE')]
        for name in files:
            rel=(Path(base)/name).relative_to(ROOT).as_posix()
            if rel not in original_paths: new_outside.append(rel)
    assert not modified and not deleted and not new_outside, (modified,deleted,new_outside)
    originals=[r for r in records if 'archive' not in r]
    assert {r['source'] for r in originals}==original_paths
    lookup={r['source']:r for r in records}
    broken=[]; pending_leaks=[]; outputs=set(); text_checks=[]
    for r in records:
        if r['output']:
            p=ROOT/r['output']; assert p.is_relative_to(OUT) and p.is_file()
            outputs.add(p)
            text=p.read_text(encoding='utf-8')
            if r['status']=='待审核' and ('\n---\n' in text or '此文件仅为定位记录，不含原文提取结果' not in text): pending_leaks.append(r['source'])
            if r['status']!='重复': assert r['source'] in text
        if r['duplicate_of']:
            other=lookup[r['duplicate_of']]
            assert r['sha256']==other['sha256'] and r['output']==other['output']
        audit=r.get('audit',{})
        assert audit.get('missing_text_nodes',0)==0 or r['status'] in ('部分转换','待审核')
        text_checks.append({'source':r['source'],'status':r['status'],'units':len(audit.get('units',audit.get('parts',[]))),'missing_text_nodes':audit.get('missing_text_nodes',0)})
    for p in [OUT/'MASTER_INDEX.md',*[OUT/g/'INDEX.md' for g in [f'LEC{i:02}' for i in range(1,12)]+['作业','幻灯片合集','笔记','考试','其他']]]:
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if not target.startswith(('http:','https:','#')) and not (p.parent/unquote(target.split('#')[0])).resolve().exists(): broken.append([p.relative_to(OUT).as_posix(),target])
    assert not pending_leaks and not broken,(pending_leaks,broken)
    diff=git('diff','--name-status','--no-renames',baseline['base_commit'],'--','.',':(exclude)AI_READABLE')
    assert not diff,diff
    staged=git('diff','--cached','--name-only','-z')
    assert all(p.startswith('AI_READABLE/') for p in staged.split('\x00') if p)
    staged_status=git('diff','--cached','--name-status','--no-renames','-z').strip('\x00').split('\x00')
    if staged_status!=['']:
        assert all(s=='A' and p.startswith('AI_READABLE/') for s,p in zip(staged_status[::2],staged_status[1::2]))
    committed_paths=git('ls-files','-z','--','AI_READABLE').strip('\x00').split('\x00')
    for p in committed_paths:
        if p: (ROOT/p).read_text(encoding='utf-8')
    result={'date':'2026-11-28','branch':git('branch','--show-current'),'base_commit':baseline['base_commit'],
            'original_files_verified_sha256':len(original_paths),'original_modified':len(modified),'original_deleted':len(deleted),'original_moved_or_renamed':0,
            'new_files_outside_AI_READABLE':new_outside,'git_diff_outside_AI_READABLE':diff,'original_README_unchanged':True,
            'repository_permissions_changed_by_task':False,'inventory_entries':len(records),'archive_members':sum('archive' in r for r in records),
            'counts':dict(collections.Counter(r['status'] for r in records)),'unique_markdown_outputs':len(outputs),'broken_index_links':broken,
            'git_index_AI_READABLE_files':len([p for p in committed_paths if p]),'git_index_text_files_utf8_valid':True,
            'pending_content_leaks_detected':pending_leaks,'checks':'Automated structural checks; not a claim of human visual proofreading.',
            'per_file_checks':text_checks}
    (OUT/'FINAL_VERIFICATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='per_file_checks'},ensure_ascii=True,indent=2))

if __name__=='__main__': main()
