from pathlib import Path
from zipfile import ZipFile
from lxml import etree
import json
import pymupdf
from pptx import Presentation

root=Path(__file__).resolve().parent.parent
names=['Group16_CSH_Enforcement_Process.pptx','Group16_CSH_Slides_Review.pdf','Group16_CSH_Slide_Notes.md','Group16_CSH_Legal_Check.md']
for name in names:
    assert (root/name).stat().st_size>1000, name
deck=Presentation(root/names[0])
assert len(deck.slides)==8
assert all(s.has_notes_slide and 'ENGLISH SPEAKING SCRIPT' in s.notes_slide.notes_text_frame.text for s in deck.slides)
text_boxes=[(i,sh) for i,s in enumerate(deck.slides,1) for sh in s.shapes if sh.has_text_frame and sh.text.strip()]
assert not any('\ufffd' in sh.text for i,sh in text_boxes)
assert not any(any('\u4e00'<=c<='\u9fff' for c in sh.text) for i,sh in text_boxes)
outside=[(i,sh.name) for i,sh in text_boxes if sh.left<0 or sh.top<0 or sh.left+sh.width>deck.slide_width or sh.top+sh.height>deck.slide_height]
assert not outside,outside
bounds=json.loads((root/'_build/powerpoint_bounds.json').read_text(encoding='utf-8-sig'))
overflow=[a for a in bounds if a['BoundHeight']>a['Height']+1 or a['BoundWidth']>a['Width']+1]
assert not overflow,overflow
font_status=json.loads((root/'_build/verified_embedded_fonts.json').read_text(encoding='utf-8-sig'))
assert all(any(a['Name']==name and a['Embedded']==-1 for a in font_status) for name in ['Urbanist ExtraBold','Open Sans'])
with ZipFile(root/names[0]) as z:
    assert len([n for n in z.namelist() if n.startswith('ppt/fonts/')])==3
    imageparts=[n for n in z.namelist() if n.startswith('ppt/media/')]
    assert not imageparts,imageparts
pdf=pymupdf.open(root/names[1]); assert len(pdf)==8
assert all(abs(p.rect.width/p.rect.height-16/9)<0.001 for p in pdf)
assert 'RELIEF SOUGHT' in pdf[6].get_text()
assert all(x in pdf[7].get_text() for x in ['FACTS AND GROUNDS','ASSETS','ANNEXES'])
result={'status':'PASS','slides':8,'notes':8,'native_shapes':sum(len(s.shapes) for s in deck.slides),'editable_text_boxes':len(text_boxes),'slide_images':0,'embedded_font_faces':3,'pdf_pages':8,'text_overflow':0,'files':{n:(root/n).stat().st_size for n in names}}
(root/'_build/validation_result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
