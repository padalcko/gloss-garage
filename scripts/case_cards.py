"""Shared formatting and rendering for the realization cards."""
import html
import json
from datetime import date
from public_content import CASES as DATA
from shared_chrome import ROOT, path

ORDERED=sorted(reversed(list(DATA.items())),key=lambda item:item[1].get('publicationDate',''),reverse=True)
IMAGE_ROWS=json.loads((ROOT/'docs/image-audit.json').read_text())
IMAGES={v['file']:v for row in IMAGE_ROWS for v in row['variants']}
VARIANTS={(row['slug'],row['number']):row['variants'] for row in IMAGE_ROWS}
E=lambda s:html.escape(s,quote=True)
def publication(row,lang):
 value=row.get('publicationDate',row.get('published'))
 if not value:return ''
 date.fromisoformat(value)
 label={'pl':'Data publikacji','ru':'Дата публикации','en':'Published'}[lang]
 return f'<p class="case-date">{label}: <time datetime="{value}">{date.fromisoformat(value):%d.%m.%Y}</time></p>'
def repair_values(row,lang):
 minutes=row.get('repairDurationMinutes')
 cost=row.get('repairCostPLN')
 duration=None if minutes is None else ((f'{minutes // 60} godz.' if lang=='pl' else f'{minutes // 60} часа' if minutes // 60 in (3,4) else f'{minutes // 60} час') if minutes % 60==0 else f'{minutes} '+('min' if lang=='pl' else 'мин'))
 if lang=='en' and minutes is not None: duration=f'{minutes//60} h' if minutes%60==0 else f'{minutes} min'
 return row[lang].get('duration',duration) if duration is not None else None, None if cost is None else f'{cost} '+('PLN' if lang=='en' else 'zł')
def repair_card(row,lang):
 duration,cost=repair_values(row,lang)
 labels=('Czas naprawy','Koszt') if lang=='pl' else ('Время ремонта','Стоимость')
 if lang=='en': labels=('Repair time','Cost')
 icons=("<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\" aria-hidden=\"true\"><circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 7v5l3 2\"/></svg>","<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\" aria-hidden=\"true\"><rect x=\"3\" y=\"6\" width=\"18\" height=\"14\" rx=\"2\"/><path d=\"M3 10h18M6 6V4h13\"/></svg>")
 facts=''.join(f'<div class="case-fact">{icon}<span class="case-fact__text"><span class="case-fact__label">{label}</span><strong>{E(value)}</strong></span></div>' for icon,label,value in zip(icons,labels,(duration,cost)) if value is not None)
 return '<div class="case-facts case-facts--card">'+facts+'</div>' if facts else ''
def card_description(row,lang):
 damage=row[lang]['damage'].strip()
 return damage[0].upper()+damage[1:].rstrip('.')+'.'
COPY={
'pl':dict(label='Realizacje',home='Strona główna',title='Realizacje PDR we Wrocławiu — zdjęcia napraw | Gloss Garage',description='Rzeczywiste naprawy PDR w Gloss Garage we Wrocławiu i okolicach. Zobacz zdjęcia i opisy usuwania wgnieceń z drzwi i błotników bez lakierowania.',h1='Realizacje Gloss Garage — naprawy PDR',lead='Rzeczywiste samochody, konkretne uszkodzenia i naprawy wykonane w Gloss Garage we Wrocławiu i okolicach. Pokazujemy przykłady wgnieceń, które udało się usunąć bez tradycyjnego lakierowania.',gallery='Zdjęcia realizacji',read='Zobacz realizację',tag='PDR · bez lakierowania',cta='Masz podobne wgniecenie?',cta_text='Wyślij nam zdjęcia uszkodzenia z kilku perspektyw. Ocenimy wstępnie, czy można je usunąć metodą PDR bez lakierowania. Ostateczny dobór metody wymaga oględzin.',whatsapp='Wyślij zdjęcia przez WhatsApp',contact='Kontakt',back='Wszystkie realizacje',service='Usługi PDR',crumb='Ścieżka nawigacji'),
'ru':dict(label='Наши работы',home='Главная',title='Работы Gloss Garage — примеры ремонта PDR во Вроцлаве',description='Реальные работы Gloss Garage во Вроцлаве и окрестностях. Фото и описания удаления вмятин на дверях и крыльях методом PDR без покраски.',h1='Работы Gloss Garage — ремонт PDR',lead='Реальные автомобили, конкретные повреждения и ремонт, выполненный Gloss Garage во Вроцлаве и окрестностях. Показываем примеры вмятин, которые удалось удалить без традиционной покраски.',gallery='Фотографии работы',read='Посмотреть работу',tag='PDR · без покраски',cta='У вас похожая вмятина?',cta_text='Отправьте фотографии повреждения с разных ракурсов. Предварительно оценим, можно ли удалить вмятину методом PDR без покраски. Окончательный выбор метода возможен после осмотра.',whatsapp='Отправить фото в WhatsApp',contact='Контакты',back='Все работы',service='Услуги PDR',crumb='Навигационная цепочка')}
COPY['en']=dict(label='Case studies',home='Home',title='PDR case studies in Wrocław | Gloss Garage',description='Real paintless dent repairs by Gloss Garage in Wrocław and the surrounding area. See authentic photographs and repair descriptions.',h1='Gloss Garage PDR case studies',lead='Real cars, real damage and completed repairs in Wrocław and the surrounding area. Explore dents repaired without conventional repainting.',gallery='Repair photographs',read='View case study',tag='PDR · no repainting',cta='Have a similar dent?',cta_text='Send photographs from several angles. We can make a preliminary assessment; the final repair method requires an inspection.',whatsapp='Send photos via WhatsApp',contact='Contact',back='All case studies',service='PDR services',crumb='Breadcrumb')
def route(lang,slug=''):
 return path(lang,'realizacje/'+(slug+'/' if slug else ''))
def photo(slug,n,lang,card=False,compact=False):
 sizes='(min-width: 1212px) 329px, (min-width: 981px) calc((100vw - 226px) / 3), (min-width: 621px) calc((100vw - 152px) / 2), calc(100vw - 74px)' if card else '(min-width: 1212px) 576px, (min-width: 621px) calc((100vw - 60px) / 2), calc(100vw - 28px)'
 if compact:sizes='(min-width: 1212px) 236px, (min-width: 981px) 25vw, (min-width: 621px) 50vw, calc(100vw - 72px)'
 # Cards and gallery follow introductory text; first image is eager, others lazy.
 loading='eager' if n==1 else 'lazy'
 variants=VARIANTS[(slug,n)]
 dimensions=variants[-1]
 return f'<img src="/{next(v["file"] for v in variants if v["width"]==540)}" srcset="'+', '.join(f'/{v["file"]} {v["width"]}w' for v in variants)+f'" sizes="{sizes}" width="{dimensions["width"]}" height="{dimensions["height"]}" loading="{loading}" decoding="async" alt="{E(DATA[slug][lang]["alts"][n-1])}">'
def case_card(slug,row,lang,first=False,compact=False):
 c=COPY[lang]
 image=photo(slug,row.get('cover',1),lang,True,compact)
 image=image.replace('loading="lazy"','loading="eager"') if first else image.replace('loading="eager"','loading="lazy"')
 model=row[lang].get('card_model',row['car'])
 label=E(c['read'])
 heading='h3' if compact else 'h2'
 location=row.get('location','Wrocław')
 if isinstance(location,dict):location=location[lang]
 elif lang=='ru' and location=='Wrocław':location='Вроцлав'
 city=f'<p class="case-card__city">{E(location)}</p>' if compact else ''
 return f'<article class="card case-card">{image}<div class="case-card__date">{publication(row,lang)}</div><{heading}>{E(model)}</{heading}><p class="case-card__description">{E(card_description(row,lang))}</p>{city}{repair_card(row,lang)}<p class="case-tag">{c["tag"]}</p><a class="btn btn--black" href="{route(lang,slug)}" aria-label="{label}: {E(model)}">{label}</a></article>'

