#!/usr/bin/env python3
"""Finalize Note07 only with explicit, recorded owner approval and professional review.
Run only on the isolated release candidate; never opens a browser, makes a Git push, or deploys."""
from datetime import date
from pathlib import Path
from html import escape
import json,re,sys,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]; BASE='https://alinahorb.com'; SL='choose-online-psychologist'; PERSON_ID=BASE+'/#person'
P=ROOT/'docs/Note07-approval.json'
def stop(msg):raise SystemExit('NOTE07 RELEASE BLOCKED: '+msg)
approval=json.loads(P.read_text())
if not approval.get('owner_approved') is True or not approval.get('alina_professional_review_confirmed') is True or approval.get('state')!='approved':
 stop('explicit owner approval and Alina professional review are not recorded')
mode=approval.get('attribution')
if mode not in {'alina-author','editorial-with-alina-review'}:stop('confirm actual byline attribution')
try: review=date.fromisoformat(approval['review_date']);pub=date.fromisoformat(approval['publication_date'])
except (TypeError,ValueError,KeyError):stop('record actual ISO dates')
if not review<=pub<=date.today():stop('dates must be factual, reviewed on/before release and no future date')
documents=[]
for l,prefix in [('uk',''),('ru','ru/')]:
 f=ROOT/prefix/'notes'/SL/'index.html';s=f.read_text()
 ma=re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>',s,re.S)
 if not ma:stop('schema block missing')
 j=json.loads(ma.group(1));g=j['@graph'];a=next(x for x in g if x.get('@type')=='Article');u=BASE+'/'+prefix+'notes/'+SL+'/'
 if a.get('mainEntityOfPage')!=u:stop('article does not match exact canonical')
 profile=BASE+'/'+prefix+'about/'
 a['author']=({'@type':'Person','@id':PERSON_ID,'name':'Алина Горб' if l=='ru' else 'Аліна Горб','url':profile} if mode=='alina-author' else {'@type':'Organization','name':'Редакция alinahorb.com' if l=='ru' else 'Редакція alinahorb.com','url':BASE+'/'})
 a['datePublished']=pub.isoformat();a['dateModified']=pub.isoformat();a['mainEntityOfPage']=u;a['image']=[BASE+'/assets/notes-choice-v1/social-'+l+'.jpg',BASE+'/assets/notes-choice-v1/room.webp']
 # reviewedBy belongs to the WebPage, not asserted as a clinical credential or as authorship.
 if not any(x.get('@type')=='WebPage' and x.get('@id')==u+'#page' for x in g):
  g.append({'@type':'WebPage','@id':u+'#page','url':u,'mainEntity':{'@id':a['@id']},'reviewedBy':{'@id':PERSON_ID},'lastReviewed':review.isoformat(),'inLanguage':l})
 s=s[:ma.start(1)]+json.dumps(j,ensure_ascii=False,indent=2)+s[ma.end(1):]
 role=(('Автор: Алина Горб' if l=='ru' else 'Авторка: Аліна Горб') if mode=='alina-author' else ('Редакция alinahorb.com · Профессиональная проверка: Алина Горб' if l=='ru' else 'Редакція alinahorb.com · Професійну перевірку виконала Аліна Горб'))
 label='Опубликовано' if l=='ru' else 'Опубліковано'
 by=f'<p class="article-choice-byline" data-note07-editorial-state="approved">{role} · {label}: <time datetime="{pub}">{pub}</time></p>'
 s,n=re.subn(r'<p class="article-choice-byline" data-note07-editorial-state="(?:draft|approved)">.*?</p>',by,s,count=1,flags=re.S)
 if n!=1:stop('byline anchor missing')
 s=s.replace('<meta name="robots" content="noindex, nofollow, noarchive">','<meta name="robots" content="index, follow, max-image-preview:large">',1)
 if '<meta name="robots" content="index, follow, max-image-preview:large">' not in s:stop('robots marker')
 documents.append((f,s,u))
sitemap=ROOT/'sitemap.xml';sx=sitemap.read_text()
for _,_,u in documents:
 patt=r'(<url><loc>'+re.escape(u)+r'</loc>)(?:<lastmod>.*?</lastmod>)?(</url>)'
 sx,n=re.subn(patt,lambda m:m[1]+'<lastmod>'+str(pub)+'</lastmod>'+m[2],sx,count=1)
 if n!=1:stop('missing sitemap route')
 # Update only the localized hubs and first consultation pages where meaningful content was added.
for suffix in ('notes/','ru/notes/','notes/first-consultation/','ru/notes/first-consultation/'):
 ptn=r'(<url><loc>'+re.escape(BASE+'/'+suffix)+r'</loc>)(?:<lastmod>.*?</lastmod>)?(</url>)'
 sx,n=re.subn(ptn,lambda m:m[1]+'<lastmod>'+str(pub)+'</lastmod>'+m[2],sx,count=1)
 if n!=1:stop('missing existing sitemap route '+suffix)
ET.fromstring(sx)
for f,s,_ in documents:f.write_text(s)
sitemap.write_text(sx)
print('Note07 exact pages, factual metadata and sitemap finalized; no deployment performed.')

