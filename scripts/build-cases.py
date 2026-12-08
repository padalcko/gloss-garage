"""Generate bilingual static case pages from existing site chrome and factual content."""
from pathlib import Path
import json,re,html
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'scripts/cases-content.json').read_text())
BASE='https://gg-pdr.pl'
IMAGE_ROWS=json.loads((ROOT/'docs/image-audit.json').read_text())
IMAGES={v['file']:v for row in IMAGE_ROWS for v in row['variants']}
VARIANTS={(row['slug'],row['number']):row['variants'] for row in IMAGE_ROWS}
E=lambda s:html.escape(s,quote=True)
def publication(row,lang):
 value=row.get('publicationDate',row.get('published'))
 if not value:return ''
 date.fromisoformat(value)
 label='Data publikacji' if lang=='pl' else 'Дата публикации'
 return f'<p class="case-date">{label}: <time datetime="{value}">{date.fromisoformat(value):%d.%m.%Y}</time></p>'
def author(row,lang):
 role=E(author_title(row,lang))+' | Gloss Garage'
 return f'<div class="container case-author"><p><strong>{E(row.get("author","Serhii Zadorozhnii"))}</strong></p><p>{role}</p></div>'
def author_title(row,lang):
 return row[lang].get('author_title','Mistrz PDR' if lang=='pl' else 'Мастер PDR')
def repair_values(row,lang):
 minutes=row.get('repairDurationMinutes')
 cost=row.get('repairCostPLN')
 duration='—' if minutes is None else (f'{minutes // 60} godz.' if lang=='pl' else f'{minutes // 60} часа' if minutes // 60 in (3,4) else f'{minutes // 60} час') if minutes % 60==0 else f'{minutes} '+('min' if lang=='pl' else 'мин')
 return row[lang].get('duration',duration), '—' if cost is None else f'{cost} zł'
def repair_card(row,lang):
 duration,cost=repair_values(row,lang)
 labels=('Czas naprawy','Koszt naprawy') if lang=='pl' else ('Время ремонта','Стоимость ремонта')
 icons=("<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\" aria-hidden=\"true\"><circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 7v5l3 2\"/></svg>","<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\" aria-hidden=\"true\"><rect x=\"3\" y=\"6\" width=\"18\" height=\"14\" rx=\"2\"/><path d=\"M3 10h18M6 6V4h13\"/></svg>")
 return '<div class="case-facts case-facts--card">'+''.join(f'<div class="case-fact">{icon}<span class="case-fact__text"><span class="case-fact__label">{label}</span><strong>{E(value)}</strong></span></div>' for icon,label,value in zip(icons,labels,(duration,cost)))+'</div>'
def repair_detail(row,lang,home):
 duration,cost=repair_values(row,lang)
 labels=('Czas naprawy','Koszt naprawy','Technologia','Lakierowanie') if lang=='pl' else ('Время ремонта','Стоимость ремонта','Технология','Покраска')
 values=(duration,cost,'PDR','Nie' if lang=='pl' else 'Нет')
 details=row[lang].get('repair_details',{})
 title=details.get('title','Szczegóły realizacji' if lang=='pl' else 'Детали выполненной работы')
 body=f'<section class="container case-repair"><h2>{E(title)}</h2><dl class="case-facts case-facts--detail">'+''.join(f'<div><dt>{label}</dt><dd>{E(value)}</dd></div>' for label,value in zip(labels,values))+'</dl>'
 if details:
  body+=f'<p>{E(details["price_note"])}</p><p>{E(details["estimate_text"])} <a href="{home}#contact">{E(details["estimate_link"])}</a></p>'
 elif row.get('repairCostPLN') is not None:
  explanation='Podana cena dotyczy przedstawionej realizacji. Koszt usuwania wgnieceń metodą PDR ustalany jest indywidualnie, w zależności od wielkości, głębokości i lokalizacji uszkodzenia. Prześlij nam zdjęcia wgniecenia, aby otrzymać bezpłatną wycenę naprawy.' if lang=='pl' else 'Указанная стоимость относится к данной работе. Цена удаления вмятин методом PDR определяется индивидуально в зависимости от размера, глубины и расположения повреждения. Отправьте нам фотографии вмятины, чтобы получить бесплатную оценку стоимости ремонта.'
  body+=f'<p>{explanation} <a href="{home}#contact">'+('Wyślij zdjęcia do wyceny' if lang=='pl' else 'Отправить фотографии для оценки')+'</a></p>'
 return body+'</section>'
def card_description(row,lang):
 damage=row[lang]['damage'].rstrip('. ')
 repair='Naprawa metodą PDR bez lakierowania.' if lang=='pl' else 'Ремонт методом PDR без покраски.'
 return damage[0].upper()+damage[1:]+'. '+repair
COPY={
'pl':dict(label='Realizacje',home='Strona główna',title='Realizacje PDR we Wrocławiu — zdjęcia napraw | Gloss Garage',description='Rzeczywiste naprawy PDR w Gloss Garage we Wrocławiu i okolicach. Zobacz zdjęcia i opisy usuwania wgnieceń z drzwi i błotników bez lakierowania.',h1='Realizacje Gloss Garage — naprawy PDR',lead='Rzeczywiste samochody, konkretne uszkodzenia i naprawy wykonane w Gloss Garage we Wrocławiu i okolicach. Pokazujemy przykłady wgnieceń, które udało się usunąć bez tradycyjnego lakierowania.',gallery='Zdjęcia realizacji',read='Zobacz realizację',tag='PDR · bez lakierowania',cta='Masz podobne wgniecenie?',cta_text='Wyślij nam zdjęcia uszkodzenia z kilku perspektyw. Ocenimy wstępnie, czy można je usunąć metodą PDR bez lakierowania. Ostateczny dobór metody wymaga oględzin.',whatsapp='Wyślij zdjęcia przez WhatsApp',contact='Kontakt',back='Wszystkie realizacje',service='Usługi PDR',crumb='Ścieżka nawigacji'),
'ru':dict(label='Наши работы',home='Главная',title='Работы Gloss Garage — примеры ремонта PDR во Вроцлаве',description='Реальные работы Gloss Garage во Вроцлаве и окрестностях. Фото и описания удаления вмятин на дверях и крыльях методом PDR без покраски.',h1='Работы Gloss Garage — ремонт PDR',lead='Реальные автомобили, конкретные повреждения и ремонт, выполненный Gloss Garage во Вроцлаве и окрестностях. Показываем примеры вмятин, которые удалось удалить без традиционной покраски.',gallery='Фотографии работы',read='Посмотреть работу',tag='PDR · без покраски',cta='У вас похожая вмятина?',cta_text='Отправьте фотографии повреждения с разных ракурсов. Предварительно оценим, можно ли удалить вмятину методом PDR без покраски. Окончательный выбор метода возможен после осмотра.',whatsapp='Отправить фото в WhatsApp',contact='Контакты',back='Все работы',service='Услуги PDR',crumb='Навигационная цепочка')}
def route(lang,slug=''):
 return ('/ru' if lang=='ru' else '')+'/realizacje/'+(slug+'/' if slug else '')
def photo(slug,n,lang,card=False):
 stem=f'/images/realizacje/{slug}-{n:02}'
 sizes='(min-width: 1212px) 329px, (min-width: 981px) calc((100vw - 226px) / 3), (min-width: 621px) calc((100vw - 152px) / 2), calc(100vw - 74px)' if card else '(min-width: 1212px) 576px, (min-width: 621px) calc((100vw - 60px) / 2), calc(100vw - 28px)'
 # Cards and gallery follow introductory text; first image is eager, others lazy.
 loading='eager' if n==1 else 'lazy'
 variants=VARIANTS[(slug,n)]
 dimensions=variants[-1]
 return f'<img src="/{next(v["file"] for v in variants if v["width"]==540)}" srcset="'+', '.join(f'/{v["file"]} {v["width"]}w' for v in variants)+f'" sizes="{sizes}" width="{dimensions["width"]}" height="{dimensions["height"]}" loading="{loading}" decoding="async" alt="{E(DATA[slug][lang]["alts"][n-1])}">'
def paragraphs(text):
 # Supplied copy uses paragraphs, strong emphasis and result lists only.
 def inline(value):return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',E(value))
 blocks=[]
 for block in text.split('\n\n'):
  lines=block.splitlines(); items=[line[2:] for line in lines if line.startswith('- ')]
  if items:
   prefix='\n'.join(line for line in lines if not line.startswith('- '))
   blocks.append(('<p>'+inline(prefix)+'</p>' if prefix else '')+'<ul>'+''.join('<li>'+inline(item)+'</li>' for item in items)+'</ul>')
  elif block.strip():blocks.append('<p>'+inline(block)+'</p>')
 return ''.join(blocks)

# Keep visible service-to-case links in sync before reusing home chrome.
for language in COPY:
 homepage=ROOT/('ru/index.html' if language=='ru' else 'index.html')
 text=homepage.read_text()
 links=(', '.join(f'<a href="{route(language,slug)}">{E(row["car"])}</a>' for slug,row in DATA.items()))
 block='<!-- BEGIN CASE EVIDENCE --><p>'+('Przykłady napraw: ' if language=='pl' else 'Примеры ремонта: ')+links+'.</p><!-- END CASE EVIDENCE -->'
 text=re.sub(r'<!-- BEGIN CASE EVIDENCE -->.*?<!-- END CASE EVIDENCE -->',lambda _:block,text,flags=re.S)
 homepage.write_text(text)
seo=[]
for lang in COPY:
 c=COPY[lang];home='/ru/' if lang=='ru' else '/';template=(ROOT/('ru/index.html' if lang=='ru' else 'index.html')).read_text()
 template=re.sub(r'<!-- BEGIN GENERATED SEARCH -->.*?<!-- END GENERATED SEARCH -->\n?', '', template, flags=re.S)
 header=re.search(r'<header.*?</header>',template,re.S).group()
 footer=re.search(r'<footer.*?</footer>',template,re.S).group()
 mobile=re.search(r'<nav class="mobile-bottom-nav".*?</nav>',template,re.S).group()
 fonts=re.search(r'<link rel="preconnect".*?</head>',template,re.S).group().replace('</head>','')
 analytics=re.search(r'<script\s+async.*?</script>\s*<script>.*?</script>',template,re.S).group()
 for slug in ['',*DATA]:
  d=DATA[slug][lang] if slug else c;url=BASE+route(lang,slug);cover=slug or next(iter(DATA));cover_number=DATA[cover].get('cover',1);og=BASE+'/'+VARIANTS[(cover,cover_number)][-1]['file']
  switch='<div class="language-switcher" aria-label="'+('Выбор языка' if lang=='ru' else 'Wybór języka')+'">'
  switch+=' <span class="language-switcher__separator"> / </span> '.join(f'<a href="{route(l,slug)}" hreflang="{l}" class="language-switcher__link'+(' language-switcher__link--active" aria-current="page"' if l==lang else '"')+f'>{l.upper()}</a>' for l in COPY)+'</div>'
  pageheader=re.sub(r'<div class="language-switcher".*?</div>',lambda m:switch,header,flags=re.S)
  pageheader=pageheader.replace(f'href="{route(lang)}"', f'href="{route(lang)}" aria-current="page"', 1)
  crumbs=[(c['home'],BASE+home),(c['label'],BASE+route(lang))]
  if slug:crumbs.append((d.get('car',DATA[slug]['car']),url))
  breadcrumb='<nav class="container case-breadcrumbs" aria-label="'+c['crumb']+'"><ol>'+''.join(f'<li><a href="{u.removeprefix(BASE)}">{E(t)}</a></li>' if i<len(crumbs)-1 else f'<li aria-current="page">{E(t)}</li>' for i,(t,u) in enumerate(crumbs))+'</ol></nav>'
  schema={'@context':'https://schema.org','@graph':[{'@type':'WebPage','@id':url+'#webpage','url':url,'name':d['title'],'description':d['description'],'inLanguage':lang,'isPartOf':{'@id':BASE+'/#website'},'publisher':{'@id':BASE+'/#business'},'about':[{'@id':BASE+'/#business'},{'@id':BASE+home+'#pdr-service'}],'primaryImageOfPage':{'@type':'ImageObject','url':og},'breadcrumb':{'@id':url+'#breadcrumbs'}},{'@type':'BreadcrumbList','@id':url+'#breadcrumbs','itemListElement':[{'@type':'ListItem','position':i+1,'name':t,'item':u} for i,(t,u) in enumerate(crumbs)]}]}
  if slug:
   person={'@type':'Person','name':DATA[slug].get('author','Serhii Zadorozhnii'),'jobTitle':author_title(DATA[slug],lang),'worksFor':{'@id':BASE+'/#business'}}
   dates={key:DATA[slug][key] for key in ('publicationDate','modified') if DATA[slug].get(key)}
   dates={('datePublished' if key=='publicationDate' else 'dateModified'):value for key,value in dates.items()}
   if DATA[slug].get('article'):
    schema['@graph'].append({'@type':'Article','@id':url+'#article','headline':d['h1'],'description':d['description'],'inLanguage':lang,'mainEntityOfPage':{'@id':url+'#webpage'},'author':person,'publisher':{'@id':BASE+'/#business'},'image':[BASE+'/'+VARIANTS[(slug,n)][-1]['file'] for n in range(1,len(d['alts'])+1)],**dates})
   else:schema['@graph'][0].update(author=person,**dates)
  body=breadcrumb+f'<section class="section"><div class="container case-heading"><p class="section__label">Gloss Garage · '+('Wrocław i okolice' if lang=='pl' else 'Вроцлав и окрестности')+f'</p><h1>{E(d["h1"])}</h1>'+(publication(DATA[slug],lang) if slug else '')+f'<p class="case-lead">{E(d["lead"])}</p></div></section>'
  if slug:
   if d.get('intro'):body+='<div class="container case-copy">'+paragraphs(d['intro'])+'</div>'
   body+=repair_detail(DATA[slug],lang,home)
   body+=f'<section class="section gallery"><div class="container"><h2>{E(d.get("gallery",c["gallery"]))}</h2><div class="case-gallery">'+''.join('<figure>'+photo(slug,n,lang)+f'<figcaption>{E(d.get("captions",d["alts"])[n-1])}</figcaption></figure>' for n,alt in enumerate(d['alts'],1))+'</div></div></section>'
   body+='<div class="section"><div class="container case-copy">'+''.join(f'<section><h2>{E(h)}</h2>{paragraphs(p)}</section>' for h,p in d['sections'])+'</div></div>'
   body+=author(DATA[slug],lang)
  else:
   body+='<section class="section gallery" aria-label="'+c['label']+'"><div class="container case-cards">'
   # Confirmed first-commit dates sort newest first; undated drafts follow dated work.
   ordered=sorted(reversed(list(DATA.items())),key=lambda item:item[1].get('publicationDate',''),reverse=True)
   for i,(s,car) in enumerate(ordered):
    img=photo(s,car.get('cover',1),lang,True)
    if not i:img=img.replace('loading="lazy"','loading="eager"')
    if i:img=img.replace('loading="eager"','loading="lazy"')
    model=car[lang].get('card_model',car['car'])
    body+=f'<article class="card case-card">{img}<div class="case-card__date">{publication(car,lang)}</div><h2>{E(model)}</h2><p class="case-card__description">{E(card_description(car,lang))}</p>{repair_card(car,lang)}<p class="case-tag">{c["tag"]}</p><a class="btn btn--black" href="{route(lang,s)}" aria-label="{E(car[lang].get("card_read",c["read"]))}: {E(model)}">{E(car[lang].get("card_read",c["read"]))}</a></article>'
   body+='</div></section>'
  body+=f'<section class="section contact case-cta"><div class="container case-copy"><h2>{E(d.get("cta",c["cta"]))}</h2><p>{E(d.get("cta_text",c["cta_text"]))}</p><div class="case-actions"><a class="btn btn--red" href="https://wa.me/380667835184" target="_blank" rel="noopener noreferrer">{E(d.get("whatsapp",c["whatsapp"]))}</a><a class="btn btn--outline" href="{home}#contact">{c["contact"]}</a></div>'
  if not slug:body+=f'<nav class="case-links" aria-label="{c["label"]}"><a href="{route(lang)}">{c["back"]}</a><a href="{home}#pdr">{c["service"]}</a></nav>'
  body+='</div></section>'
  if slug and DATA[slug].get('related'):
   related=''.join(f'<a href="{route(lang,other)}">{E(DATA[other]["car"])}</a>' for other in DATA[slug]['related'])
   body+='<nav class="container case-links" aria-label="'+c['label']+'">'+related+'</nav>'
  alternates='\n'.join(f'<link rel="alternate" hreflang="{l}" href="{BASE+route("pl" if l=="x-default" else l,slug)}">' for l in ('pl','ru','x-default'))
  meta=f'<title>{E(d["title"])}</title><meta name="description" content="{E(d["description"])}"><link rel="canonical" href="{url}">\n'+alternates
  social_title=d.get('og_title',d['title']);social_description=d.get('og_description',d['description'])
  for attr,name,value in [('property','og:type','website'),('property','og:title',social_title),('property','og:description',social_description),('property','og:url',url),('property','og:image',og),('property','og:image:width',str(IMAGES[og.removeprefix(BASE+'/')]['width'])),('property','og:image:height',str(IMAGES[og.removeprefix(BASE+'/')]['height'])),('property','og:image:alt',DATA[cover][lang]['alts'][cover_number-1]),('property','og:locale','pl_PL' if lang=='pl' else 'ru_RU'),('property','og:locale:alternate','ru_RU' if lang=='pl' else 'pl_PL'),('name','twitter:card','summary_large_image'),('name','twitter:title',social_title),('name','twitter:description',social_description),('name','twitter:image',og)]:meta+=f'\n<meta {attr}="{name}" content="{E(value)}">'
  document=f'<!doctype html>\n<html lang="{lang}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">\n{meta}\n<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">\n{fonts}<link rel="stylesheet" href="/styles/cases.css">\n{analytics}\n<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body class="case-page">\n{pageheader}\n<main>{body}</main>\n{footer}\n{mobile}\n</body></html>\n'
  path=ROOT/route(lang,slug).strip('/')/'index.html';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(document)
  seo.append(dict(url=url,title=d['title'],description=d['description'],canonical=url,hreflang={l:BASE+route('pl' if l=='x-default' else l,slug) for l in ('pl','ru','x-default')},og_image=og))
(ROOT/'docs/cases-seo.json').write_text(json.dumps(seo,ensure_ascii=False,indent=2)+'\n')
# Preserve non-case sitemap entries; replace the generated case/index block.
p=ROOT/'sitemap.xml';s=p.read_text();s=re.sub(r'\s*<!-- PDR CASES START -->.*?<!-- PDR CASES END -->\s*','\n',s,flags=re.S)
entries='\n  <!-- PDR CASES START -->\n'
for row in seo:
 entries+='  <url>\n    <loc>'+row['url']+'</loc>\n'+''.join(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{u}" />\n' for l,u in row['hreflang'].items())+'  </url>\n'
entries+='  <!-- PDR CASES END -->\n';p.write_text(s.replace('</urlset>',entries+'</urlset>'))
print('Generated',len(seo),'pages')
