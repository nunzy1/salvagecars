#!/usr/bin/env python3
"""SalvageCars External Link Audit 2.0.2 — 2026-11-29
Revision history: 1.0 initial inventory/GET audit; 2.0 adds standards checks,
selective retries, detailed errors, comparison and manual review records.
2.0.1 separates malformed reference findings from valid shared destinations.
2.0.2 adds offline comparison of two complete live reports.
Python 3.8+; standard library only. Save outside public/ and run from project root.
Examples:
  python3 audit_external_links.py --help
  python3 audit_external_links.py --inventory-only
  python3 audit_external_links.py --retries 1
  python3 audit_external_links.py --retry-from link-audit-reports/RUN/review-links.csv
  python3 audit_external_links.py --compare-with link-audit-reports/RUN/all-links.csv
  python3 audit_external_links.py --manual-review manual-review.csv
  python3 audit_external_links.py --compare-only NEW/all-links.csv --compare-with OLD/all-links.csv
Comparison-only requires each original sibling summary.txt to verify completeness.
It writes comparison.csv and summary.txt only, without scanning HTML or networking.
Removed URLs are inventory changes, not broken-link findings.
Options may be combined. --public and --output select directories; --timeout is
per network operation, --delay is seconds between requests; --retries is the
number of extra attempts for transient failures (default 1, maximum 3).
Manual CSV columns: url, reviewed_on (YYYY-MM-DD), outcome, notes. Use exact
request URL; historical notes never suppress automated findings.
Reports: summary.txt; all-links.csv (current URL inventory and results);
review-links.csv (automated findings); reference-inventory.csv (each occurrence);
excluded-references.csv (resource hints); referrer-review.csv (policy gaps);
fragment-review.csv (manual section checks); syntax-review.csv (invalid references); comparison.csv (if requested);
manual-review.csv (if supplied). Reports are timestamped outside public/.
REACHABLE means HTTP success, REDIRECT_REVIEW means changed destination,
POTENTIALLY_BROKEN means 404/410, ACCESS_REVIEW means access/rate restriction,
HTTP_REVIEW means other HTTP status. TIMEOUT/TLS/DNS/CONNECTION_REVIEW describe
transport failures; MALFORMED_URL means invalid syntax; NOT_CHECKED means no GET.
Limitations: static HTML attributes only, not JS/CSS or browser execution;
no proof of legal currency, relevance, fragment validity or browser access.
No response bodies downloaded, no TLS bypass, no website edits. Exit 130 on
interruption; findings themselves do not cause a nonzero exit status.
"""
import argparse
import collections
import csv
import datetime
import http.client
import math
import pathlib
import re
import socket
import ssl
import time
from html.parser import HTMLParser
from urllib.parse import urlsplit, urldefrag
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

VERSION = '2.0.2'
FIELDS = ['result','http_status','url','final_url','content_type','error','source_pages','reference_types','original_urls','attempts']
REF_FIELDS = ['source_page','line','reference_type','original_url','url','fragment','referrerpolicy','government','excluded_reason','syntax_error']
STATES = set('al ak az ar ca co ct de dc fl ga hi id il in ia ks ky la me md ma mi mn ms mo mt ne nv nh nj nm ny nc nd oh ok or pa ri sc sd tn tx ut vt va wa wv wi wy'.split())


def government(parts):
    """Match official domain suffixes and narrowly scoped approved exceptions."""
    host = (parts.hostname or '').lower().rstrip('.')
    labels = host.split('.')
    return (host.endswith('.gov') or (len(labels) >= 3 and labels[-3]=='state' and labels[-2] in STATES and labels[-1]=='us')
            or (host=='intercom.help' and parts.path.startswith('/service-oklahoma/'))
            or (host in ('www.vt-avip.com','vt-avip.com') and parts.path.startswith('/VTPublicWeb/')))


def parse_url(value):
    """Validate without decoding query parameters or changing their ordering."""
    url = 'https:'+value if value.startswith('//') else value
    try:
        parts = urlsplit(url)
        if parts.scheme.lower() not in ('http','https') or not parts.hostname:
            raise ValueError('Missing HTTP(S) host')
        if not re.fullmatch(r'[A-Za-z0-9.-]+|[0-9A-Fa-f:]+', parts.hostname.encode('idna').decode('ascii')):
            raise ValueError('Invalid hostname')
        if parts.username is not None or parts.password is not None:
            raise ValueError('Credentials in URL are not supported')
        _ = parts.port
        if any(c.isspace() or ord(c)<32 or ord(c)==127 for c in url) or '\\' in url or re.search(r'%(?![0-9a-fA-F]{2})',url):
            raise ValueError('Invalid whitespace, backslash or percent escape')
        url.encode('ascii')  # require percent-encoded paths and IDNA hostnames
        return urldefrag(url)[0], parts, ''
    except (ValueError, UnicodeError) as exc:
        return url.split('#',1)[0], None, str(exc)


class References(HTMLParser):
    """HTMLParser decodes attributes once; never call html.unescape again."""
    def __init__(self, page):
        super().__init__(convert_charrefs=True)
        self.page, self.rows = page, []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        for key, value in attrs:
            if key not in ('href','src','action','poster','data') or not value:
                continue
            value = value.strip()
            if not re.match(r'(?i)^(https?:|//)',value):
                continue
            url, parts, error = parse_url(value)
            hints = set((attributes.get('rel') or '').lower().split())
            excluded = 'resource hint: '+ ' '.join(sorted(hints & {'preconnect','dns-prefetch'})) if tag=='link' and key=='href' and hints & {'preconnect','dns-prefetch'} else ''
            self.rows.append(dict(source_page=self.page,line=self.getpos()[0],reference_type=tag+':'+key,
                original_url=value,url=url,fragment=value.partition('#')[2],referrerpolicy=attributes.get('referrerpolicy') or '',
                government='yes' if parts and tag=='a' and key=='href' and government(parts) else 'no',excluded_reason=excluded,syntax_error=error))


def inventory(root):
    pages = sorted(root.rglob('*.html'))
    rows = []
    for page in pages:
        parser = References(page.relative_to(root).as_posix())
        parser.feed(page.read_text(encoding='utf-8-sig'))
        parser.close()
        rows.extend(parser.rows)
    return pages, rows


def check(url, timeout):
    """GET headers only; classify transport errors by underlying exception."""
    try:
        with urlopen(Request(url,headers={'User-Agent':'SalvageCars-LinkAudit/2.0','Accept':'*/*'}),timeout=timeout) as response:
            code, final = response.status, response.geturl()
            return ('REDIRECT_REVIEW' if final!=url else 'REACHABLE') if 200<=code<300 else 'HTTP_REVIEW',code,final,response.headers.get('Content-Type',''),''
    except HTTPError as exc:
        code = exc.code
        result = 'POTENTIALLY_BROKEN' if code in (404,410) else 'ACCESS_REVIEW' if code in (401,403,405,429,451) else 'HTTP_REVIEW'
        final, content = exc.geturl(), exc.headers.get('Content-Type','') if exc.headers else ''
        exc.close()
        return result,code,final,content,str(exc)
    except (URLError,OSError,ValueError,http.client.HTTPException) as exc:
        reason = exc.reason if isinstance(exc,URLError) else exc
        status = ('TLS_REVIEW' if isinstance(reason,ssl.SSLError) else 'DNS_REVIEW' if isinstance(reason,socket.gaierror) else
                  'TIMEOUT_REVIEW' if isinstance(reason,TimeoutError) else 'MALFORMED_URL' if isinstance(reason,(ValueError,http.client.InvalidURL)) else 'CONNECTION_REVIEW')
        return status,'','','',str(exc)


def retry_check(url, timeout, retries, delay):
    """Retry transient transport/5xx failures; do not hammer access restrictions."""
    for attempt in range(1,retries+2):
        result = check(url,timeout)
        transient = result[0] in ('TIMEOUT_REVIEW','DNS_REVIEW','CONNECTION_REVIEW') or result[1] in (500,502,503,504)
        if not transient or attempt>retries:
            return result,attempt
        time.sleep(max(delay,2)*attempt)


def read_csv(path, required):
    with pathlib.Path(path).open(encoding='utf-8-sig',newline='') as f:
        reader = csv.DictReader(f)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError('Missing required CSV columns: '+str(path))
        return list(reader)


def write_csv(path, fields, rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)


def comparison(old, current, complete):
    """Never infer recovery from NOT_CHECKED or removal from interrupted runs."""
    previous = {r['url']:r for r in old}
    now = {r['url']:r for r in current}
    for url in sorted(set(previous)|set(now)):
        a,b = previous.get(url),now.get(url)
        if not b and not complete: continue
        if not a: change='ADDED_URL'
        elif not b: change='REMOVED_URL'
        elif b['result']=='NOT_CHECKED' or a['result']=='NOT_CHECKED': change='NOT_COMPARABLE'
        elif a['result']=='REACHABLE' and b['result']!='REACHABLE': change='NEW_REVIEW'
        elif a['result']!='REACHABLE' and b['result']=='REACHABLE': change='RECOVERED'
        elif a['result']!=b['result'] or a['http_status']!=b['http_status']: change='RESULT_CHANGED'
        elif a['final_url']!=b['final_url']: change='DESTINATION_CHANGED'
        else: change='UNCHANGED'
        yield dict(url=url,change=change,previous_result=a['result'] if a else '',current_result=b['result'] if b else '',previous_final_url=a['final_url'] if a else '',current_final_url=b['final_url'] if b else '')



def complete_report(path):
    """Require original full live audit summary and reconcile counts with CSV."""
    path = pathlib.Path(path).resolve()
    rows = read_csv(path, FIELDS[:9])
    summary = dict(line.split(': ', 1) for line in
                   (path.parent / 'summary.txt').read_text(encoding='utf-8-sig').splitlines()
                   if ': ' in line)
    n = len(rows)
    if (not n or summary.get('Mode') != 'live GET' or
            summary.get('Interrupted', 'False') != 'False' or
            summary.get('Processed') != f'{n}/{n}' or
            summary.get('Unique request URLs') != str(n)):
        raise ValueError('Not a complete live audit: '+str(path))
    allowed = {'REACHABLE','REDIRECT_REVIEW','ACCESS_REVIEW','HTTP_REVIEW',
               'POTENTIALLY_BROKEN','CONNECTION_REVIEW','TLS_REVIEW','DNS_REVIEW',
               'TIMEOUT_REVIEW','MALFORMED_URL'}
    if any(None in r or any(r.get(k) is None for k in FIELDS[:9]) or
           not r['url'] or r['result'] not in allowed for r in rows):
        raise ValueError('Invalid or unchecked report rows: '+str(path))
    if len({r['url'] for r in rows}) != n:
        raise ValueError('Duplicate request URLs: '+str(path))
    counts = collections.Counter(r['result'] for r in rows)
    if any(summary.get(k, '0') != str(counts[k]) for k in allowed):
        raise ValueError('Summary result counts do not match CSV: '+str(path))
    return rows


def compare_only(args, out):
    """Reuse existing comparison semantics without touching website or network."""
    old = complete_report(args.compare_with)
    current = complete_report(args.compare_only)
    rows = list(comparison(old, current, True))
    out = out / datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    out.mkdir(parents=True)
    write_csv(out/'comparison.csv', ['url','change','previous_result','current_result',
              'previous_final_url','current_final_url'], rows)
    totals = collections.Counter(r['change'] for r in rows)
    summary = '\n'.join([f'Version: {VERSION}', 'Mode: comparison only',
        f'Previous report: {pathlib.Path(args.compare_with).resolve()}',
        f'Current report: {pathlib.Path(args.compare_only).resolve()}',
        f'Previous URLs: {len(old)}', f'Current URLs: {len(current)}',
        'Network checked URLs: 0', *[f'{k}: {v}' for k,v in sorted(totals.items())],
        'Added/removed URLs are exact inventory differences, not broken links. Resource hint exclusions and URL corrections may cause these differences. Review classification changes and server variability manually.'])
    (out/'summary.txt').write_text(summary+'\n',encoding='utf-8')
    print('Reports:',out); print(summary)
    return 0


def main():
    p=argparse.ArgumentParser(description='Read-only SalvageCars external link audit',formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    p.add_argument('--public',default='public',help='HTML root folder')
    p.add_argument('--output',default='link-audit-reports',help='Report parent outside public')
    p.add_argument('--timeout',type=float,default=12,help='Network timeout in seconds')
    p.add_argument('--delay',type=float,default=.5,help='Delay between requests in seconds')
    p.add_argument('--inventory-only',action='store_true',help='No network requests')
    p.add_argument('--retries',type=int,default=1,choices=range(4),help='Extra transient-failure attempts')
    p.add_argument('--retry-from',help='Previous review-links.csv or all-links.csv; check only prior findings still present')
    p.add_argument('--compare-with',help='Previous complete all-links.csv')
    p.add_argument('--compare-only',help='Current complete all-links.csv; compare offline using --compare-with and original sibling summaries')
    p.add_argument('--manual-review',help='CSV of dated manual review notes')
    p.add_argument('--version',action='version',version=VERSION)
    args=p.parse_args()
    root=pathlib.Path(args.public).resolve(); out=pathlib.Path(args.output).resolve()
    if out==root or root in out.parents: p.error('Reports must be outside public')
    if args.compare_only:
        if not args.compare_with: p.error('--compare-only requires --compare-with')
        if args.inventory_only or args.retry_from or args.manual_review:
            p.error('--compare-only cannot be combined with inventory, retry or manual review modes')
        try: return compare_only(args, out)
        except (OSError, ValueError, csv.Error) as exc: p.error(str(exc))
    if not (root/'index.html').is_file(): p.error('Public folder missing index.html')
    if not math.isfinite(args.timeout) or not math.isfinite(args.delay) or args.timeout<=0 or args.delay<0: p.error('Invalid timeout or delay')
    if args.inventory_only and args.retry_from: p.error('Inventory-only and retry-from are mutually exclusive')
    try:
        old=read_csv(args.compare_with,FIELDS[:5]) if args.compare_with else None
        retry={r['url'] for r in read_csv(args.retry_from,['url','result']) if r['result'] not in ('REACHABLE','NOT_CHECKED')} if args.retry_from else None
        manual=read_csv(args.manual_review,['url','reviewed_on','outcome','notes']) if args.manual_review else None
        if manual is not None:
            for r in manual:
                datetime.date.fromisoformat(r['reviewed_on'])
                if not r['url'] or not r['outcome']: raise ValueError('Manual review requires URL and outcome')
    except (OSError,ValueError) as exc: p.error(str(exc))
    pages, rows=inventory(root)
    excluded=[r for r in rows if r['excluded_reason']]
    refs=collections.defaultdict(list)
    for r in rows:
        if not r['excluded_reason']: refs[r['url']].append(r)
    policy=[r for r in rows if r['government']=='yes' and r['referrerpolicy'].lower()!='no-referrer']
    fragments=[r for r in rows if r['fragment'] and not r['excluded_reason']]
    out=out/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'); out.mkdir(parents=True)
    for name,data in [('reference-inventory',rows),('excluded-references',excluded),('referrer-review',policy),('fragment-review',fragments),('syntax-review',[r for r in rows if r['syntax_error']])]:
        write_csv(out/(name+'.csv'),REF_FIELDS,data)
    if manual is not None:
        write_csv(out/'manual-review.csv',['url','reviewed_on','outcome','notes','current_inventory'],[dict({k:r[k] for k in ('url','reviewed_on','outcome','notes')},current_inventory='yes' if r['url'] in refs else 'no') for r in manual])
    print('Reports:',out,flush=True)
    current=[]; interrupted=False
    with (out/'all-links.csv').open('w',encoding='utf-8-sig',newline='') as a,(out/'review-links.csv').open('w',encoding='utf-8-sig',newline='') as b:
        full=csv.DictWriter(a,fieldnames=FIELDS); review=csv.DictWriter(b,fieldnames=FIELDS)
        full.writeheader(); review.writeheader()
        try:
            requested=False
            for i,(url,sources) in enumerate(sorted(refs.items()),1):
                errors=[r['syntax_error'] for r in sources if r['syntax_error']]
                if errors and all(r['syntax_error'] for r in sources): result,attempts=('MALFORMED_URL','','','','; '.join(sorted(set(errors)))),0
                elif args.inventory_only or (retry is not None and url not in retry): result,attempts=('NOT_CHECKED','','','',''),0
                else:
                    if requested: time.sleep(args.delay)
                    result,attempts=retry_check(url,args.timeout,args.retries,args.delay); requested=True
                row=dict(zip(FIELDS[:6],[result[0],result[1],url,*result[2:]]))
                row.update(source_pages='; '.join(sorted({r['source_page'] for r in sources})),reference_types='; '.join(sorted({r['reference_type'] for r in sources})),original_urls='; '.join(sorted({r['original_url'] for r in sources})),attempts=attempts)
                full.writerow(row)
                if result[0] not in ('REACHABLE','NOT_CHECKED'): review.writerow(row)
                a.flush(); b.flush(); current.append(row)
                if not args.inventory_only and result[0]!='NOT_CHECKED': print(f'[{i}/{len(refs)}] {result[0]} {result[1]} {url}',flush=True)
        except KeyboardInterrupt: interrupted=True
    if old is not None:
        # Normalize HTTP codes for comparison with CSV strings.
        normalized=[dict(r,http_status=str(r['http_status'])) for r in current]
        write_csv(out/'comparison.csv',['url','change','previous_result','current_result','previous_final_url','current_final_url'],comparison(old,normalized,not interrupted))
    totals=collections.Counter(r['result'] for r in current)
    summary='\n'.join([f'Version: {VERSION}',f'Public root: {root}',f'HTML pages: {len(pages)}',f'External references: {len(rows)}',f'Excluded references: {len(excluded)}',f'Unique request URLs: {len(refs)}',f'Processed: {len(current)}/{len(refs)}',f'Network checked URLs: {sum(r["attempts"]>0 for r in current)}',f'Government hyperlinks: {sum(r["government"]=="yes" for r in rows)}',f'Referrer policy findings: {len(policy)}',f'Fragment references: {len(fragments)}',f'Syntax findings: {sum(bool(r["syntax_error"]) for r in rows)}',f'Mode: {"inventory only" if args.inventory_only else "targeted GET" if retry is not None else "live GET"}',f'Interrupted: {interrupted}',*[f'{k}: {v}' for k,v in sorted(totals.items())],'Reachability does not prove relevance or fragment validity. Manual notes never suppress findings. Compare only against a complete baseline; excluded resource hints may appear as removed URLs when comparing with v1.'])
    (out/'summary.txt').write_text(summary+'\n',encoding='utf-8'); print(summary)
    return 130 if interrupted else 0


if __name__=='__main__':
    raise SystemExit(main())
