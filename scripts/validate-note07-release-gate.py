#!/usr/bin/env python3
from pathlib import Path
from datetime import date
import json,re
R=Path(__file__).resolve().parents[1]; f=R/'docs/Note07-approval.json'
a=json.loads(f.read_text())
if a.get('state')!='approved' or a.get('owner_approved') is not True or a.get('alina_professional_review_confirmed') is not True:
 raise SystemExit('NOTE07 RELEASE BLOCKED: owner and clinician review approval not recorded')
assert a.get('attribution') in {'alina-author','editorial-with-alina-review'}
d=date.fromisoformat(a['publication_date']);r=date.fromisoformat(a['review_date']);assert r<=d<=date.today()
for prefix in ('','ru/'):
 p=R/prefix/'notes/choose-online-psychologist/index.html';s=p.read_text()
 assert 'data-note07-editorial-state="approved"' in s and 'content="index, follow, max-image-preview:large"' in s
 g=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',s,re.S).group(1))['@graph']
 a1=next(x for x in g if x.get('@type')=='Article')
 assert a1.get('author') and a1.get('datePublished')==d.isoformat() and a1.get('dateModified')==d.isoformat() and len(a1['image'])>=1
 assert any(x.get('@type')=='WebPage' and x.get('reviewedBy')=={'@id':'https://alinahorb.com/#person'} and x.get('lastReviewed')==r.isoformat() for x in g)
 print(prefix or 'UA','confirmed Note07 release gate')

