#!/usr/bin/env python3
"""SalvageCars.com State Guidance audit, v1.0.2 (local-font support, Phase 1C).
Python 3.8+, standard library only. Read-only HTML and local font-asset inspection; no network.
Run from project root: python3 audit_state_guidance.py --state montana
Full audit: python3 audit_state_guidance.py
Compare: --compare-with state-audit-reports/<run>/all-findings.csv
Static heuristics do not establish computed CSS, legal accuracy, accessibility,
source currency or JavaScript runtime behavior. Unknown patterns require review.
Reports are written outside public. Exit 0 = completed, not necessarily clean.
"""
import argparse, csv, re, sys, datetime, calendar
from pathlib import Path
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, urljoin
VERSION='1.0.2'
NAMES='Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|District of Columbia|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming'.split('|')
STATES={n.lower().replace(' ','-'):n for n in NAMES}
JOURNEYS={'can-my-vehicle-be-rebuilt':'can-this-vehicle-return-to-the-road','title-brands':'state-terminology','vehicle-inspections':'inspections-and-verification','back-on-the-road':'how-to-get-it-back-on-the-road','out-of-state-vehicles':'out-of-state-vehicles','selling-or-transferring':'selling-a-rebuilt-vehicle','before-buying':'before-you-buy'}
P1='SalvageCars.com provides general educational information to help you understand salvage vehicles and find the government agencies and official resources responsible for applicable requirements.'
P2START='This information is not legal advice and is not a substitute for guidance from '
P2END='Requirements can change and depend on the particular vehicle and transaction. Always verify current requirements with the appropriate government agency before buying, rebuilding, selling, titling, or registering a salvage vehicle.'
FIELDS=['state','file','line','rule','classification','observed','expected']
LOCATION=['column','section','element','affected_count','locations']
VOID=set('area base br col embed hr img input link meta param source track wbr'.split())
def norm(s): return ' '.join(s.split())
class Node:
    def __init__(self,tag,attrs,line,parent=None): self.tag=tag; self.a=dict(attrs); self.line=line; self.parent=parent; self.children=[]
    def walk(self,tag=None):
        for c in self.children:
            if isinstance(c,Node):
                if tag is None or c.tag==tag: yield c
                yield from c.walk(tag)
    def text(self): return norm(''.join(c.text() if isinstance(c,Node) else c for c in self.children))
    def classes(self): return {c.lstrip('!').replace(':!',':') for c in self.a.get('class','').split()}
class Parser(HTMLParser):
    def __init__(self,s):
        super().__init__(convert_charrefs=True); self.root=Node('root',[],1); self.stack=[self.root]; self.feed(s); self.close()
    def handle_starttag(self,t,a):
        n=Node(t,a,self.getpos()[0],self.stack[-1]); n.column=self.getpos()[1]+1; self.stack[-1].children.append(n)
        if t not in VOID: self.stack.append(n)
    def handle_startendtag(self,t,a):
        self.handle_starttag(t,a)
        if t not in VOID: self.handle_endtag(t)
    def handle_endtag(self,t):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i].tag==t: self.stack=self.stack[:i]; break
    def handle_data(self,d): self.stack[-1].children.append(d)
def first(n,t): return next(n.walk(t),None)
def gov(url):
    h=(urlsplit(url).hostname or '').lower(); p=urlsplit(url).path
    return h.endswith('.gov') or bool(re.search(r'\.state\.[a-z]{2}\.us$',h)) or (h=='intercom.help' and p.startswith('/service-oklahoma/')) or (h in ('vt-avip.com','www.vt-avip.com') and p.startswith('/VTPublicWeb/'))
def section(root,pattern):
    for h in root.walk('h2'):
        if re.search(pattern,h.text(),re.I):
            n=h.parent
            while n and n.tag not in ('section','aside','article'): n=n.parent
            return n if n and n.tag!='article' else h.parent
    return None
def cssrules(s):
    return '\n'.join(re.findall(r'<style\b[^>]*>(.*?)</style>',s,re.S|re.I))

# Limited source-level CSS matching, not a browser cascade. Unsupported selectors
# and external stylesheets are not inferred by general style checks. Evaluate representative widths.
def matches(n, selector):
    parts=re.sub(r'\s*>\s*',' > ',selector.strip()).split()
    def simple(node, token):
        if not node or not re.fullmatch(r'(?:[\w-]+|\*)?(?:[.#][\w-]+)*',token): return False
        tag=re.match(r'^[\w-]+',token)
        return (not tag or node.tag==tag[0]) and all(node.a.get('id')==v if k=='#' else v in node.classes() for k,v in re.findall(r'([.#])([\w-]+)',token))
    def rec(node,i):
        if i<0: return True
        if not simple(node,parts[i]): return False
        if i==0: return True
        if parts[i-1]=='>': return rec(node.parent,i-2)
        parent=node.parent
        while parent:
            if rec(parent,i-1): return True
            parent=parent.parent
        return False
    return bool(parts) and rec(n,len(parts)-1)

UTIL={'text-blue-700':('color','#1d4ed8'),'text-blue-800':('color','#1e40af'),'font-semibold':('font-weight','600'),'font-bold':('font-weight','700'),'underline':('text-decoration','underline'),'no-underline':('text-decoration','none'),'underline-offset-4':('text-underline-offset','4px'),'leading-7':('line-height','28px'),'leading-6':('line-height','24px'),'mt-4':('margin-top','16px'),'mt-3':('margin-top','12px'),'block':('display','block'),'flex':('display','flex')}
for size in (14,15,16,18,22,24,26,30): UTIL[f'text-[{size}px]']=('font-size',f'{size}px')
UTIL['leading-[1.65]']=('line-height','1.65')
def css_value(n,prop,css,width=1024,hover=False):
    candidates=[]
    def add(value,rank,origin):
        important='!important' in value; value=value.replace('!important','').strip().lower()
        candidates.append(((int(important),)+rank,value,origin))
    def declarations(body,rank,origin):
        for d in body.split(';'):
            k,sep,v=d.partition(':'); k=k.strip()
            if sep and k==prop: add(v,rank,origin)
            elif sep and k=='margin' and prop=='margin-top' and v.split(): add(v.split()[0]+(' !important' if '!important' in v else ''),rank,origin)
    def scan(text):
        for m in re.finditer(r'([^{}]+)\{([^{}]*)\}',text):
            if prop=='font-family' and 'font-family' not in m[2]: continue
            for sel in m[1].split(','):
                sel=sel.strip(); ishover=sel.endswith(':hover')
                if ishover and not hover: continue
                base=sel[:-6] if ishover else sel
                if matches(n,base): declarations(m[2],(0,base.count('#'),base.count('.')+int(ishover),len(re.findall(r'\b\w+\b',base)),m.start()),sel)
    text=re.sub(r'/\*.*?\*/','',css,flags=re.S)
    # Supported simple media blocks; other at-rules are not treated as unconditional.
    def media(m):
        cond=m[1]; limits=re.findall(r'(min|max)-width\s*:\s*(\d+)px',cond)
        if limits and all(width>=int(v) if k=='min' else width<=int(v) for k,v in limits): return m[2]
        return ''
    text=re.sub(r'@media\s*([^{}]+)\{((?:[^{}]*\{[^{}]*\})*\s*)\}',media,text)
    scan(text)
    for raw in n.a.get('class','').split():
        token=raw.replace(':!',':').lstrip('!'); active=True; rank=0
        if token.startswith('md:'): active=width>=768; token=token[3:]; rank=1
        if token.startswith('hover:'): active=active and hover; token=token[6:]; rank+=2
        if active and token in UTIL and UTIL[token][0]==prop: add(UTIL[token][1]+(' !important' if '!' in raw else ''),(0,0,1+rank,0,100000),'utility '+raw)
    declarations(n.a.get('style',''),(1,0,0,0,0),'inline style')
    if candidates:
        _,v,o=max(candidates); return v,o
    if prop in ('font-size','line-height','font-weight','color','font-family') and n.parent: return css_value(n.parent,prop,css,width,hover)
    return '', 'unresolved'

# Font-only inspection of linked, local CSS. General CSS heuristics above
# intentionally remain unchanged. This checks declarations and file signatures,
# not actual font decoding or browser cascade.
def font_asset(public, base, href):
    try:
        u=urlsplit(href)
        if u.scheme or u.netloc or not u.path: return None
        resolved=urlsplit(urljoin('/'+base.relative_to(public).as_posix(),href))
        p=(public/unquote(resolved.path).lstrip('/')).resolve()
        return p if public in p.parents and p.is_file() else None
    except (OSError,ValueError): return None

def fallback_stack(value):
    return bool(re.search(r'(?:^|,)\s*(?:system-ui|sans-serif|serif|monospace)\s*(?:,|$)',value,re.I))

def inter_first(value):
    return value.split(',')[0].strip().strip('"\'').lower()=='inter'

def local_font_css(root,public,path,cache):
    # Only unconditional, linked stylesheets. Do not fetch external resources.
    sheets=[]
    for link in root.walk('link'):
        if 'stylesheet' not in link.a.get('rel','').lower().split() or 'disabled' in link.a: continue
        if link.a.get('media','').strip().lower() not in ('','all'): continue
        p=font_asset(public,path,link.a.get('href',''))
        if p is None or p.suffix.lower()!='.css': continue
        if p not in cache:
            try:
                css=re.sub(r'/\*.*?\*/','',p.read_text(encoding='utf-8'),flags=re.S)
                faces=[]
                for match in re.finditer(r'@font-face\s*\{([^{}]*)\}',css,re.I):
                    d=dict((k.strip().lower(),v.strip()) for k,sep,v in (x.partition(':') for x in match[1].split(';')) if sep)
                    if not inter_first(d.get('font-family','')): continue
                    urls=re.findall(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)',d.get('src',''),re.I)
                    valid=bool(urls) and d.get('font-style','normal')=='normal' and d.get('font-display','')=='swap'
                    for url in urls:
                        asset=font_asset(public,p,url.strip())
                        try:
                            with asset.open('rb') as file: signature=file.read(4)
                            valid=valid and asset.suffix.lower()=='.woff2' and signature==b'wOF2' and asset.stat().st_size>48
                        except (AttributeError,OSError): valid=False
                    # The shared variable font must cover the site's common
                    # normal weights, and at least one face must cover Latin.
                    w=d.get('font-weight','').split()
                    valid=valid and len(w)==2 and all(x.isdigit() for x in w) and int(w[0])<=400 and int(w[1])>=800
                    ranges=d.get('unicode-range','').lower().split(',')
                    def covers_ascii(r):
                        m=re.fullmatch(r'u\+([0-9a-f?]+)(?:-([0-9a-f]+))?',r.strip())
                        if not m: return False
                        low=int(m[1].replace('?','0'),16)
                        high=int((m[2] or m[1]).replace('?','f'),16)
                        return low<=0x41 and high>=0x7a
                    latin=not d.get('unicode-range') or any(covers_ascii(r) for r in ranges)
                    faces.append((valid,latin))
                cache[p]=(css,faces)
            except (OSError,UnicodeError): cache[p]=('',[])
        sheets.append(cache[p])
    faces=[face for _,entries in sheets for face in entries]
    return '\n'.join(css for css,_ in sheets), bool(faces) and all(valid for valid,_ in faces) and any(latin for _,latin in faces)


def equivalent(v,w):
    if v==w: return True
    if v.endswith('rem') and w.endswith('px'):
        try: return float(v[:-3])*16==float(w[:-2])
        except ValueError: pass
    return False

def fee_amounts(text):
    # Exempt only explicit value-threshold phrases immediately governing an amount.
    result=[]
    for m in re.finditer(r'\$\s*\d[\d,.]*',text):
        prefix=text[max(0,m.start()-140):m.start()]
        # Conservative: fee language anywhere in the same sentence prevents exemption.
        left=list(re.finditer(r'[.!?]\s+',text[:m.start()]))
        start=left[-1].end() if left else 0
        right=re.search(r'[.!?]\s+',text[m.end():])
        end=m.end()+right.start() if right else len(text)
        context = re.sub(r'\b(?:estimated\s+)?(?:vehicle\s+)?repair costs?\b', '', text[start:end], flags=re.I)
        if re.search(r'\b(?:fees?|costs?|costing|charges?|charged|pay|payment|payable|priced)\b',context,re.I):
            result.append(m[0]); continue
        if not re.search(r'(?:fair market value|vehicle[- ]value threshold|vehicle value|vehicles? valued)\s*(?:(?:was|is|of|had been)\s+)?(?:(?:at least|above|below|more than|less than|exceeds?|equal to)\s+)?$',prefix,re.I): result.append(m[0])
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--public',type=Path,default=Path('public')); ap.add_argument('--output',type=Path,default=Path('state-audit-reports')); ap.add_argument('--state',choices=STATES); ap.add_argument('--compare-with',type=Path); ap.add_argument('--version',action='version',version=VERSION); a=ap.parse_args()
    public=a.public.resolve(); out=a.output.resolve()
    if not public.is_dir(): ap.error('public directory not found')
    if out==public or public in out.parents: ap.error('reports must be outside public')
    findings=[]; inventory=[]; cache={}; font_cache={}; selected=[a.state] if a.state else list(STATES)
    def load(p):
        if p not in cache: cache[p]=Parser(p.read_text(encoding='utf-8')).root
        return cache[p]
    def emit(rule,level,obs,exp,n=None):
        ancestor=n
        while ancestor and not ancestor.a.get('id'): ancestor=ancestor.parent
        col=getattr(n,'column','') if n else ''; sec=ancestor.a['id'] if ancestor else ''
        findings.append(dict(state=slug,file=str(path.relative_to(public)),line=n.line if n else '',rule=rule,classification=level,observed=obs,expected=exp,column=col,section=sec,element=n.tag if n else '',affected_count=1,locations=f'{n.line}:{col} #{sec}' if n else ''))
    def check(ok,rule,obs,exp,n=None,level='ERROR'):
        if not ok: emit(rule,level,obs,exp,n)
    def local_ok(href,base):
        u=urlsplit(urljoin('/'+str(base.relative_to(public)),href)); p=(public/unquote(u.path).lstrip('/')).resolve()
        if p!=public and public not in p.parents: return False
        if p.is_dir(): p=p/'index.html'
        if not p.is_file(): return False
        return not u.fragment or (p.suffix=='.html' and any(n.a.get('id')==unquote(u.fragment) for n in load(p).walk()))
    for slug in selected:
        path=public/'states'/slug/'index.html'; name=STATES[slug]
        if not path.is_file(): emit('page.present','ERROR','Missing','State page'); continue
        try: root=load(path); raw=path.read_text(encoding='utf-8')
        except (OSError,UnicodeError) as e: emit('page.read','ERROR',str(e),'Readable UTF-8 HTML'); continue
        css=cssrules(raw); title=first(root,'title'); h1=list(root.walk('h1')); expected=name+' Salvage Vehicle Guidance'
        check(title and title.text()==expected+' | SalvageCars.com','title',title.text() if title else 'Missing',expected+' | SalvageCars.com',title)
        check(len(h1)==1 and h1[0].text()==expected,'h1',str([n.text() for n in h1]),expected,h1[0] if h1 else None)
        check(any(n.a.get('name')=='description' and n.a.get('content') for n in root.walk('meta')),'meta.description','Missing','Nonempty description')
        ids=Counter(n.a['id'] for n in root.walk() if n.a.get('id'))
        for k,v in ids.items(): check(v==1,'id.duplicate',f'{k}: {v}','Unique ID')
        header=first(root,'header'); footer=first(root,'footer'); article=first(root,'article') or root
        for tag,n in [('header',header),('footer',footer)]: check(n is not None,tag+'.present','Missing',tag)
        for label,n,links in [('header',header,['/','/guides/','/#state-guidance']),('footer',footer,['/vision/','/architecture/','/privacy/','/terms/'])]:
            if n:
                actual={x.a.get('href') for x in n.walk('a')}
                for href in links: check(href in actual,label+'.link','Missing '+href,href,n)
        check(footer and any('data-privacy-choices' in n.a for n in footer.walk('a')),'privacy.control','Missing','Privacy Choices')
        check(any(n.a.get('src')=='/assets/js/privacy-consent.js' for n in root.walk('script')),'privacy.script','Missing','Shared consent script')
        bread=next((n for n in root.walk('nav') if n.a.get('aria-label','').lower()=='breadcrumb'),None)
        check(bread is not None,'breadcrumb.label','Missing labeled nav','Breadcrumb nav')
        if bread: check({'/','/#state-guidance'}<={n.a.get('href') for n in bread.walk('a')},'breadcrumb.links',bread.text(),'Home and State Guidance links',bread)
        if h1: check(any(n.tag=='p' and n.text() for n in h1[0].parent.walk()),'lead','Missing adjacent lead','Introductory paragraph',h1[0])
        font_nodes=[first(root,'body') or root, article]+list(article.walk('p'))
        local_css, local_faces=local_font_css(root,public,path,font_cache)
        # Preserve the original remote/inline checks when no local CSS is linked.
        # For the local release, inspect the computed-like source pattern only
        # for font-family, not any other rules.
        font_css=local_css+'\n'+css if local_css else css
        font_stacks=[css_value(n,'font-family',font_css)[0] for n in font_nodes]
        local_inter=local_faces and all(inter_first(v) for v in font_stacks)
        legacy_inter='Inter' in raw and ('fonts.googleapis.com/css' in raw or '@font-face' in raw)
        if not (local_inter or legacy_inter): emit('font.inter','REVIEW','Inter not detected','Inter font stack/loading')
        if any(not fallback_stack(v) for v in font_stacks): emit('font.fallback','REVIEW','Fallback stack not established for all sampled text','Applicable generic or system font fallback')
        if 'max-w-3xl' not in raw: emit('width.reading','REVIEW','Utility not detected','Equivalent reading width')
        if 'focus-visible' not in raw: emit('focus','REVIEW','Focus rule not detected','Visible focus indicator')
        summary=section(article,r'^what you should know'); disclaimer=section(article,r'^about this guidance'); sources=section(article,r'^official .*sources|^official sources'); nxt=section(article,r'^what should i do next')
        for key,n in [('summary',summary),('disclaimer',disclaimer),('sources',sources),('next',nxt)]: check(n is not None,key+'.present','Missing','Required section')
        def style(n,rule,token,expected):
            base=token.removeprefix('md:') if sys.version_info >= (3,9) else (token[3:] if token.startswith('md:') else token)
            if base in UTIL:
                prop,w=UTIL[base]; width=1024 if token.startswith('md:') else 375
                v,_=css_value(n,prop,css,width)
                ok=equivalent(v,w)
            else: ok=token in n.classes()
            if not ok: emit(rule,'REVIEW','Classes: '+n.a.get('class',''),expected+' (verify equivalent CSS)',n)
        if summary:
            check(not list(summary.walk('ul')) and not list(summary.walk('ol')),'summary.prose','List detected','Prose paragraphs',summary)
            surface=next((n for n in [summary]+list(summary.walk('div')) if any(c.startswith('bg-') for c in n.classes())),summary)
            if 'bg-white' not in surface.classes(): emit('summary.background','ERROR' if any(c.startswith('bg-') for c in surface.classes()) else 'REVIEW',surface.a.get('class','No explicit background'),'White surface',surface)
            for tok in ['rounded-md','border-slate-200','p-6']: style(surface,'summary.surface',tok,tok)
            h=first(summary,'h2')
            if h:
                for tok in ['text-[24px]','md:text-[26px]']: style(h,'summary.heading',tok,tok)
            for p in summary.walk('p'):
                if p.text() and not (first(p,'a') and p.text()==first(p,'a').text()):
                    for tok in ['text-[18px]','leading-[1.65]']: style(p,'summary.body',tok,tok)
            if 'mt-12' in summary.classes(): emit('summary.margin','REVIEW','mt-12','No additional top margin',summary)
        if disclaimer:
            ps=list(disclaimer.walk('p')); texts=[p.text() for p in ps]
            check(len(ps)==2,'disclaimer.count',str(len(ps)),'2 paragraphs',disclaimer)
            check(bool(texts) and texts[0]==P1,'disclaimer.p1',texts[0] if texts else 'Missing',P1,disclaimer)
            check(len(texts)==2 and texts[1].startswith(P2START) and texts[1].endswith(P2END),'disclaimer.p2',' | '.join(texts[1:]),P2START+'[agency names]. '+P2END,disclaimer)
            for tok in ['bg-white','rounded-md','border-slate-200','p-6','mt-12']: style(disclaimer,'disclaimer.surface',tok,tok)
            h=first(disclaimer,'h2')
            if h:
                for tok in ['text-[22px]','font-bold']: style(h,'disclaimer.heading',tok,tok)
            for i,p in enumerate(ps):
                for tok in ['text-[16px]','leading-7','mt-4' if i==0 else 'mt-3']: style(p,'disclaimer.style',tok,tok)
        def inside(n,ancestor):
            while n:
                if n is ancestor: return True
                n=n.parent
            return False
        links=list(article.walk('a')); contextual=[]
        for n in links:
            href=n.a.get('href',''); external=href.startswith(('https://','http://'))
            if external and gov(href):
                check(n.a.get('referrerpolicy')=='no-referrer','link.referrer',href,'no-referrer',n)
                if not any(inside(n,x) for x in [sources,nxt,disclaimer] if x): contextual.append(n)
            if external and not gov(href): emit('link.domain','REVIEW',href,'Official source or approved exception',n)
            if href and not external and not href.startswith(('mailto:','tel:','javascript:','//')):
                check(local_ok(href,path),'link.internal',href,'Existing local destination',n)
            if not inside(n,nxt) and (external or href.startswith('/')):
                issues=[]; origins=[]
                for prop,w in [('color','#1d4ed8'),('font-weight','600'),('text-decoration','underline'),('text-underline-offset','4px')]:
                    v,o=css_value(n,prop,css); origins.append(o)
                    if not equivalent(v,w): issues.append(f'{prop}: {v or "unresolved"} (expected {w})')
                v,o=css_value(n,'color',css,hover=True)
                if v!='#1e40af': issues.append('hover color: '+(v or 'unresolved')+' (expected #1e40af)'); origins.append(o)
                if issues: emit('link.style','REVIEW','; '.join(issues)+' | '+', '.join(sorted(set(origins))),'Approved inline link styling',n)
        check(bool(contextual),'link.contextual','No contextual government links','Useful official links in explanatory content')
        if sources:
            sl=list(sources.walk('a')); check(bool(sl),'sources.empty','No links','Official source entries',sources)
            for n in sl:
                row=n.parent
                desc=norm(row.text().replace(n.text(),'',1))
                if not desc and row.parent and len(list(row.parent.walk('a')))==1: desc=norm(row.parent.text().replace(n.text(),'',1))
                check(bool(desc),'sources.description',n.text(),'Source description',n)
        if nxt:
            check(bool(list(nxt.walk('a'))),'next.empty','No actions','Useful next actions',nxt)
            for n in nxt.walk('a'):
                if css_value(n,'display',css)[0] not in ('block','flex','grid') or not (list(n.walk('span')) or list(n.walk('small')) or list(n.walk('p'))): emit('next.clickarea','REVIEW',n.text(),'Full row preferred',n)
        for key,pattern in [('terminology',r'terminology|title brands'),('eligibility',r'return to the road|can .*rebuilt'),('process',r'back on the road|back on.*road|rebuilding process'),('inspection',r'inspection|verification'),('documents',r'documents|forms|documentation'),('buying',r'before buying|before you buy|before.*purchase'),('out-of-state',r'another state|out.of.state|outside'),('selling',r'sell|transfer')]:
            if not section(article,pattern): emit('content.'+key,'REVIEW','No matching section heading','Confirm content covered where applicable')
        paras=list(article.walk('p')); seen=set(); last=[]
        for p in paras:
            t=p.text()
            if len(t)>60 and t in seen: emit('text.duplicate','REVIEW',t,'Distinct useful content',p)
            seen.add(t)
            if re.search(r'\blast reviewed\s*:',t,re.I): last.append(p)
            for rule,pat in [('fee.amount',r'\$\s*\d[\d,.]*'),('fee.free',r'\b(?:free of charge|no (?:inspection )?fee|(?:inspection|service)[^.]{0,80}\b(?:is|are) free)\b'),('phone',r'\b(?:\(?\d{3}\)?[-. ]+)\d{3}[-. ]\d{4}\b'),('address',r'\b(?:P\.?\s*O\.?\s*Box\s+\d+|\d+\s+[A-Za-z ]{2,40}\s(?:Street|Avenue|Road|Boulevard|Drive)\b)')]:
                if (fee_amounts(t) if rule=='fee.amount' else re.search(pat,t,re.I)): emit(rule,'REVIEW',t,'Avoid volatile fee/office details; verify context',p)
            standalone=first(p,'a') and p.text()==first(p,'a').text()
            # Require a document section and a distinct title sibling in a row.
            docsection=section(article,r'documents|forms|documentation')
            siblings=[x for x in p.parent.children if isinstance(x,Node)] if p.parent else []
            formdesc=bool(docsection and inside(p,docsection) and len(siblings)==2 and siblings[-1] is p and siblings[0].tag in ('a','span','strong','h3','h4') and css_value(siblings[0],'font-weight',css)[0] in ('600','700','bold'))
            if formdesc and not all(equivalent(css_value(p,k,css)[0],v) for k,v in [('font-size','15px'),('line-height','24px')]): emit('document.description.style','REVIEW',p.a.get('class',''),'15px / 24px document description',p)
            if not standalone and not formdesc and not any(inside(p,x) for x in [summary,disclaimer,sources,nxt] if x) and len(t)>70:
                if not all(equivalent(css_value(p,k,css)[0],v) for k,v in [('font-size','18px'),('line-height','1.65')]): emit('body.type','REVIEW',p.a.get('class','No explicit utility'),'18px / 1.65 or equivalent CSS',p)
        for parent in article.walk():
            prev=None
            for child in parent.children:
                if not isinstance(child,Node): continue
                aa=list(child.walk('a')) if child.tag=='p' else []
                href=aa[0].a.get('href') if len(aa)==1 and child.text()==aa[0].text() else None
                if href and href==prev: emit('link.consecutive','REVIEW',href,'Avoid redundant consecutive links',child)
                prev=href
        if not last: last=[n for n in article.walk() if n.tag in ('div','small','span') and re.fullmatch(r'Last reviewed:\s*[A-Za-z]+\s+(?:\d{1,2},?\s+)?\d{4}',n.text(),re.I) and not any(re.search(r'Last reviewed:',c.text(),re.I) for c in n.walk())]
        check(len(last)==1,'date.present',str(len(last)),'One Last reviewed date')
        for p in last:
            m=re.fullmatch(r'Last reviewed:\s*([A-Za-z]+)\s+(?:(\d{1,2}),?\s+)?(\d{4})',p.text(),re.I)
            try:
                if not m: raise ValueError()
                month=list(calendar.month_name).index(m[1].capitalize()); d=datetime.date(int(m[3]),month,int(m[2] or 1)); check(d<=datetime.date.today(),'date.future',p.text(),'Not future',p)
                if m[2]: emit('date.day','REVIEW',p.text(),'Month and year',p)
                emit('date.age','INFO',p.text(),'Retain unless substantively reviewed',p)
            except ValueError: emit('date.invalid','ERROR',p.text(),'Valid month and year',p)
        inventory.append(dict(state=slug,file=str(path.relative_to(public)),ids=len(ids),contextual_links=len(contextual),official_links=len(list(sources.walk('a'))) if sources else 0,disclaimer_paragraphs=len(list(disclaimer.walk('p'))) if disclaimer else 0,last_reviewed='; '.join(p.text() for p in last)))
    # Parse the known static journey mapping patterns; never execute JS.
    checked=0; unresolved=0
    for journey,default in JOURNEYS.items():
        path=public/'questions'/journey/'index.html'; slug='SITE'
        if not path.is_file(): emit('journey.file','ERROR','Missing',journey); continue
        raw=path.read_text(encoding='utf-8'); root=load(path); options={n.a.get('value') for n in root.walk('option')}; scripts='\n'.join(n.text() for n in root.walk('script'))
        mapping={}
        for obj in re.findall(r'const\s+\w+\s*=\s*\{([^{}]*)\}',scripts):
            mapping.update({k:v.lstrip('#') for k,v in re.findall(r"['\"]([a-z-]+)['\"]\s*:\s*['\"]([^'\"]+)['\"]",obj)})
        sets=re.findall(r'new Set\(\[([^\]]*)\]\)',scripts)
        alt=set(re.findall(r"['\"]([a-z-]+)['\"]",sets[0])) if sets else set()
        recognized='window.location.assign' in scripts and default in scripts and '/states/' in scripts
        for slug in selected:
            if slug not in options: emit('journey.option','ERROR','Missing state option',slug); continue
            if not recognized: unresolved+=1; emit('journey.pattern','REVIEW',journey,'Recognized static mapping; manually verify'); continue
            anchor=mapping.get(slug,default)
            if journey=='out-of-state-vehicles':
                if slug in alt: anchor='what-if-the-vehicle-comes-from-another-state'
                if slug in ('alabama','mississippi') and 'out-of-state-repairs' in scripts: anchor='out-of-state-repairs'
            if journey=='selling-or-transferring' and slug in alt: anchor='what-should-i-know-if-i-later-sell-or-transfer-the-vehicle'
            href='/states/'+slug+'/#'+anchor; checked+=1
            check(local_ok(href,path),'journey.target',href,'Existing state anchor')
    unique={}
    for r in findings:
        k=tuple(r[x] for x in FIELDS if x!='line') if r['classification']=='REVIEW' else tuple(r[x] for x in FIELDS)
        if k in unique:
            unique[k]['affected_count']+=1
            unique[k]['locations']+='; '+r['locations']
        else: unique[k]=r
    findings=list(unique.values())
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'); dest=out/stamp; dest.mkdir(parents=True)
    def write(name,rows,fields):
        with (dest/name).open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    write('all-findings.csv',findings,FIELDS+LOCATION); write('review-findings.csv',[r for r in findings if r['classification']!='INFO'],FIELDS+LOCATION)
    write('page-inventory.csv',inventory,['state','file','ids','contextual_links','official_links','disclaimer_paragraphs','last_reviewed'])
    if a.compare_with:
        with a.compare_with.open(encoding='utf-8-sig',newline='') as f: old=list(csv.DictReader(f))
        key=lambda r: tuple(r[k] for k in FIELDS if k!='line')
        before=Counter(key(r) for r in old if r['state'] in selected or r['state']=='SITE'); after=Counter(key(r) for r in findings)
        rows=[]
        for k in sorted(before.keys()|after.keys()):
            rows.append(dict(zip([x for x in FIELDS if x!='line'],k),previous=before[k],current=after[k],change='UNCHANGED' if before[k]==after[k] else 'ADDED' if not before[k] else 'REMOVED' if not after[k] else 'COUNT_CHANGED'))
        write('comparison.csv',rows,[x for x in FIELDS if x!='line']+['previous','current','change'])
    counts=Counter(r['classification'] for r in findings)
    report=f'Version: {VERSION}\nScope: {a.state or "all"}\nPages read: {len(inventory)}/{len(selected)}\nJourney mappings checked: {checked}/{7*len(selected)}\nUnresolved mapping patterns: {unresolved}\n'+''.join(f'{k}: {counts[k]}\n' for k in ['ERROR','REVIEW','INFO'])+'Network requests: 0\nSource-level heuristics only; review uncertain CSS and editorial findings.\n'
    (dest/'summary.txt').write_text(report,encoding='utf-8'); print(report+'Reports: '+str(dest))
if __name__=='__main__': main()
