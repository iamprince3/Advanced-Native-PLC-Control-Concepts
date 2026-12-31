from pathlib import Path
from lxml import etree as E
import html, json,hashlib,zipfile,subprocess
ROOT=Path(__file__).resolve().parent
q=lambda n:'{http://www.plcopen.org/xml/tc6_0201}'+n
esc=lambda s:html.escape(str(s),quote=True)
def line(x,y,xx,yy):return f'<line x1="{x}" y1="{y}" x2="{xx}" y2="{yy}" stroke="#183653" stroke-width="2.5"/>'
def text(x,y,s,size=20,anchor='start',white=False,bold=False):return f'<text x="{x}" y="{y}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{size}" text-anchor="{anchor}" fill="{"white" if white else "#183653"}" font-weight="{"700" if bold else "400"}">{esc(s)}</text>'
def rect(x,y,w,h,fill,stroke='none'):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}"/>'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
summary=json.loads((ROOT/'QA_Summary.json').read_text())
for entry in summary:
    d=ROOT/entry['project'];p=d/'PLCopen_Typed_LD_Review.xml';ld=E.parse(str(p)).find('.//'+q('LD'))
    ns={n.get('localId'):n for n in ld}
    groups=[];g=None
    for n in ld:
        if n.tag==q('comment'):g=[];groups.append(g)
        g.append(n)
    assert len(groups)==entry['networks']
    images=d/'Ladder_Source_Images';images.mkdir(exist_ok=True)
    for j in range(0,len(groups),6):
        chunk=groups[j:j+6];W=1800;H=150+len(chunk)*280+60;out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">',rect(0,0,W,H,'#eff5f8'),rect(0,0,W,130,'#163650'),text(35,45,entry['project']+' | typed LD review',35,white=True,bold=True),text(35,81,'PLCopen source diagram, NOT native CODESYS screenshot',24,white=True),text(35,111,'Virtual analysis only | Source SHA '+sha(p)[:22]+' | Typed IEC boxes and contact/coil networks',20,white=True),text(W-36,45,f'Page {j//6+1} / {(len(groups)+5)//6}',25,'end',True)]
        for k,g in enumerate(chunk):
            y=150+k*280;out.append(rect(30,y,W-60,260,'white','#c9d9e5'));out.append(text(50,y+33,f'NETWORK {j+k+1:03d}',22,bold=True))
            title=' '.join(''.join(g[0].itertext()).split());out.append(text(285,y+33,title,20))
            blocks=[n for n in g if n.tag==q('block')]
            targets=[n for n in g if n.tag in (q('coil'),q('outVariable'))];assert len(targets)==1
            dest=targets[0].findtext(q('variable')) if targets[0].tag==q('coil') else targets[0].findtext(q('expression'))
            yy=y+95
            if blocks:
                assert len(blocks)==1
                b=blocks[0];pins=b.findall(q('inputVariables')+'/'+q('variable'));bx=710;by=yy-10;bw=330;bh=42+len(pins)*48
                out.append(rect(bx,by,bw,bh,'#eaf4fc','#183653'))
                out.append(text(bx+bw/2,by+26,b.get('typeName'),24,'middle',bold=True))
                for m,pin in enumerate(pins):
                    ref=pin.find(q('connectionPointIn')+'/'+q('connection')).get('refLocalId');src=ns[ref];arg=src.findtext(q('expression'));qy=by+48+48*m
                    out.append(text(bx-210,qy-9,arg,22,'end'));out.append(line(bx-196,qy,bx,qy));out.append(text(bx+16,qy+8,pin.get('formalParameter'),19))
                out.append(text(bx+bw-12,by+58,'OUT',19,'end'))
                out.append(line(bx+bw,by+50,1460,by+50))
                if targets[0].tag==q('coil'):
                    cx=1500;cy=by+50;out.append(f'<path d="M{cx-32} {cy-20} Q{cx-64} {cy} {cx-32} {cy+20} M{cx+32} {cy-20} Q{cx+64} {cy} {cx+32} {cy+20}" fill="none" stroke="#183653" stroke-width="2.5"/>')
                    out.append(line(cx+44,cy,1720,cy));out.append(line(1720,cy-24,1720,cy+24));out.append(text(cx,cy-33,dest,23,'middle',bold=True))
                else:out.append(rect(1450,by+30,260,42,'#f3f7fa','#183653'));out.append(text(1580,by+57,dest,22,'middle',bold=True))
            else:
                coil=targets[0]
                def paths(n):
                    if n.tag==q('leftPowerRail'):return [[]]
                    a=[z for c in n.findall(q('connectionPointIn')+'/'+q('connection')) for z in paths(ns[c.get('refLocalId')])]
                    if n.tag==q('contact'):a=[z+[n] for z in a]
                    return a
                branches=paths(coil);join=1350;left=75;cy0=yy+10;gap=min(45,150/max(1,len(branches)-1));out.append(line(left,cy0-20,left,cy0+(len(branches)-1)*gap+20))
                out.append(line(join,cy0,join,cy0+(len(branches)-1)*gap));mx=max(map(len,branches));step=(join-left-20)/mx
                for bi,branch in enumerate(branches):
                    cy=cy0+bi*gap;prev=left
                    for ci,nd in enumerate(branch):
                        x=left+(ci+.5)*step;out.append(line(prev,cy,x-15,cy));out.append(line(x-15,cy-15,x-15,cy+15));out.append(line(x+15,cy-15,x+15,cy+15))
                        if nd.get('negated')=='true':out.append(line(x-21,cy+20,x+21,cy-20))
                        out.append(text(x,cy-20,nd.findtext(q('variable')),18,'middle'));prev=x+15
                    out.append(line(prev,cy,join,cy))
                cx=1500;cy=cy0;out.append(line(join,cy,cx-44,cy));out.append(f'<path d="M{cx-32} {cy-20} Q{cx-64} {cy} {cx-32} {cy+20} M{cx+32} {cy-20} Q{cx+64} {cy} {cx+32} {cy+20}" fill="none" stroke="#183653" stroke-width="2.5"/>')
                out.append(line(cx+44,cy,1720,cy));out.append(line(1720,cy-24,1720,cy+24));out.append(text(cx,cy-33,dest,23,'middle',bold=True))
        out.append(text(35,H-20,'Reference-equivalent source graph; native CODESYS import/compile/run and interpretation of typed function boxes remain NOT RUN.',21));out.append('</svg>')
        f=images/f'LD_{j//6+1:02d}.svg';f.write_text(''.join(out));E.parse(str(f))
    entry['svg_pages']=(len(groups)+5)//6
    # Render one true preview image for quick review. All SVG pages retain full resolution.
    subprocess.run(['inkscape',str(images/'LD_01.svg'),'--export-width=1300','--export-filename='+str(images/'First_Page.png')],check=True,capture_output=True)
    # Numeric equivalence 60 == 60.0, not file byte equivalence.
    entry['archived_trace_numeric_exact']=entry.pop('archived_trace_exact')
    (d/'QA.json').write_text(json.dumps(entry,indent=2))
(ROOT/'QA_Summary.json').write_text(json.dumps(summary,indent=2))
paths=sorted(p for p in ROOT.rglob('*') if p.is_file() and p.name!='SHA256SUMS.txt' and p.suffix!='.zip')
(ROOT/'SHA256SUMS.txt').write_text(''.join(sha(x)+'  '+str(x.relative_to(ROOT))+'\n' for x in paths))
zp=ROOT/'Historical_Five_Typed_LD_Review.zip'
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:
    for x in paths+[ROOT/'SHA256SUMS.txt']:z.write(x,x.relative_to(ROOT))
with zipfile.ZipFile(zp) as z:assert z.testzip() is None;assert all(hashlib.sha256(z.read(str(x.relative_to(ROOT)))).hexdigest()==sha(x) for x in paths)
print('FINAL',sum(x['networks'] for x in summary),sum(x['svg_pages'] for x in summary),sum(x['actual_ld_scans'] for x in summary),sum(x['reference_output_comparisons'] for x in summary),sum(x['archived_trace_rows'] for x in summary),zp.stat().st_size,sha(zp))
