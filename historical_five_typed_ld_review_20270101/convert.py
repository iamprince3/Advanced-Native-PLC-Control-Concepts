from pathlib import Path
from lxml import etree as E
import importlib.util, re, csv, json, hashlib, zipfile, shutil, random
ROOT=Path(__file__).resolve().parent;WS=ROOT.parent;OLD=WS/'PLC_Submission_20261230/original_five'
sp=importlib.util.spec_from_file_location('original',OLD/'build.py');orig=importlib.util.module_from_spec(sp);sp.loader.exec_module(orig)
SCHEMA=WS/'CODESYS_EE_Three_20261231/tc6_xml_v201.xsd'
NS='http://www.plcopen.org/xml/tc6_0201';XHTML='http://www.w3.org/1999/xhtml'
q=lambda a:f'{{{NS}}}{a}'
def add(par,tag,**kw):return E.SubElement(par,q(tag),**{k:str(v) for k,v in kw.items()})
def hashp(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Logic:
    def __init__(self,proj):
        self.proj=proj;self.types={**orig.inputs,**orig.outputs,**orig.locals_};self.ops=[];self.memo={}
    def const(self,val,typ):
        if typ=='BOOL':return 'TRUE' if val else 'FALSE'
        if typ=='REAL':return str(float(val))
        return str(int(val))
    def op(self,typ,kind,*args,out=None,label=''):
        k=(typ,kind,args)
        if out is None:
            if k in self.memo:return self.memo[k]
            out='ld_T'+str(len(self.ops)+1).zfill(3);self.types[out]=typ;self.memo[k]=out
        self.ops.append((typ,kind,args,out,label));return out
    def AND(self,*a):
        if len(a)==1:return a[0]
        return self.op('BOOL','AND',*a)
    def OR(self,*a):
        if len(a)==1:return a[0]
        return self.op('BOOL','OR',*a)
    def NOT(self,a):return self.op('BOOL','NOT',a)
    def cmp(self,kind,a,b):return self.op('BOOL',kind,a,b)
    def sel(self,typ,g,a,b):return self.op(typ,'SEL',g,a,b)
    def parse_condition(self,s):
        # Original stage conditions use AND of simple comparisons and a bare BOOL. Reject unsupported input.
        s=s.strip();pieces=re.split(r'\s+AND\s+',s)
        terms=[]
        for term in pieces:
            term=term.strip(' ()')
            m=re.fullmatch(r'([A-Za-z]+\w*)\s*(>=|<=|>|<|=)\s*(\d+(?:\.\d+)?)',term)
            if m:
                k,op,v=m.groups();typ=self.types[k];terms.append(self.cmp({'>=':'GE','<=':'LE','>':'GT','<':'LT','=':'EQ'}[op],k,self.const(float(v),typ)))
            else:assert self.types[term]=='BOOL';terms.append(term)
        return self.AND(*terms)
    def model(self):
        p=self.proj
        se=self.AND('xStart',self.NOT('xStartPrev'));re_=self.AND('xReset',self.NOT('xResetPrev'))
        ranges=[]
        for v,r in [('rSensorA',p['ar']),('rSensorB',p['br'])]:
            ranges += [self.cmp('GE',v,self.const(r[0],'REAL')),self.cmp('LE',v,self.const(r[1],'REAL'))]
        hard=self.OR(*[self.parse_condition(part) for part in re.split(r'\s+OR\s+',p['hard'])])
        healthy=self.AND('xSensorValid','xGuardOK',*ranges,self.NOT(hard))
        fault_path=self.OR('xFault',self.NOT(healthy))
        clear=self.AND(fault_path,re_,self.NOT('xStart'),healthy)
        start_mode=self.OR(self.cmp('EQ','iState','0'),self.cmp('EQ','iState','90'))
        enter=self.AND(self.NOT(fault_path),self.NOT('xStop'),start_mode,se,'xProcessReady')
        run=self.AND(self.NOT(fault_path),self.NOT('xStop'),self.NOT(start_mode))
        inc=self.op('DINT','ADD','iTicks','1')
        t=self.sel('DINT',self.cmp('LT','iTicks','1000000'),'iTicks',inc)
        # Substitute incremented snapshot for transition tests; all decisions use old state.
        transitions=[];timeout=[];old_active=[]
        for sid,_,o1,o2,demand,cond,target in p['states']:
            maincond=self.parse_condition(cond.replace('iTicks',t))
            old_is=self.cmp('EQ','iState',str(sid));old_active.append(old_is)
            active=self.AND(run,old_is);go=self.AND(active,maincond);transitions.append((go,str(target)))
            alt=None
            if p['name']=='AEROFLOW' and sid==20:alt=self.parse_condition(f'(rSensorA >= 4.0) AND ({t} >= 20)');transitions.append((self.AND(active,self.NOT(maincond),alt),'10'))
            if p['name']=='AEROFLOW' and sid==40:alt=self.parse_condition(f'(rSensorA <= 1.0) AND ({t} >= 10)');transitions.append((self.AND(active,self.NOT(maincond),alt),'30'))
            exempt=(p['name']=='AEROFLOW' and sid in (10,20)) or (p['name']=='DUSTGUARD' and sid==20)
            if not exempt:
                terms=[active,self.NOT(maincond),self.cmp('GE',t,str(p['timeout']))]
                if alt:terms.append(self.NOT(alt))
                timeout.append(self.AND(*terms))
        invalid_state=self.AND(run,self.NOT(self.OR(*old_active)))
        trip=self.OR(invalid_state,*timeout)
        nextfault=self.OR(self.AND(fault_path,self.NOT(clear)),trip)
        reset_state=self.OR(fault_path,'xStop',trip)
        nextstate='iState'
        for g,dest in transitions:nextstate=self.sel('INT',g,nextstate,dest)
        nextstate=self.sel('INT',enter,nextstate,'10')
        nextstate=self.sel('INT',reset_state,nextstate,'0')
        # On inactive state, preserve ticks unless enter/stop/fault as in original.
        ticks=self.sel('DINT',run,'iTicks',t)
        tick_reset=self.OR(reset_state,enter,*[g for g,_ in transitions])
        ticks=self.sel('DINT',tick_reset,ticks,'0')
        permit=self.AND(self.NOT(nextfault),'xGuardOK',self.NOT('xStop'))
        do1=[];do2=[];demand='0.0'
        for sid,_,o1,o2,value,_,_ in p['states']:
            match=self.AND(permit,self.cmp('EQ',nextstate,str(sid)))
            if o1:do1.append(match)
            if o2:do2.append(match)
            demand=self.sel('REAL',match,demand,self.const(value,'REAL'))
        commits=[('BOOL','xStartEdge',se),('BOOL','xResetEdge',re_),('BOOL','xFault',nextfault),('INT','iState',nextstate),('DINT','iTicks',ticks),('BOOL','xOutput1',self.OR(*do1) if do1 else 'FALSE'),('BOOL','xOutput2',self.OR(*do2) if do2 else 'FALSE'),('REAL','rDemandPct',demand),('BOOL','xComplete',self.cmp('EQ',nextstate,'90')),('BOOL','xStartPrev','xStart'),('BOOL','xResetPrev','xReset')]
        # all current output computations above are evaluated before commit.
        for typ,n,a in commits:self.op(typ,'COPY',a,out=n,label='Commit '+n)
    def xml(self):
        root=E.Element(q('project'),nsmap={None:NS,'xhtml':XHTML});add(root,'fileHeader',companyName='Virtual educational project',productName='Typed PLCopen LD review candidate',productVersion='1.0',creationDateTime='2027-01-01T00:00:00Z')
        ch=add(root,'contentHeader',name=self.proj['name']+'_LD_Review');ci=add(ch,'coordinateInfo')
        for a in ('fbd','ld','sfc'):add(add(ci,a),'scaling',x=1,y=1)
        ty=add(root,'types');add(ty,'dataTypes');pou=add(add(ty,'pous'),'pou',name='FB_'+self.proj['name'],pouType='functionBlock')
        inter=add(pou,'interface');groups=[('inputVars',orig.inputs),('outputVars',orig.outputs),('localVars',{k:v for k,v in self.types.items() if k not in orig.inputs and k not in orig.outputs})]
        for tag,vs in groups:
            d=add(inter,tag)
            for k,typ in vs.items():add(add(add(d,'variable',name=k),'type'),typ)
        ld=add(add(pou,'body'),'LD');idx=0
        def node(tag,x,y,**a):
            nonlocal idx
            idx+=1;n=add(ld,tag,localId=idx,**a);add(n,'position',x=x,y=y);return n
        def pin(n,ref,formal=None):
            cp=add(n,'connectionPointIn');a={'refLocalId':ref}
            if formal:a['formalParameter']=formal
            add(cp,'connection',**a)
        def coal(n,expr,refs,formal=None):
            c=node('coil',1600,n,negated='false',storage='none');cp=add(c,'connectionPointIn')
            for ref in refs:
                attrs={'refLocalId':ref}
                if formal:attrs['formalParameter']=formal
                add(cp,'connection',**attrs)
            add(c,'connectionPointOut');add(c,'variable').text=expr
            rr=node('rightPowerRail',1700,n);pin(rr,c.get('localId'))
        for j,(typ,kind,args,out,label) in enumerate(self.ops,1):
            y=j*360
            com=node('comment',0,y,width=1200,height=24);E.SubElement(add(com,'content'),f'{{{XHTML}}}xhtml').text=label or f'{j:03d} {out} = {kind}({", ".join(args)})'
            if kind in ('AND','OR','NOT','COPY') and typ=='BOOL' and not any(a in ('TRUE','FALSE') for a in args):
                l=node('leftPowerRail',0,y+70);add(l,'connectionPointOut',formalParameter='none')
                chains=[[a] for a in args] if kind=='OR' else [args]
                ends=[]
                for b,chain in enumerate(chains):
                    prev=l.get('localId')
                    for k,arg in enumerate(chain):
                        c=node('contact',100+140*k,y+70+30*b,negated='true' if kind=='NOT' else 'false',storage='none',edge='none');pin(c,prev);add(c,'connectionPointOut');add(c,'variable').text=arg;prev=c.get('localId')
                    ends.append(prev)
                coal(y+70,out,ends);continue
            inrefs=[]
            for k,arg in enumerate(args):
                n=node('inVariable',40,y+60+k*36,width=90,height=26);add(n,'connectionPointOut');add(n,'expression').text=arg;inrefs.append(n.get('localId'))
            blocktype='MOVE' if kind=='COPY' else kind
            b=node('block',400,y+50,typeName=blocktype,width=220,height=95,executionOrderId=j)
            ins=add(b,'inputVariables')
            pins=['G','IN0','IN1'] if kind=='SEL' else ['IN'] if kind=='COPY' else ['IN1','IN2']
            assert len(pins)==len(args),(kind,args)
            for name,ref in zip(pins,inrefs):pin(add(ins,'variable',formalParameter=name),ref)
            add(b,'inOutVariables');o=add(add(b,'outputVariables'),'variable',formalParameter='OUT');add(o,'connectionPointOut')
            if typ=='BOOL':coal(y+70,out,[b.get('localId')],'OUT')
            else:
                dst=node('outVariable',800,y+70,width=100,height=24);pin(dst,b.get('localId'),'OUT');add(dst,'expression').text=out
        add(add(root,'instances'),'configurations')
        return E.tostring(root,pretty_print=True,xml_declaration=True,encoding='UTF-8')
class Replay:
    # Parse exactly the rendered XML graph, independent from Logic ops. 
    def __init__(self,data):
        root=E.fromstring(data);E.XMLSchema(E.parse(str(SCHEMA))).assertValid(root)
        ld=root.find('.//'+q('LD'));self.nodes={n.get('localId'):n for n in ld};assert len(self.nodes)==len(ld)
        self.types={n.get('name'):E.QName(n.find(q('type'))[0]).localname for n in root.findall('.//'+q('interface')+'//'+q('variable'))}
        self.mem={k:(False if t=='BOOL' else 0) for k,t in self.types.items()}
        assert all(int(n.get('localId'))>0 for n in ld)
        for n in ld:
            for c in n.findall('.//'+q('connection')):assert c.get('refLocalId') in self.nodes
        self.targets=[n for n in ld if E.QName(n).localname in ('coil','outVariable')]
    def scan(self,i):
        self.mem.update(i)
        def value(s):return self.mem[s] if s in self.mem else True if s=='TRUE' else False if s=='FALSE' else float(s) if '.' in s else int(s)
        def refs(n):return [evalnode(c.get('refLocalId')) for c in n.findall(q('connectionPointIn')+'/'+q('connection'))]
        def evalnode(id):
            node=self.nodes[id];tag=E.QName(node).localname
            if tag=='leftPowerRail':return True
            if tag=='inVariable':return value(node.findtext(q('expression')))
            if tag=='contact':return any(refs(node)) and (not value(node.findtext(q('variable'))) if node.get('negated')=='true' else value(node.findtext(q('variable'))))
            assert tag=='block',tag
            args=[refs(v)[0] for v in node.findall(q('inputVariables')+'/'+q('variable'))];op=node.get('typeName')
            if op=='SEL':return args[2] if args[0] else args[1]
            if op=='MOVE':return args[0]
            if op=='ADD':return args[0]+args[1]
            return {'EQ':lambda a,b:a==b,'GE':lambda a,b:a>=b,'LE':lambda a,b:a<=b,'GT':lambda a,b:a>b,'LT':lambda a,b:a<b}[op](*args)
        for n in self.targets:
            tag=E.QName(n).localname;v=refs(n)
            if tag=='coil':self.mem[n.findtext(q('variable'))]=bool(any(v))
            else:assert len(v)==1;self.mem[n.findtext(q('expression'))]=v[0]
        return self.mem
def verify(p,data,d):
    original=orig.Ref
    comparisons=0;scans=0;episodes=0
    class Compare:
        def __init__(self,proj):
            nonlocal episodes
            self.r=original(proj);self.g=Replay(data);episodes+=1
        def step(self,a,b,start=False,stop=False,reset=False,guard=True,valid=True,ready=True):
            nonlocal comparisons,scans
            r=self.r.step(a,b,start,stop,reset,guard,valid,ready)
            g=self.g.scan(dict(rSensorA=a,rSensorB=b,xStart=start,xStop=stop,xReset=reset,xGuardOK=guard,xSensorValid=valid,xProcessReady=ready))
            v=(g['iState'],g['xFault'],g['xOutput1'],g['xOutput2'],g['rDemandPct'])
            assert v==r,(p['name'],v,r,scans)
            assert g['iTicks']==self.r.t and g['xStartPrev']==self.r.s0 and g['xResetPrev']==self.r.r0 and g['xComplete']==(self.r.i==90)
            scans+=1;comparisons+=9;return v
    orig.Ref=Compare
    try:n,k=orig.test(p,d)
    finally:orig.Ref=original
    with (d/'reference_trace.csv').open() as f:actual=list(csv.DictReader(f))
    with (OLD/p['name']/'reference_trace.csv').open() as f:expected=list(csv.DictReader(f))
    assert len(actual)==len(expected) and all(all((float(x[k])==float(y[k]) if k in ('time_s','sensor_A','sensor_B','state','demand_pct') else x[k]==y[k]) for k in x) for x,y in zip(actual,expected)),(p['name'],'archived numeric trace differs')
    assert (d/'reference_tests.csv').read_text()==(OLD/p['name']/'reference_tests.csv').read_text()
    return dict(original_directed=n,original_invariant_assertions=k,actual_ld_scans=scans,reference_output_comparisons=comparisons,episodes=episodes,archived_trace_rows=len(actual),archived_trace_exact=True,native='NOT RUN')
def main():
    results=[]
    for p in orig.projects:
        name=p['name'];d=ROOT/name;d.mkdir(exist_ok=True)
        old=OLD/name
        assert orig.st_for(p)==(old/'FB_Implementation.st').read_text(),'original source mismatch'
        logic=Logic(p);logic.model();data=logic.xml()
        # Native import is not validated; this is a generic typed LD review candidate.
        (d/'PLCopen_Typed_LD_Review.xml').write_bytes(data)
        qa=verify(p,data,d)
        qa.update(project=name,networks=len(logic.ops),ld_schema='PASS',original_st_sha256=hashp(old/'FB_Implementation.st'),original_plcopen_st_sha256=hashp(old/'PLCopen_ST.xml'))
        for filename in ('FB_Declaration.txt','FB_Implementation.st','PLCopen_ST.xml','HMI_Tag_Map.csv'):
            shutil.copy2(old/filename,d/('Original_'+filename))
        (d/'QA.json').write_text(json.dumps(qa,indent=2));results.append(qa)
        with (d/'Typed_Network_Register.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['network','type','function','arguments','destination','title'])
            for j,(typ,k,args,out,label) in enumerate(logic.ops,1):w.writerow([j,typ,k,';'.join(args),out,label])
        (d/'README.md').write_text(f'# {name}: typed PLCopen LD alternative\n\nGeneric PLCopen LD body using actual contacts/coils plus IEC function boxes (comparators, ADD, SEL, MOVE) for typed arithmetic/data flow. Source logic graph independently evaluated against original reference implementation and archived reference tests/trace. Original ST preserved unchanged. No physical control or native CODESYS import/build/runtime verified. CODESYS handling of generic LD typed data boxes/output pins requires native verification, potentially conversion to native editor-supported box syntax. No claim of full native all-Ladder completion.\n')
        print(qa,flush=True)
    (ROOT/'QA_Summary.json').write_text(json.dumps(results,indent=2))
    (ROOT/'README.md').write_text('# Five alternate typed LD review candidates\n\nSource-derived virtual educational projects, all original ST files preserved. Every native import/build/runtime/HMI remains NOT RUN. Typed function boxes in PLCopen LD XML are schema valid, not a guarantee of native CODESYS compatibility. Import only into isolated virtual copies; validate each comparator/SEL/MOVE and scan order against original input/output traces.\n')
    paths=sorted(x for x in ROOT.rglob('*') if x.is_file() and x.name!='SHA256SUMS.txt' and x.suffix!='.zip')
    (ROOT/'SHA256SUMS.txt').write_text(''.join(hashp(x)+'  '+str(x.relative_to(ROOT))+'\n' for x in paths))
    zpath=ROOT/'Historical_Five_Typed_LD_Review.zip'
    with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
        for x in paths+[ROOT/'SHA256SUMS.txt']:z.write(x,x.relative_to(ROOT))
    with zipfile.ZipFile(zpath) as z:assert not z.testzip();assert all(hashlib.sha256(z.read(str(x.relative_to(ROOT)))).hexdigest()==hashp(x) for x in paths)
    print('FINAL',zpath.stat().st_size,hashp(zpath))
if __name__=='__main__':main()
