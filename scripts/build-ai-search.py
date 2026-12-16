#!/usr/bin/env python3
"""Generate factual AI resources and linked JSON-LD from current HTML. No network.
HTML is authoritative. Run after build-cases.py; --check does not write files.
"""
from pathlib import Path
from urllib.parse import urlsplit
import argparse, json, re
from site_content import Parser, markdown, clean
from ai_public import about_resources, about_summary, catalog, md_link, new_resources
from author_profile import PROFILE, PROFILE_PATHS
from case_cards import repair_values, route
from public_content import CASES, PUBLIC, article_inline
from shared_chrome import AUTHOR, AUTHOR_ID, BUSINESS_ID as BUSINESS, business_entity, pdr_service_id, path as locale_path, LOCALES
ROOT=Path(__file__).resolve().parents[1]
BASE='https://gg-pdr.pl'
SCHEMA_RE=re.compile(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',re.S)
BEGIN='<!-- BEGIN GENERATED SEARCH -->'; END='<!-- END GENERATED SEARCH -->'

def discover():
    pages=[]
    for path in sorted(ROOT.rglob('*.html')):
        if any(x.startswith('.') or x == 'dist' for x in path.relative_to(ROOT).parts):continue
        source=path.read_text(); tree=Parser(source).root;tags=list(tree.all())
        meta={n.attrs.get('name',n.attrs.get('property')):n.attrs.get('content','') for n in tags if n.tag=='meta'}
        if 'noindex' in meta.get('robots',''):continue
        canonical=[n.attrs['href'] for n in tags if n.tag=='link' and n.attrs.get('rel')=='canonical']
        assert len(canonical)==1, path
        url=BASE+'/'+str(path.relative_to(ROOT)).removesuffix('index.html')
        assert canonical==[url],(path,canonical)
        lang=next(n.attrs['lang'] for n in tags if n.tag=='html')
        # The homepage's structured name is independent of the hero's display copy.
        title=PUBLIC[lang]['home_page_name'] if url in (BASE+'/',BASE+'/ru/',BASE+'/en/') else next(n.text() for n in tags if n.tag=='h1')
        pages.append(dict(path=path,source=source,tree=tree,tags=tags,url=url,meta=meta,lang=lang,title=title))
    return pages

def node(page, **attrs):
    return next(n for n in page['tags'] if all(n.attrs.get(k)==v for k,v in attrs.items()))

def faqs(page):
    return [(next((child for child in n.all() if child.has('pdr-faq__text')), next(n.all('h3'))).text(),
             next(n.all('p')).text()) for n in node(page,id='faq').all('section')]

def build(pages):
    lookup={p['url']:p for p in pages};home=lookup[BASE+'/']; output={};resources={}
    # Read the existing entity definition, never duplicate editorial business data.
    business=business_entity(home['source'])
    contacts=node(home,**{'class':'footer__contacts'})
    social=business['sameAs']; whatsapp=next(n.attrs['href'] for n in contacts.all('a') if 'wa.me/' in n.attrs.get('href',''))
    cases=[p for p in pages if re.fullmatch(r'/(?:(?:ru/)?realizacje|en/case-studies)/[^/]+/',urlsplit(p['url']).path)]
    plcases=[p for p in cases if p['lang']=='pl']
    def add(path,title,canonical,body,language='Polski'):
        content=f'# {title}\n\nŹródło HTML: [{title}]({canonical})\n\nJęzyk: {language}. HTML jest źródłem nadrzędnym.\n\n'+clean(body)
        output[ROOT/path]=content;resources[path]=(title,canonical)
    discovery='[Cennik]('+BASE+'/cennik/) · [Цены]('+BASE+'/ru/cennik/) · [Blog]('+BASE+'/blog/) · [Блог]('+BASE+'/ru/blog/)'
    discovery+='\n\n[Pricing]('+BASE+'/ai/pricing.md) · [Blog index]('+BASE+'/ai/blog.md) · [AI catalog]('+BASE+'/ai-catalog.json)'
    summary=business['description']+'\n\nPDR — Paintless Dent Repair / usuwanie wgnieceń bez lakierowania.'
    review_sections=[]
    for locale, heading in (('pl','Opinie naszych klientów'),('ru','Отзывы наших клиентов')):
        section=next(n for n in home['tags'] if n.attrs.get('id')=='reviews') if locale=='pl' else next(n for n in lookup[BASE+'/ru/']['tags'] if n.attrs.get('id')=='reviews')
        lines=['## '+heading+'\n']
        for card in section.all('article'):
            name=next(card.all('strong')).text()
            quote=next(card.all('blockquote')).text()
            note=next((small.text() for small in card.all('small') if small.text()),'')
            lines.append('### '+name+' · Google Maps · 5/5\n\n> '+quote.replace('\n','\n> ')+(('\n\n'+note) if note else ''))
        review_sections.append('\n\n'.join(lines))
    reviews_markdown='\n\n'.join(review_sections)
    contact=f"Firma: {business['name']}\n\nWitryna: [{BASE}/]({BASE}/)\n\nAdres: {business['address']['streetAddress']}, {business['address']['addressLocality']}, Polska.\n\nObszar obsługi: Wrocław i okolice. Adres warsztatu znajduje się w Radwanicach.\n\nTelefon: [{business['telephone']}](tel:{business['telephone']})\n\nWhatsApp: [{whatsapp}]({whatsapp})\n\nJęzyki witryny: polski (główny), rosyjski i angielski.\n\n"
    contact+='\n'.join(f'- [{"Instagram" if "instagram" in u else "Facebook"}]({u})' for u in social)
    contact+='\n\n[Formularz kontaktowy i wycena ze zdjęć]('+BASE+'/kontakt/) · [Контакты]('+BASE+'/ru/kontakt/).'
    add('ai/about.md','Gloss Garage — PDR, Wrocław i okolice',BASE+PROFILE_PATHS['pl'],
        summary+f'\n\n`{AUTHOR_ID}` → `{BUSINESS}` → `{pdr_service_id("pl")}` / `{pdr_service_id("ru")}`\n\n'
        +contact+'\n\n[Usługi PDR]('+BASE+'/#pdr) · [Wykonane naprawy]('+BASE+'/realizacje/)\n\n'+discovery+'\n\n'+reviews_markdown+'\n\n'+about_summary(),
        language='Polski / Русский')
    services=node(home,id='pdr')
    servicebody='Metoda wszystkich poniższych napraw: PDR (Paintless Dent Repair). Obszar: Wrocław i okolice.\n\n'
    for card in services.all('article'):
        servicebody+='## '+next(card.all('h3')).text()+'\n\n'+next(card.all('p')).text()+'\n\nRozwiązanie: usunięcie wgniecenia metodą PDR, po ocenie możliwości naprawy. [Usługa i kontakt]('+BASE+'/#pdr).\n\n'
    servicebody+='## Udokumentowane przykłady\n\n'+'\n'.join('- ['+p['title']+']('+p['url']+')' for p in plcases)
    add('ai/services.md','Usługi Gloss Garage',BASE+'/#pdr',servicebody+'\n\n'+discovery)
    pdrbody=markdown(next(n for n in services.all('div') if n.has('section__head')),BASE+'/')
    pdrbody+='\n\n## Ocena, korzyści i ograniczenia\n\n'+'\n\n'.join('### '+q+'\n\n'+a for q,a in faqs(home)[:5])
    add('ai/pdr.md','PDR — Paintless Dent Repair',BASE+'/#pdr',pdrbody+'\n\n'+discovery)
    add('ai/faq.md','Pytania o naprawę PDR w Gloss Garage',BASE+'/#faq','\n\n'.join('## '+q+'\n\n'+a for q,a in faqs(home))+'\n\n'+discovery)
    add('ai/contact.md','Kontakt — Gloss Garage',BASE+'/kontakt/',contact+'\n\n'+discovery)
    body='Gloss Garage wykonuje naprawy PDR we Wrocławiu i okolicach. Poniżej udokumentowane realizacje; podpisy zdjęć opisują poszczególne ujęcia.\n\n'
    body+='Autor: '+md_link('Serhii Zadorozhnii',BASE+PROFILE_PATHS['pl'])+' · '+md_link('Профиль мастера',BASE+PROFILE_PATHS['ru'])+'\n\n'
    data=CASES
    for p in plcases:
        slug=p['path'].parent.name;d=data[slug]
        body+='## '+d['pl'].get('car',d['car'])+'\n\nProblem: '+d['pl']['damage']+'.\n\nRozwiązanie: naprawa metodą PDR bez ponownego lakierowania.\n\n[Pełny opis HTML]('+p['url']+') · [Markdown]('+p['url']+'index.md) · [Русский]('+BASE+'/ru/realizacje/'+slug+'/) · [Markdown RU]('+BASE+'/ru/realizacje/'+slug+'/index.md).\n\n'
        duration,cost=repair_values(d,'pl')
        if d.get('repairDurationMinutes') is not None:
            body+=f'Czas naprawy: {duration}.\n\n'
        if d.get('repairCostPLN') is not None:
            body+=f'Koszt naprawy: {cost}.\n\n'
        if d.get('repairCity'):
            body+=f'Miejsce naprawy: {d["repairCity"]}.\n\n'
    add('ai/realizacje.md','Realizacje PDR — Gloss Garage',BASE+'/realizacje/',body+'\n\n'+discovery)
    for p in cases:
        if p['lang']=='en':continue
        ru=p['lang']=='ru';slug=p['path'].parent.name;d=data[slug];lang=p['lang'];root='/ru/' if ru else '/'
        copy=d[lang]
        details=copy.get('repair_details')
        model=copy.get('car',d['car'])
        if model!=d['car']:model+=f' ({d["car"]})'
        fields=[('Автомобиль' if ru else 'Samochód',model),('Повреждение' if ru else 'Uszkodzenie',copy['damage']),
                ('Метод' if ru else 'Metoda',f'PDR — Paintless Dent Repair · `{pdr_service_id(lang)}`'),
                ('Автор' if ru else 'Autor',md_link(d['author'],BASE+PROFILE_PATHS[lang])+f' — {AUTHOR[lang]} · `{AUTHOR_ID}`'),
                ('Исполнитель' if ru else 'Wykonawca',f'Gloss Garage · `{BUSINESS}`')]
        if d.get('damageLocation'):
            fields.append(('Элемент кузова' if ru else 'Element karoserii',d['damageLocation'][lang]))
        if d.get('repairCity'):
            fields.append(('Место ремонта' if ru else 'Miejsce naprawy',d['repairCity']))
        if d.get('publicationDate'):
            fields.append(('Дата публикации' if ru else 'Data publikacji',d['publicationDate']))
        text='# '+p['title']+'\n\n'+('Источник HTML' if ru else 'Źródło HTML')+': ['+p['title']+']('+p['url']+')\n\n'+('Язык: Русский. HTML — основной источник.' if ru else 'Język: Polski. HTML jest źródłem nadrzędnym.')+'\n\n'
        text+=f'`{p["url"]}#article`\n\n'+'\n'.join('- '+k+': '+v for k,v in fields)+'\n\n'+copy['lead']+'\n\n'
        if copy.get('intro'):text+=copy['intro']+'\n\n'
        duration,cost=repair_values(d,lang)
        details_title=details['title'] if details else ('Детали выполненной работы' if ru else 'Szczegóły realizacji')
        text+='## '+details_title+'\n\n'
        facts=[]
        if d.get('repairDurationMinutes') is not None:
            facts.append(f'- {"Время ремонта" if ru else "Czas naprawy"}: {duration}')
        if d.get('repairCostPLN') is not None:
            facts.append(f'- {"Стоимость ремонта" if ru else "Koszt naprawy"}: {cost}')
        text+='\n'.join(facts)
        if facts:text+='\n'
        text+='\n- '+('Технология: PDR\n- Покраска: Нет' if ru else 'Technologia: PDR\n- Lakierowanie: Nie')+'\n\n'
        repair=node(p, **{'class':'container case-repair'})
        text+=''.join(markdown(paragraph,p['url']).strip()+'\n\n' for paragraph in repair.all('p'))
        sections='\n\n'.join(('## '+h+'\n\n' if h else '')+article_inline(section.strip(),lang,lambda label,url:f'[{label}]({BASE+url})') for h,section in copy['sections'])
        gallery='## '+copy.get('gallery','Фотографии' if ru else 'Zdjęcia')+'\n\n'+'\n\n'.join(markdown(n,p['url']) for n in p['tree'].all('figure'))
        text+=gallery+'\n\n'+sections
        if copy.get('answers'):
            text+='\n\n## '+('Вопросы и ответы' if ru else 'Pytania i odpowiedzi')+'\n\n'
            text+='\n\n'.join('### '+q+'\n\n'+a for q,a in copy['answers'])
        text+='\n\n['+('Услуги PDR' if ru else 'Usługi PDR')+']('+BASE+root+'#pdr) · ['+('Контакты' if ru else 'Kontakt')+']('+BASE+root+'kontakt/)\n'
        related=[md_link(data[other]['car'],BASE+route(lang,other)) for other in d.get('related',[])]
        if related:
            text+='\n'+' · '.join(related)+'\n'
        target=p['path'].with_suffix('.md');output[target]=clean(text);resources[str(target.relative_to(ROOT))]=(p['title'],p['url'])
    for target,title,canonical,body in (*new_resources(),*about_resources()):
        output[ROOT/target]=clean('# '+title+'\n\n'+body)
        resources[target]=(title,canonical)
    for p in (page for page in pages if urlsplit(page['url']).path in ('/polityka-prywatnosci/','/ru/polityka-prywatnosci/')):
        text='# '+p['title']+'\n\n'+('Źródło HTML' if p['lang']=='pl' else 'Источник HTML')+': ['+p['title']+']('+p['url']+')\n\n'
        text+=('Język: Polski. HTML jest źródłem nadrzędnym.' if p['lang']=='pl' else 'Язык: Русский. HTML — основной источник.')+'\n\n'
        for section in p['tree'].all('section'):
            if section.attrs.get('class') != 'container article-content':continue
            heading=next(section.all('h2'),None)
            if heading:text+='## '+heading.text()+'\n\n'
            text+='\n\n'.join(markdown(node,p['url']) for node in section.all('p'))+'\n\n'
        resource=str(p['path'].with_suffix('.md').relative_to(ROOT))
        output[p['path'].with_suffix('.md')]=clean(text)
        resources[resource]=(p['title'],p['url'])
    for p in pages:
        if p['lang'] != 'en': continue
        main = next(p['tree'].all('main'))
        target = p['path'].with_suffix('.md')
        content = '# '+p['title']+'\n\nHTML source: ['+p['title']+']('+p['url']+')\n\nLanguage: English (en). HTML is authoritative.\n\n'+markdown(main,p['url'])
        output[target]=clean(content)
        resources[str(target.relative_to(ROOT))]=(p['title'],p['url'])
    for name, section in (('about','about/'),('contact','contact/'),('pricing','pricing/'),('blog','blog/'),('realizacje','case-studies/'),('faq','#faq'),('pdr','#pdr'),('services','#pdr')):
        target=ROOT/'ai'/f'{name}.md'
        output[target]=clean(output[target]+'\n\nEnglish: [HTML]('+BASE+'/en/'+section+') · [Markdown]('+BASE+'/en/'+(section if not section.startswith('#') else '')+'index.md)')
    company=[n.text() for n in node(home, **{'class':'footer__company'}).all('dd')]
    output[ROOT/'ai-catalog.json']=json.dumps(catalog(pages,business,company,resources),ensure_ascii=False,indent=2)+'\n'
    address_text=business["address"]["streetAddress"]+", "+business["address"].get("postalCode","")+" "+business["address"]["addressLocality"]+", Polska"
    llms='# Gloss Garage\n\n> '+summary.replace('\n\n',' ')+'\n\nAdres: '+address_text+'. Obszar obsługi: Wrocław i okolice.\nJęzyki witryny: polski (główny), rosyjski i angielski. Canonical website: '+BASE+'/.\nTelefon: '+business['telephone']+'. WhatsApp: '+whatsapp+'.\nHTML pozostaje nadrzędnym źródłem; Markdown to uzupełniająca reprezentacja.\n\n## Główne strony\n\n'
    for title,url in [('Gloss Garage',BASE+'/'),('Usługi PDR — wgniecenia parkingowe, po gradobiciu, trudne elementy',BASE+'/#pdr'),('Realizacje',BASE+'/realizacje/'),('Kontakt i wycena',BASE+'/kontakt/'),('Контакты',BASE+'/ru/kontakt/'),('Cennik',BASE+'/cennik/'),('Цены',BASE+'/ru/cennik/'),('Polityka prywatności i cookies',BASE+'/polityka-prywatnosci/'),('Политика конфиденциальности и cookies',BASE+'/ru/polityka-prywatnosci/'),('Blog',BASE+'/blog/'),('Блог',BASE+'/ru/blog/'),('FAQ',BASE+'/#faq'),('Русская версия',BASE+'/ru/')]:llms+='- ['+title+']('+url+')\n'
    llms+='\n## English\n\n'+''.join('- ['+title+']('+canonical+') · [Markdown]('+BASE+'/'+target+')\n' for target,(title,canonical) in resources.items() if target.startswith('en/'))
    llms+='\n## Realizacje\n\n'+''.join('- ['+p['title']+']('+p['url']+') · [Markdown]('+p['url']+'index.md)\n' for p in cases)
    llms+='\n## Artykuły / Статьи\n\n'+''.join('- ['+title+']('+canonical+') · [Markdown]('+BASE+'/'+target+')\n' for target,(title,canonical) in resources.items() if target.startswith(('blog/','ru/blog/')))
    llms+='\n## '+AUTHOR['name']+'\n\n'+PROFILE['pl']['person_description']+f'\n\n`{AUTHOR_ID}` → `{BUSINESS}` → `{pdr_service_id("pl")}` / `{pdr_service_id("ru")}`\n\n'
    for label,lang in [('O nas','pl'),('О нас','ru')]:
        href=BASE+PROFILE_PATHS[lang]
        llms+='- '+md_link(label,href)+' · '+md_link('Markdown',href+'index.md')+'\n'
    llms+='\n## Materiały AI-readable\n\n'+''.join('- ['+title+']('+BASE+'/'+path+')\n' for path,(title,_) in resources.items() if path.startswith('ai/'))
    llms+='- [AI catalog]('+BASE+'/ai-catalog.json)\n'
    llms+='- [Pełny dokument wiedzy]('+BASE+'/llms-full.txt)\n'
    output[ROOT/'llms.txt']=llms
    output[ROOT/'llms-full.txt']='# Gloss Garage — pełny dokument wiedzy\n\nPolski jest językiem głównym. HTML pozostaje źródłem nadrzędnym.\n\n'+'\n\n'.join(output[ROOT/path] for path in resources)
    # Add schema with existing business identity; retain the existing AutoRepair block.
    for p in pages:
        url=p['url'];ru=p['lang']=='ru';homeurl=BASE+locale_path(p['lang']);serviceid=pdr_service_id(p['lang'])
        original=re.sub(re.escape(BEGIN)+r'.*?'+re.escape(END)+r'\n?', '',p['source'],flags=re.S)
        original=re.sub(r'<meta property="og:locale:alternate"[^>]*>\s*','',original)
        original=original.replace('</head>', ''.join(f'<meta property="og:locale:alternate" content="{locale}">\n' for code,locale in LOCALES.items() if code != p['lang'])+'</head>',1)
        graph=[]
        if url==homeurl:
            graph=[{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':'Gloss Garage','inLanguage':['pl','ru','en'],'publisher':{'@id':BUSINESS}},
                   {'@type':'WebPage','@id':url+'#webpage','url':url,'name':p['title'],'inLanguage':p['lang'],'isPartOf':{'@id':BASE+'/#website'},'about':{'@id':BUSINESS}},
                   {'@type':'Service','@id':serviceid,'url':homeurl+'#pdr','name':{'pl':'Usuwanie wgnieceń bez lakierowania (PDR)','ru':'Удаление вмятин без покраски (PDR)','en':'Paintless Dent Repair (PDR)'}[p['lang']],'serviceType':{'pl':'Usuwanie wgnieceń bez lakierowania (PDR)','ru':'Удаление вмятин без покраски (PDR)','en':'Paintless Dent Repair (PDR)'}[p['lang']],'provider':{'@id':BUSINESS},'areaServed':business['areaServed'],'subjectOf':[{'@id':c['url']+'#article'} for c in cases if c['lang']==p['lang']]},
                   {'@type':'FAQPage','@id':url+'#faq','url':url+'#faq','inLanguage':p['lang'],'isPartOf':{'@id':url+'#webpage'},'mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faqs(p)]}]
        elif re.fullmatch(r'/(?:(?:ru/)?realizacje|en/case-studies)/[^/]+/',urlsplit(url).path) and any(n.attrs.get('id')=='faq' for n in p['tags']):
            graph=[{'@type':'FAQPage','@id':url+'#faq','url':url+'#faq','inLanguage':p['lang'],
                    'isPartOf':{'@id':url+'#webpage'},
                    'mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faqs(p)]}]
        resource=str(p['path'].with_suffix('.md').relative_to(ROOT))
        topics={'/':'about','/realizacje/':'realizacje','/cennik/':'pricing','/ru/cennik/':'pricing','/blog/':'blog','/ru/blog/':'blog'}
        topic=topics.get(urlsplit(url).path)
        md=BASE+'/'+resource if resource in resources else BASE+'/ai/'+topic+'.md' if topic else None
        block=BEGIN+'\n<link rel="describedby" href="/llms.txt">\n'
        if md:block+='<link rel="alternate" type="text/markdown" href="'+md+'">\n'
        if graph:block+='<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False)+'</script>\n'
        block+=END+'\n'
        output[p['path']]=original.replace('</head>',block+'</head>',1)
    headers='# BEGIN GENERATED AI HEADERS\n'
    for path,(_,canonical) in resources.items():
        headers+='\n/'+path+'\n  Content-Type: text/markdown; charset=utf-8\n  X-Content-Type-Options: nosniff\n  X-Robots-Tag: noindex, follow\n'
        # Only HTML page representations receive a canonical; /ai/* are technical resources.
        if not path.startswith('ai/'):
            headers+='  Link: <'+canonical+'>; rel="canonical"\n'
    for name in ('llms.txt','llms-full.txt'):
        headers+='\n/'+name+'\n  Content-Type: text/plain; charset=utf-8\n  X-Content-Type-Options: nosniff\n  X-Robots-Tag: noindex, follow\n'
    headers+='\n/ai-catalog.json\n  Content-Type: application/json; charset=utf-8\n  X-Content-Type-Options: nosniff\n  X-Robots-Tag: noindex, follow\n'
    headers+='# END GENERATED AI HEADERS\n'
    h=ROOT/'_headers';existing=h.read_text() if h.exists() else ''
    pattern=r'# BEGIN GENERATED AI HEADERS.*?# END GENERATED AI HEADERS\n?'
    output[h]=re.sub(pattern,lambda _:headers,existing,flags=re.S) if '# BEGIN GENERATED AI HEADERS' in existing else existing+headers
    return output

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');args=ap.parse_args()
    output=build(discover());stale=[]
    for path,text in output.items():
        if not path.exists() or path.read_text()!=text:
            stale.append(str(path.relative_to(ROOT)))
            if not args.check:path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
    expected={p for p in output if p.suffix=='.md'}
    orphans=[str(p.relative_to(ROOT)) for base in ('ai','realizacje','ru/realizacje','blog','ru/blog','o-nas','ru/o-nas','en') for p in (ROOT/base).rglob('*.md') if p not in expected]
    print(json.dumps({'stale' if args.check else 'updated':stale,'orphans_require_review':orphans},ensure_ascii=False,indent=2))
    if orphans or args.check and stale:raise SystemExit(1)
if __name__=='__main__':main()
