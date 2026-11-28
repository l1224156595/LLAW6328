"""Package full, installably embeddable Open Font License fonts in the PPTX.

Uses uncompressed EOT 0x00020001, per the Microsoft/W3C EOT specification,
and PresentationML's embeddedFontLst with application/x-fontdata parts.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree
from fontTools.ttLib import TTFont
import struct

ROOT=Path(__file__).resolve().parent.parent
P='http://schemas.openxmlformats.org/presentationml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'

def eot(path):
    raw=path.read_bytes(); f=TTFont(path); o=f['OS/2']; n=f['name']
    assert o.fsType==0, 'Font must allow installable embedding'
    pan=bytes(getattr(o.panose,k) for k in ['bFamilyType','bSerifStyle','bWeight','bProportion','bContrast','bStrokeVariation','bArmStyle','bLetterForm','bMidline','bXHeight'])
    fixed=struct.pack('<LLLL10sBBLHH',0,len(raw),0x00020001,0,pan,1,o.fsSelection & 1,o.usWeightClass,o.fsType,0x504c)
    fixed+=struct.pack('<11L',o.ulUnicodeRange1,o.ulUnicodeRange2,o.ulUnicodeRange3,o.ulUnicodeRange4,o.ulCodePageRange1,o.ulCodePageRange2,f['head'].checkSumAdjustment,0,0,0,0)
    names=b''
    for ident in [1,2,5,4]:
        record=n.getName(ident,3,1,0x409)
        value=(record.toUnicode() if record else '').encode('utf-16le')
        names+=struct.pack('<HH',0,len(value))+value
    header=fixed+names+struct.pack('<HH',0,0)
    data=struct.pack('<L',len(header)+len(raw))+header[4:]+raw
    assert struct.unpack_from('<L',data)[0]==len(data)
    return data

deck=ROOT/'Group16_CSH_Enforcement_Process.pptx'
with ZipFile(deck) as z: parts={n:z.read(n) for n in z.namelist()}
presentation=etree.fromstring(parts['ppt/presentation.xml'])
presentation.set('embedTrueTypeFonts','1'); presentation.set('saveSubsetFonts','0')
for old in presentation.findall(f'{{{P}}}embeddedFontLst'): presentation.remove(old)
fontlist=etree.Element(f'{{{P}}}embeddedFontLst')
rels=etree.fromstring(parts['ppt/_rels/presentation.xml.rels'])
for old in list(rels):
    if old.get('Type')==R+'/font': rels.remove(old)

next_id=max([int(x.get('Id')[3:]) for x in rels if x.get('Id','').startswith('rId')]+[0])+1
counter=0
for face,styles in [
    ('Urbanist ExtraBold',[('regular','Urbanist-ExtraBold.ttf')]),
    ('Open Sans',[('regular','OpenSans-Regular.ttf'),('bold','OpenSans-Bold.ttf')])]:
    entry=etree.SubElement(fontlist,f'{{{P}}}embeddedFont')
    etree.SubElement(entry,f'{{{P}}}font',typeface=face,pitchFamily='34',charset='0')
    for style,filename in styles:
        counter+=1; rid=f'rId{next_id}'; next_id+=1
        fontdata=eot(ROOT/'_build'/'fonts'/filename)
        parts[f'ppt/fonts/font{counter}.fntdata']=fontdata
        relation=etree.SubElement(rels,f'{{{PKG}}}Relationship',Id=rid,Type=R+'/font',Target=f'fonts/font{counter}.fntdata')
        element=etree.SubElement(entry,f'{{{P}}}{style}'); element.set(f'{{{R}}}id',rid)
notes=presentation.find(f'{{{P}}}notesSz')
presentation.insert(presentation.index(notes)+1,fontlist)
ct=etree.fromstring(parts['[Content_Types].xml'])
if not any(x.get('Extension')=='fntdata' for x in ct):
    etree.SubElement(ct,f'{{{CT}}}Default',Extension='fntdata',ContentType='application/x-fontdata')
def xml(x): return etree.tostring(x,xml_declaration=True,encoding='UTF-8',standalone=True)
parts['ppt/presentation.xml']=xml(presentation)
parts['ppt/_rels/presentation.xml.rels']=xml(rels)
parts['[Content_Types].xml']=xml(ct)
with ZipFile(deck,'w',ZIP_DEFLATED) as z:
    for name,data in parts.items(): z.writestr(name,data)
print(f'Embedded {counter} complete font faces; {deck.stat().st_size:,} bytes.')
