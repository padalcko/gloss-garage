"""Generate multilingual static case pages from existing site chrome and factual content."""
import json,re
from author_profile import PROFILE, author_avatar, author_name, author_person
from case_cards import COPY, IMAGES, ORDERED, VARIANTS, E, case_card, photo, publication, repair_values, route
from shared_chrome import ANALYTICS, NAVIGATION, AUTHOR, AUTHOR_ID, BASE, BUSINESS_ID, ROOT, business_entity, chrome, footer, home_source, pdr_service_id, section_cta, path as locale_path, LANGUAGES, LOCALES
from public_content import PUBLIC, CASES as DATA, article_inline
def author(lang):
 role=E(AUTHOR[lang])+' | Gloss Garage'
 return f'<div class="container case-author author-profile">{author_avatar(lang)}<div><p><strong>{author_name(lang)}</strong></p><p>{role}</p></div></div>'
def repair_detail(row,lang,home):
 duration,cost=repair_values(row,lang)
 labels=('Czas naprawy','Koszt naprawy','Technologia','Lakierowanie') if lang=='pl' else ('Время ремонта','Стоимость ремонта','Технология','Покраска')
 if lang=='en': labels=('Repair time','Repair cost','Method','Repainting')
 values=(duration,cost,'PDR',{'pl':'Nie','ru':'Нет','en':'No'}[lang])
 details=row[lang].get('repair_details',{})
 title=details.get('title',{'pl':'Szczegóły realizacji','ru':'Детали выполненной работы','en':'Repair details'}[lang])
 body=f'<section class="container case-repair"><h2>{E(title)}</h2><dl class="case-facts case-facts--detail">'+''.join(f'<div><dt>{label}</dt><dd>{E(value)}</dd></div>' for label,value in zip(labels,values) if value is not None)+'</dl>'
 if details:
  body+=f'<p>{E(details["price_note"])}</p><p>{E(details["estimate_text"])}</p>'
  links=details.get("related_links",[])
  if links:body+='<p>'+" · ".join(f'<a href="{E(link["href"])}">{E(link["label"])}</a>' for link in links)+'</p>'
  body+=f'<p><a href="{home}#contact">{E(details["estimate_link"])}</a></p>'
 elif row.get('repairCostPLN') is not None:
  explanation='Podana cena dotyczy przedstawionej realizacji. Koszt usuwania wgnieceń metodą PDR ustalany jest indywidualnie, w zależności od wielkości, głębokości i lokalizacji uszkodzenia. Prześlij nam zdjęcia wgniecenia, aby otrzymać bezpłatną wycenę naprawy.' if lang=='pl' else 'Указанная стоимость относится к данной работе. Цена удаления вмятин методом PDR определяется индивидуально в зависимости от размера, глубины и расположения повреждения. Отправьте нам фотографии вмятины, чтобы получить бесплатную оценку стоимости ремонта.'
  if lang=='en': explanation='The price applies to this specific repair. PDR costs depend on the size, depth and location of the damage. Send photos for a preliminary estimate.'
  body+=f'<p>{explanation} <a href="{home}#contact">'+({'pl':'Wyślij zdjęcia do wyceny','ru':'Отправить фотографии для оценки','en':'Send photos for an estimate'}[lang])+'</a></p>'
 return body+'</section>'
def paragraphs(text,lang):
 # Supplied copy uses paragraphs, strong emphasis and result lists only.
 def inline(value):return article_inline(value,lang,lambda label,url:f'<a href="{E(url)}">{E(label)}</a>',lambda part:re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',E(part)))
 blocks=[]
 for block in text.split('\n\n'):
  lines=block.splitlines(); items=[line[2:] for line in lines if line.startswith('- ')]
  if items:
   prefix='\n'.join(line for line in lines if not line.startswith('- '))
   blocks.append(('<p>'+inline(prefix)+'</p>' if prefix else '')+'<ul>'+''.join('<li>'+inline(item)+'</li>' for item in items)+'</ul>')
  elif block.strip():blocks.append('<p>'+inline(block)+'</p>')
 return ''.join(blocks)

for lang in COPY:
 homepage=ROOT/locale_path(lang).strip('/')/'index.html'
 text=homepage.read_text()
 text=re.sub(r'<header\b.*?</header>',lambda _:chrome(lang,'',text),text,count=1,flags=re.S)
 text=re.sub(r'<footer\b.*?</footer>',lambda _:footer(lang,text),text,count=1,flags=re.S)
 text=re.sub(r'\n[ \t]*<button[^>]+data-analytics-settings[^>]*>[^<]*</button>(?=\s*</div>\s*</section>)','',text,count=1)
 text=re.sub(r'\s*<!-- BEGIN CASE EVIDENCE -->.*?<!-- END CASE EVIDENCE -->','',text,flags=re.S)
 title,lead,link=PUBLIC[lang]['latest_cases']
 published=[(slug,row) for slug,row in ORDERED if row.get('publicationDate')][:4]
 featured=f'<section class="section home-list" id="latest-cases"><div class="container"><div class="section__head"><h2>{E(title)}</h2><p>{E(lead)}</p></div><div class="case-cards home-list__grid">'+''.join(case_card(slug,row,lang,compact=True) for slug,row in published)+f'</div>{section_cta(route(lang),link)}</div></section>'
 text=re.sub(r'<section class="section gallery">.*?</section>|<section class="section home-list" id="latest-cases">.*?</section>',lambda _:featured,text,count=1,flags=re.S)
 homepage.write_text(text)
seo=[]
for lang in COPY:
 c=COPY[lang];home=locale_path(lang);template=(ROOT/locale_path(lang).strip('/')/'index.html').read_text()
 template=re.sub(r'<!-- BEGIN GENERATED SEARCH -->.*?<!-- END GENERATED SEARCH -->\n?', '', template, flags=re.S)
 pagefooter=footer(lang,template)
 mobile=re.search(r'<nav class="mobile-bottom-nav".*?</nav>',template,re.S).group()
 fonts=re.search(r'<link rel="preconnect".*?</head>',template,re.S).group().removesuffix('</head>').rstrip()+'\n'
 fonts=re.sub(r'<link rel="alternate" hreflang="[^"]+"[^>]*>\s*|<meta property="og:locale:alternate"[^>]*>\s*','',fonts)
 analytics=ANALYTICS+NAVIGATION
 for slug in ['',*DATA]:
  d=DATA[slug][lang] if slug else c;url=BASE+route(lang,slug);cover=slug or next(iter(DATA));cover_number=DATA[cover].get('cover',1);og=BASE+'/'+VARIANTS[(cover,cover_number)][-1]['file']
  pageheader=chrome(lang,'realizacje/'+(slug+'/' if slug else ''),template)
  crumbs=[(c['home'],BASE+home),(c['label'],BASE+route(lang))]
  if slug:crumbs.append((d.get('car',DATA[slug]['car']),url))
  breadcrumb='<nav class="container case-breadcrumbs" aria-label="'+c['crumb']+'"><ol>'+''.join(f'<li><a href="{u.removeprefix(BASE)}">{E(t)}</a></li>' if i<len(crumbs)-1 else f'<li aria-current="page">{E(t)}</li>' for i,(t,u) in enumerate(crumbs))+'</ol></nav>'
  service={'@id':pdr_service_id(lang)}
  publisher={'@id':BUSINESS_ID}
  page={'@type':'WebPage','@id':url+'#webpage','url':url,'name':d['title'],'description':d['description'],'inLanguage':lang,'isPartOf':{'@id':BASE+'/#website'},'publisher':publisher,'about':[publisher,service],'primaryImageOfPage':{'@type':'ImageObject','url':og},'breadcrumb':{'@id':url+'#breadcrumbs'}}
  schema={'@context':'https://schema.org','@graph':[page,{'@type':'BreadcrumbList','@id':url+'#breadcrumbs','itemListElement':[{'@type':'ListItem','position':i+1,'name':t,'item':u} for i,(t,u) in enumerate(crumbs)]}]}
  if slug:
   row=DATA[slug]
   business=business_entity(home_source(lang))
   service_name={'pl':'Usuwanie wgnieceń bez lakierowania (PDR)','ru':'Удаление вмятин без покраски (PDR)','en':'Paintless Dent Repair (PDR)'}[lang]
   service_entity={'@type':'Service','@id':pdr_service_id(lang),'url':BASE+locale_path(lang)+'#pdr','name':service_name,'serviceType':service_name,'provider':{'@id':BUSINESS_ID},'areaServed':business.get('areaServed',[])}
   schema['@graph'].extend([business,author_person(lang),service_entity])
   article_id=url+'#article'
   page['mainEntity']={'@id':article_id}
   article={'@type':'Article','@id':article_id,'headline':d['h1'],'description':d['description'],
            'inLanguage':lang,'mainEntityOfPage':{'@id':page['@id']},'author':{'@id':AUTHOR_ID},
            'publisher':publisher,'about':service,
            'image':[{'@type':'ImageObject','url':BASE+'/'+VARIANTS[(slug,n)][-1]['file'],
                      'caption':d.get('captions',d['alts'])[n-1],
                      'description':d['alts'][n-1]} for n in range(1,len(d['alts'])+1)]}
   if row.get('publicationDate'):
    article['datePublished']=row['publicationDate']
    article['dateModified']=row.get('modified') or row['publicationDate']
   if row.get('repairDurationISO8601'):
    article['timeRequired']=row['repairDurationISO8601']
   if row.get('damageCount') is not None:
    vehicle_parts=row['car'].split(' ',1)
    vehicle={'@type':'Thing','name':row['car'],'brand':{'@type':'Brand','name':vehicle_parts[0]},
             'additionalProperty':[{'@type':'PropertyValue','name':key,'value':value} for key,value in {
              'damage':row.get('damage'),'damage_count':row['damageCount'],'repair_duration_minutes':row.get('repairDurationMinutes'),
              'repair_duration_iso8601':row.get('repairDurationISO8601'),'repair_price':row.get('repairCostPLN'),'currency':'PLN',
              'complexity':row.get('complexity'),'result':row.get('result'),'repair_address':row.get('repairAddress')}.items() if value is not None]}
    if len(vehicle_parts)>1:vehicle['model']=vehicle_parts[1]
    article['mentions']=vehicle
   schema['@graph'].append(article)
  body=breadcrumb+f'<section class="section"><div class="container case-heading"><p class="section__label">Gloss Garage · '+({'pl':'Wrocław i okolice','ru':'Вроцлав и окрестности','en':'Wrocław and surrounding area'}[lang])+f'</p><h1>{E(d["h1"])}</h1>'+(publication(DATA[slug],lang) if slug else '')+f'<p class="case-lead">{E(d["lead"])}</p></div></section>'
  if slug:
   if d.get('intro'):body+='<div class="container case-copy">'+paragraphs(d['intro'],lang)+'</div>'
   body+=repair_detail(DATA[slug],lang,home)
   body+=f'<section class="section gallery"><div class="container"><h2>{E(d.get("gallery",c["gallery"]))}</h2><div class="case-gallery">'+''.join('<figure>'+photo(slug,n,lang)+f'<figcaption>{E(d.get("captions",d["alts"])[n-1])}</figcaption></figure>' for n,alt in enumerate(d['alts'],1))+'</div></div></section>'
   body+='<div class="section"><div class="container case-copy">'+''.join(f'<section><h2>{E(h)}</h2>{paragraphs(p,lang)}</section>' for h,p in d['sections'])+'</div></div>'
   if d.get('faq'):
    faq=d['faq'];items=''.join(f'<section class="pdr-faq__item"><h3 class="pdr-faq__question"><span class="pdr-faq__text">{E(question)}</span></h3><div class="pdr-faq__answer"><div class="pdr-faq__answer-inner"><p>{E(answer)}</p></div></div></section>' for question,answer in faq['items'])
    body+=f'<section class="section"><div class="container case-copy pdr-faq" id="faq"><h2>{E(faq["title"])}</h2>{items}</div></section>'
   body+=author(lang)
  else:
   body+='<section class="section gallery" aria-label="'+c['label']+'"><div class="container case-cards">'
   body+=''.join(case_card(s,car,lang,first=i==0) for i,(s,car) in enumerate(ORDERED))
   body+='</div></section>'
  body+=f'<section class="section contact case-cta"><div class="container case-copy"><h2>{E(d.get("cta",c["cta"]))}</h2><p>{E(d.get("cta_text",c["cta_text"]))}</p><div class="case-actions"><a class="btn btn--red" href="https://wa.me/380667835184" target="_blank" rel="noopener noreferrer">{E(d.get("whatsapp",c["whatsapp"]))}</a><a class="btn btn--outline" href="{home}#contact">{c["contact"]}</a></div>'
  if not slug:body+=f'<nav class="case-links" aria-label="{c["label"]}"><a href="{route(lang)}">{c["back"]}</a><a href="{home}#pdr">{c["service"]}</a></nav>'
  body+='</div></section>'
  if slug and DATA[slug].get('related'):
   related=''.join(f'<a href="{route(lang,other)}">{E(DATA[other]["car"])}</a>' for other in DATA[slug]['related'])
   body+='<nav class="container case-links" aria-label="'+c['label']+'">'+related+'</nav>'
  alternates='\n'.join(f'<link rel="alternate" hreflang="{l}" href="{BASE+route("pl" if l=="x-default" else l,slug)}">' for l in (*LANGUAGES,'x-default'))
  meta=f'<title>{E(d["title"])}</title><meta name="description" content="{E(d["description"])}"><link rel="canonical" href="{url}">\n'+alternates
  social_title=d.get('og_title',d['title']);social_description=d.get('og_description',d['description'])
  for attr,name,value in [('property','og:type','website'),('property','og:title',social_title),('property','og:description',social_description),('property','og:url',url),('property','og:image',og),('property','og:image:width',str(IMAGES[og.removeprefix(BASE+'/')]['width'])),('property','og:image:height',str(IMAGES[og.removeprefix(BASE+'/')]['height'])),('property','og:image:alt',DATA[cover][lang]['alts'][cover_number-1]),('property','og:locale',LOCALES[lang]),('property','og:locale:alternate','ru_RU' if lang=='pl' else 'pl_PL'),('name','twitter:card','summary_large_image'),('name','twitter:title',social_title),('name','twitter:description',social_description),('name','twitter:image',og)]:meta+=f'\n<meta {attr}="{name}" content="{E(value)}">'
  document=f'<!doctype html>\n<html lang="{lang}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">\n{meta}\n<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">\n{fonts}\n{analytics}\n<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body class="case-page">\n{pageheader}\n<main>{body}</main>\n{pagefooter}\n{mobile}\n</body></html>\n'
  path=ROOT/route(lang,slug).strip('/')/'index.html';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(document)
  seo.append(dict(url=url,title=d['title'],description=d['description'],canonical=url,hreflang={l:BASE+route('pl' if l=='x-default' else l,slug) for l in (*LANGUAGES,'x-default')},og_image=og))
(ROOT/'docs/cases-seo.json').write_text(json.dumps(seo,ensure_ascii=False,indent=2)+'\n')
# Preserve non-case sitemap entries; replace the generated case/index block.
p=ROOT/'sitemap.xml';s=p.read_text();s=re.sub(r'\s*<!-- PDR CASES START -->.*?<!-- PDR CASES END -->\s*','\n',s,flags=re.S)
entries='\n  <!-- PDR CASES START -->\n'
for row in seo:
 lastmod=f'    <lastmod>{max(PROFILE["published"], DATA[row["url"].rstrip("/").split("/")[-1]].get("publicationDate", PROFILE["published"]))}</lastmod>\n' if row['url'] not in tuple(BASE+route(l) for l in LANGUAGES) else ''
 entries+='  <url>\n    <loc>'+row['url']+'</loc>\n'+lastmod+''.join(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{u}" />\n' for l,u in row['hreflang'].items())+'  </url>\n'
entries+='  <!-- PDR CASES END -->\n';p.write_text(s.replace('</urlset>',entries+'</urlset>'))
print('Generated',len(seo),'pages')
