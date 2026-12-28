#!/usr/bin/env python3
"""Check the initial SalvageCars.com static-hosting security policy.
Python 3.8+, standard library only; no network or changes by default.
Run from project root: python3 check_security_headers.py
Use --update-script-hashes only after reviewing changed question-page scripts.
New script locations, capabilities, and third-party origins require policy review.
"""
import argparse
import base64
import hashlib
import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

QUESTION_SCRIPTS = {
    'questions/'+slug+'/index.html' for slug in (
    'back-on-the-road', 'before-buying', 'can-my-vehicle-be-rebuilt',
    'out-of-state-vehicles', 'selling-or-transferring', 'title-brands',
    'vehicle-inspections')
}
CONSENT_SCRIPT = '/assets/js/privacy-consent.js'
GA_SCRIPT_ORIGIN = 'https://www.googletagmanager.com'
BASE_DIRECTIVES = {
    'default-src': ["'none'"],
    'base-uri': ["'none'"],
    'object-src': ["'none'"],
    'frame-ancestors': ["'none'"],
    'frame-src': ["'none'"],
    'form-action': ["'self'"],
    'script-src': ["'self'", GA_SCRIPT_ORIGIN],
    'script-src-attr': ["'none'"],
    'style-src': ["'self'", "'unsafe-inline'"],
    'font-src': ["'self'"],
    'img-src': ["'self'", GA_SCRIPT_ORIGIN, 'https://*.google-analytics.com'],
    'connect-src': ["'self'", GA_SCRIPT_ORIGIN, 'https://*.google-analytics.com', 'https://*.google.com'],
    'worker-src': ["'none'"],
    'media-src': ["'none'"],
    'manifest-src': ["'self'"],
}
HEADERS = {
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
}

class Inventory(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.scripts = []
        self.events = []
        self.active = None
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.events.extend((tag,k) for k in attrs if k.startswith('on'))
        for key in ('href', 'src', 'action', 'formaction', 'xlink:href'):
            if re.match(r'^\s*javascript\s*:',attrs.get(key) or '',re.I):
                self.events.append((tag,key+':javascript'))
        if tag == 'script':
            self.active = [attrs.get('src'), attrs.get('type',''), '']
    def handle_data(self, data):
        if self.active is not None:
            self.active[2] += data
    def handle_endtag(self, tag):
        if tag == 'script' and self.active is not None:
            self.scripts.append(self.active)
            self.active = None

def inventory(public):
    errors, hashes = [], {}
    pages = sorted(public.rglob('*.html'))
    if not pages:
        errors.append('No HTML pages found')
    for page in pages:
        name = page.relative_to(public).as_posix()
        p = Inventory()
        p.feed(page.read_text(encoding='utf-8'))
        p.close()
        if p.active is not None:
            errors.append(name+': unclosed script element')
        if p.events:
            errors.append(name+': inline event handler or javascript URL '+str(p.events))
        inline = []
        for src, typ, body in p.scripts:
            if src is not None:
                if src != CONSENT_SCRIPT or body.strip() or typ:
                    errors.append(name+': unexpected external script or attributes')
            else:
                if typ:
                    errors.append(name+': review inline script type')
                inline.append(body)
        if sum(src == CONSENT_SCRIPT for src, _, _ in p.scripts) != 1:
            errors.append(name+': expected exactly one consent-script reference')
        if name in QUESTION_SCRIPTS:
            if len(inline) != 1:
                errors.append(name+': expected one existing navigation script')
            else:
                # Python universal newline handling matches HTML parser normalization.
                hashes[name] = "'sha256-"+base64.b64encode(hashlib.sha256(inline[0].encode('utf-8')).digest()).decode('ascii')+"'"
        elif inline:
            errors.append(name+': unexpected inline script; review before authorizing')
    for missing in sorted(QUESTION_SCRIPTS-set(hashes)):
        errors.append(missing+': missing expected navigation script')
    if not (public/CONSENT_SCRIPT.lstrip('/')).is_file():
        errors.append('Shared consent script missing')
    return len(pages), hashes, errors

def policy(hashes):
    directives = {name:list(values) for name,values in BASE_DIRECTIVES.items()}
    directives['script-src'] += sorted(set(hashes.values()))
    return '; '.join(' '.join([name]+values) for name,values in directives.items())

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--public',type=Path,default=Path('public'))
    ap.add_argument('--config',type=Path,default=Path('firebase.json'))
    ap.add_argument('--update-script-hashes',action='store_true',
        help='Update only the existing script-src hash list after reviewing changed navigation code.')
    args = ap.parse_args()
    try:
        pages, hashes, errors = inventory(args.public)
        original = json.loads(args.config.read_text(encoding='utf-8'))
        rules = original['hosting']['headers']
        entries = [h for rule in rules if rule.get('source') == '**' for h in rule['headers']]
        by_name = Counter(h['key'].lower() for rule in rules for h in rule['headers'])
        lookup = {h['key'].lower():h for h in entries}
        required = {**HEADERS, 'Content-Security-Policy':policy(hashes)}
        for name,value in required.items():
            key = name.lower()
            if by_name[key] != 1 or key not in lookup:
                errors.append(name+': expected exactly one global header')
                continue
            if key == 'content-security-policy' and args.update_script_hashes:
                # Refuse to change directives or sources other than SHA-256 hashes.
                def without_hashes(s):
                    return re.sub(r" 'sha256-[A-Za-z0-9+/=]+'", '', s)
                if without_hashes(lookup[key]['value']) != without_hashes(value):
                    errors.append(name+': non-hash policy differs; review manually')
                continue
            if lookup[key]['value'] != value:
                errors.append(name+': value differs from reviewed policy')
        if by_name['content-security-policy-report-only']:
            errors.append('Unexpected report-only header in enforcement configuration')
        if errors:
            for error in errors: print('ERROR:',error)
            return 1
        if args.update_script_hashes:
            lookup['content-security-policy']['value'] = required['Content-Security-Policy']
            args.config.write_text(json.dumps(original,indent=2)+'\n',encoding='utf-8')
        print('HTML pages:',pages)
        print('Approved navigation-script locations:',len(hashes))
        print('Unique SHA-256 hashes:',len(set(hashes.values())))
        print('Global security headers verified:',len(required))
        print('Network requests: 0')
        print('Errors: 0')
        return 0
    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as err:
        print('ERROR:',err,file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
