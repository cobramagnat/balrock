from html import escape
from pathlib import Path
from shutil import copy2, copytree
from urllib.parse import quote
from content import LANGS, TEXT, WATER, ROCK, HISTORY, PEOPLE, ALBUMS, PROJECT_DETAILS

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
ROUTES = {
    'home': ('', '', ''),
    'services': ('teenused', 'services', 'uslugi'),
    'water': ('puurkaevud', 'water-wells', 'skvazhiny'),
    'rock': ('lohketood', 'civil-blasting', 'vzryvnye-raboty'),
    'projects': ('tehtud-tood', 'our-work', 'raboty'),
    'company': ('ettevottest', 'about', 'o-kompanii'),
    'contact': ('kontakt', 'contact', 'kontakty'),
    'quote': ('hinnaparing', 'quote', 'zapros'),
    'request': ('kusi-pakkumist', 'request-a-quote', 'zapros-tseny'),
}
NAV = ('services', 'projects', 'company', 'contact')
LABELS = {'et': 'Eesti', 'en': 'English', 'ru': 'Русский'}
MAP = "https://www.google.com/maps/search/?api=1&amp;query=" + quote("Üksnurme tee 16, Üksnurme küla, Saku vald")
LOGO = '<span class="mark" aria-hidden="true"><i></i><i></i><i></i></span><span class="wordmark">Bal<span>Rock</span></span>'

def path(page, language):
    segment = ROUTES[page][LANGS.index(language)]
    bits = [x for x in ('' if language == 'et' else language, segment) if x]
    return '/'.join(bits)

class Page:
    def __init__(self, page, lang):
        self.page, self.lang = page, lang
        self.path = path(page, lang)
        self.root = '../' * len(self.path.split('/')) if self.path else './'

    def t(self, key):
        return TEXT[key][self.lang]

    def href(self, page, lang=None):
        target = path(page, lang or self.lang)
        return self.root + (target + '/' if target else '')

    def asset(self, file):
        return self.root + 'assets/' + file

    def button(self, page, key=None, kind='primary'):
        return f'<a class="button {kind}" href="{self.href(page)}">{self.t(key or page)}</a>'

    def picture(self, stem, alt='', priority=False):
        lazy = 'fetchpriority="high"' if priority else 'loading="lazy" decoding="async"'
        return f'<img src="{self.asset(stem + ".webp")}" alt="{escape(alt)}" {lazy}>'

    def section_header(self, title, action=''):
        return f'<div class="section-head"><h2>{title}</h2>{action}</div>'

    def intro(self, title, lead, kicker=None, photo=None, action='', compact=False):
        visual = f'<div class="page-visual">{self.picture(photo, title, True)}</div>' if photo else '<div class="sediment" aria-hidden="true"></div>'
        cat = f'<p class="eyebrow">{kicker}</p>' if kicker else ''
        style = ' compact-hero' if compact else ''
        return f'<section class="page-hero{style}"><div class="container page-hero-grid"><div class="page-hero-copy">{cat}<h1>{title}</h1><p class="lead">{lead}</p>{action}</div>{visual}</div></section>'

    def service_cards(self):
        chunks = []
        for key, photo in [('water', 'Picture-2413'), ('rock', '201')]:
            chunks.append(f'''<article class="service-card">
<a class="service-hit" href="{self.href(key)}" aria-label="{self.t(key)}">
<div class="service-photo {key}">{self.picture(photo)}</div>
<div class="service-copy"><h3>{self.t(key)}</h3><p>{self.t(key + '_intro')}</p>
<span class="text-link" aria-hidden="true">{self.t('hero_service')}</span></div></a></article>''')
        return '<div class="service-grid">' + ''.join(chunks) + '</div>'

    def album(self, idx, cover=None, illustrative=False):
        cat, title, photos = ALBUMS[idx]
        label = self.t(cat)
        images = ' '.join(self.asset(photo + '.webp') for photo in photos)
        note = {'et': 'Illustratiivne foto', 'en': 'Illustrative image', 'ru': 'Иллюстрация'}[self.lang]
        photo_note = f'<span class="work-photo-note" aria-hidden="true">{note}</span>' if illustrative else ''
        alt = f'{title[self.lang]} · {note}' if illustrative else title[self.lang]
        detail = PROJECT_DETAILS.get(idx, {}).get(self.lang, '')
        description = f'<p class="project-facts">{detail}</p>' if detail and self.page != 'home' else ''
        source = f'<a class="project-source" href="https://balrock.ee/fotogalerii/kaevupuurimine/">{self.t("project_source")}</a>' if detail and self.page == 'projects' else ''
        heading = 'h2' if self.page == 'projects' else 'h3'
        return f'''<article class="work-card" data-category="{cat}" data-album="{images}" data-title="{escape(title[self.lang])}" data-detail="{escape(detail)}">
<a class="work-image" href="{self.asset(photos[0] + '.webp')}" data-gallery>{self.picture(cover or photos[0], alt)}{photo_note}<span aria-hidden="true" class="view-photo">+</span></a>
<div class="work-meta"><p class="eyebrow">{label}</p><{heading}>{title[self.lang]}</{heading}>{description}{source}</div></article>'''

    def callout(self, project='request', key='quote'):
        return f'''<section class="callout"><div class="container callout-inner"><h2>{self.t('project_prompt')}</h2><div class="actions">
{self.button(project,key)}<a class="button outline" href="tel:+3726705077">+372 6705 077</a></div></div></section>'''

    def home(self):
        scenes = (
            ('water', 'hero-water', 'hero_water', 'hero_water_photo', self.href('quote'), 'quote_title'),
            ('rock', 'hero', 'rock', 'photo_note', self.href('contact') + '#juri-jarvet', 'rock_request'),
        )
        switches = []
        pictures = []
        panels = []
        for i, (service, asset, label, caption, href, action) in enumerate(scenes):
            active = i == 0
            pressed = str(active).lower()
            visible = ' is-active' if active else ''
            display = str(not active).lower()
            switches.append(f'''<button type="button" class="hero-switch" data-service="{service}" aria-pressed="{pressed}" aria-controls="hero-{service}">{self.t(label)}</button>''')
            pictures.append(f'''<figure class="hero-scene{visible}" data-scene="{service}" aria-hidden="{display}">
{self.picture(asset, '', active)}<figcaption>{self.t(caption)}</figcaption></figure>''')
            panels.append(f'''<div class="hero-details{visible}" id="hero-{service}" data-hero-panel="{service}" aria-hidden="{display}">
<p class="lead hero-description">{self.t(service + '_intro')}</p>
<div class="actions"><a class="button primary" href="{href}">{self.t(action)}</a>
<a class="button outline" href="{self.href(service)}">{self.t('hero_service')}</a></div></div>''')
        return f'''<section class="interactive-hero" data-hero>
<div class="hero-visual">{''.join(pictures)}</div>
<div class="hero-frame container"><div class="hero-content">
<h1>{self.t('headline')}</h1>
<div class="hero-picker" role="group" aria-label="{self.t('services')}" hidden>{''.join(switches)}</div>
<div class="hero-panels">{''.join(panels)}</div>
</div></div>
</section>
<div class="proof"><div class="container proof-grid"><p>{self.t('years')}</p><p>{self.t('water_total')}</p><p>{self.t('markets')}</p></div></div>
<section class="section container">{self.section_header(self.t('service_overview'))}{self.service_cards()}</section>
<section class="section archive home-projects"><div class="container">{self.section_header(self.t('projects'), self.button('projects', 'all', 'ink'))}
<p class="carousel-hint carousel-swipe-hint">{self.t('carousel_swipe_hint')}</p>
<p class="carousel-hint" hidden>{self.t('carousel_hint')}</p>
<div class="work-grid featured">{self.album(0, 'well-winter-cover', True)}{self.album(2)}{self.album(3, 'P10100661')}{self.album(1, 'well-forest-cover', True)}{self.album(4, 'Picture-2413')}</div></div></section>
<section class="section container about-split"><figure class="about-image">
{self.picture('about-fieldwork', self.t('fieldwork_alt'))}
<figcaption>{self.t('illustrative_image')}</figcaption></figure>
<div><p class="eyebrow">{self.t('company')}</p><h2>{self.t('company_title')}</h2><p>{self.t('company_intro')} {self.t('company_more')}</p>{self.button('company',kind='ink')}</div></section>
{self.callout()}'''

    def services(self):
        return self.intro(self.t('services'), self.t('intro')) + f'<section class="section container">{self.service_cards()}</section>' + self.callout()

    def detail(self, page):
        is_water = page == 'water'
        photo = 'Picture-2413' if is_water else '201'
        category = 'drilling' if is_water else 'rock'
        content = WATER if is_water else ROCK
        action = self.button('quote', 'quote_title') if is_water else self.rock_button()
        items = ''.join(f'<div class="service-row"><h3>{name[self.lang]}</h3><p>{desc[self.lang]}</p></div>' for name, desc in content)
        related = ''.join(self.album(i) for i in ([0, 1, 2] if is_water else [3]))
        return self.intro(self.t(page), self.t(page+'_intro'), self.t('services'), photo, action) + f'''
<section class="section container rows"><h2 class="service-section-title">{self.t('service_details')}</h2>{items}</section>
<section class="section archive"><div class="container">{self.section_header(self.t('projects'),f'<a class="button ink" href="{self.href("projects")}#{category}">{self.t("all")}</a>')}
<div class="work-grid">{related}</div></div></section>{self.callout('quote','quote_title') if is_water else self.rock_callout()}'''

    def projects(self):
        filters = ''.join(f'<a href="#{key}" data-filter="{key}" aria-current="{str(key=="all").lower()}">{self.t(key)}</a>' for key in ('all','drilling','pump','rock'))
        return self.intro(self.t('projects'),self.t('projects_intro'),compact=True) + f'''<section class="section container project-list">
<nav class="filters" aria-label="{self.t('projects')}">{filters}</nav>
<div class="work-grid gallery-grid">{''.join(self.album(i) for i in range(len(ALBUMS)))}</div></section>{self.callout()}'''

    def company(self):
        timeline = ''.join(f'<div><strong>{year}</strong><p>{desc[self.lang]}</p></div>' for year,desc in HISTORY)
        return self.intro(self.t('company_title'),self.t('company_intro'),self.t('company'),'1015_61') + f'''
<section class="section container company-grid"><div><h2>{self.t('years')}</h2><p>{self.t('company_more')}</p></div><div class="award">{self.picture('tunnustus','Creditinfo · Edukas Eesti Ettevõte')}</div></section>
<section class="section archive"><div class="container"><h2>{self.t('history')}</h2><div class="timeline">{timeline}</div></div></section>
{self.callout('contact','contact')}'''

    def contact(self):
        cards = ''.join(f'''<article class="person"{(' id="juri-jarvet" tabindex="-1"' if mail == 'juri.jarvet' else '')}><h3>{name}</h3><p>{role[self.lang]}</p><a href="tel:+372{phone.replace(' ','')}">+372 {phone}</a><a href="mailto:{mail}@balrock.ee">{mail}@balrock.ee</a></article>''' for name,role,phone,mail in PEOPLE)
        controls = self.input('name',True,auto='name')+self.input('email',True,'email','email')+self.input('phone',False,'tel','tel')+self.input('message',True,'textarea')
        return self.intro(self.t('contact'),self.t('contact_intro'),compact=True) + f'''
<section class="section container contact-grid" id="location">
<div class="contact-box"><h2>{self.t('office')}</h2><a class="large-link" href="tel:+3726705077">+372 6705 077</a><a class="large-link" href="mailto:info@balrock.ee">info@balrock.ee</a>
<address>Üksnurme tee 16, Üksnurme küla<br>Saku vald, Harjumaa 75513</address>
<a class="text-link" href="{MAP}" target="_blank" rel="noopener">{self.t('directions')}</a><dl><div><dt>{self.t('registry')}</dt><dd>10782297</dd></div><div><dt>{self.t('vat')}</dt><dd>EE100700190</dd></div></dl></div>
<div><h2>{self.t('write')}</h2>{self.form(self.t('contact'), '<div class="fields">'+controls+'</div>')}</div>
</section>
<section class="section archive"><div class="container"><h2>{self.t('staff')}</h2><div class="people-grid">{cards}</div></div></section>'''

    def input(self, key, required=False, field_type='text', auto=None, dependency=None, hint=None):
        label = self.t(key)
        req = ' required' if required and not dependency else ''
        star = ' <span aria-hidden="true">*</span>' if required else ''
        attrs = f'id="f-{key}" name="{key}" data-label="{escape(label)}"{req}'
        if hint:
            attrs += f' aria-describedby="hint-{key}"'
        if auto:
            attrs += f' autocomplete="{auto}"'
        if field_type == 'select':
            default = f'<option value="" {"disabled" if required else ""} selected>{self.t("unknown")}</option>'
            options = default + ''.join(f'<option value="{option}">{self.t(option)}</option>' for option in ('yes','no'))
            control = f'<select {attrs}>{options}</select>'
        elif field_type == 'textarea':
            control = f'<textarea {attrs} rows="4" maxlength="1600"></textarea>'
        else:
            limits = ' min="1" step="1"' if key == 'households' else ' min="0" step="any"' if key in ('demand','pipe_length') else ' step="any"' if field_type == 'number' else ' maxlength="150"'
            control = f'<input {attrs} type="{field_type}"{limits}>'
        depends = f' hidden data-depends="{dependency}"' if dependency else ''
        wide = ' full' if field_type == 'textarea' else ''
        explanation = f'<p class="field-hint" id="hint-{key}">{self.t(hint)}</p>' if hint else ''
        return f'<div class="field{wide}"{depends}><label for="f-{key}">{label}{star}</label>{explanation}{control}</div>'

    def form(self, subject, controls):
        return f'''<form class="enquiry" method="post" data-subject="{escape(subject)}" data-copied="{self.t('copied')}" data-copy-fallback="{self.t('copy_fallback')}">
<p class="form-note">{self.t('mail_notice')} {self.t('required')}</p>{controls}
<button class="button primary" type="submit">{self.t('prepare')}</button>
<div class="draft-output" hidden tabindex="-1"><p>{self.t('draft_open')}</p><textarea readonly aria-label="{self.t('copy')}"></textarea><a class="button primary" href="mailto:info@balrock.ee" data-open-draft>{self.t('mail_draft')}</a> <button type="button" class="button ink" data-copy>{self.t('copy')}</button><p aria-live="polite" class="copy-status"></p></div>
<noscript><p><a href="mailto:info@balrock.ee">info@balrock.ee</a></p></noscript></form>'''

    def rock_button(self):
        return f'<a class="button primary" href="{self.href('contact')}#juri-jarvet">{self.t('rock_request')}</a>'

    def rock_callout(self):
        return f'''<section class="callout"><div class="container callout-inner"><h2>{self.t('project_prompt')}</h2>
<div class="actions">{self.rock_button()}<a class="button outline" href="tel:+3725022252">+372 502 2252</a></div></div></section>'''

    def request(self):
        return self.intro(self.t('quote'),self.t('request_intro'),compact=True) + f'''
<section class="section container request-choices">
<article><h2>{self.t('water')}</h2><p>{self.t('water_intro')}</p>{self.button('quote','quote_title')}</article>
<article><h2>{self.t('rock')}</h2><p>{self.t('rock_intro')}</p>{self.rock_button()}</article>
</section>'''

    def quote(self):
        basics = self.input('email',True,'email','email') + self.input('site_address',True) + self.input('work_needed',True,'textarea',hint='work_hint')
        optional = ''.join((
            self.input('name',auto='name'),
            self.input('phone',field_type='tel',auto='tel'),
            self.input('parcel'),
            self.input('households',field_type='number'),
            self.input('demand',field_type='number'),
            self.input('pump_option',field_type='select'),
            self.input('tank_option',field_type='select',dependency='pump_option'),
            self.input('pipe_option',field_type='select'),
            self.input('pipe_length',field_type='number',dependency='pipe_option'),
        ))
        fields = f'<div class="fields">{basics}</div><details class="quote-details"><summary>{self.t("optional_details")}</summary><div class="fields">{optional}</div></details>'
        contact = f'<aside class="contact-box"><h2>{self.t("office")}</h2><a href="tel:+3726705077">+372 6705 077</a><a href="mailto:info@balrock.ee">info@balrock.ee</a></aside>'
        return self.intro(self.t('quote_title'),self.t('quote_intro'),compact=True) + f'<section class="section container quote-layout">{contact}{self.form(self.t("quote_title"),fields)}</section>'

    def header(self):
        nav = ''.join(f'<a href="{self.href(page)}"'+(' aria-current="page"' if self.page == page or page == 'services' and self.page in ('water','rock') else '')+f'>{self.t(page)}</a>' for page in NAV)
        langs = ''.join(f'<a href="{self.href(self.page,lang)}" hreflang="{lang}" lang="{lang}" aria-label="{label}"'+(' aria-current="true"' if self.lang == lang else '')+f'>{lang.upper()}</a>' for lang,label in LABELS.items())
        return f'''<a href="#main" class="skip">{self.t('skip')}</a>
<header class="header"><div class="header-inner"><a class="logo" href="{self.href('home')}" aria-label="BalRock">{LOGO}</a>
<button class="menu-toggle" type="button" aria-controls="header-navigation" aria-expanded="false">{self.t('menu')}<span aria-hidden="true"></span></button>
<div class="header-navigation" id="header-navigation"><nav aria-label="{self.t('menu')}" class="primary-nav">{nav}</nav><nav aria-label="ET / EN / RU" class="lang">{langs}</nav>{self.button('request','quote')}</div></div></header>'''

    def footer(self):
        return f'''<footer class="footer"><div class="container"><div class="footer-grid"><div><a class="logo" href="{self.href('home')}" aria-label="BalRock">{LOGO}</a><p>BalRock OÜ</p></div>
<div><a href="{self.href('water')}">{self.t('water')}</a><a href="{self.href('rock')}">{self.t('rock')}</a><a href="{self.href('projects')}">{self.t('projects')}</a></div>
<div><a href="{self.href('company')}">{self.t('company')}</a><a href="{self.href('contact')}">{self.t('contact')}</a><a href="{self.href('quote')}">{self.t('quote_title')}</a></div>
<div><a href="tel:+3726705077">+372 6705 077</a><a href="mailto:info@balrock.ee">info@balrock.ee</a><a href="{MAP}" target="_blank" rel="noopener">Üksnurme tee 16, Saku vald</a></div>
</div><div class="footer-base"><span>© 2026 BalRock OÜ</span><span>{self.t('registry')} 10782297</span></div></div></footer>'''

    def render(self):
        name = {'quote': 'quote_title', 'request': 'quote'}.get(self.page,self.page)
        title = 'BalRock – '+self.t('water')+' · '+self.t('rock') if name == 'home' else self.t(name)+' | BalRock'
        desc = TEXT.get(self.page+'_intro', TEXT['intro'])[self.lang]
        content = self.detail(self.page) if self.page in ('water','rock') else getattr(self,self.page)()
        dialog = f'''<dialog class="lightbox" aria-label="{self.t('projects')}"><div class="lightbox-inner">
<form method="dialog"><button class="light-close" aria-label="{self.t('close')}">×</button></form>
<figure><img alt=""><figcaption><span data-photo-title></span><small data-photo-detail hidden></small></figcaption></figure>
<div class="light-controls"><button type="button" data-prev aria-label="{self.t('prev')}">‹</button><span aria-live="polite"></span><button type="button" data-next aria-label="{self.t('next')}">›</button></div>
</div></dialog>''' if 'data-gallery' in content else ''
        favicon = self.asset('mark.png')
        javascript = self.asset('site.js')
        stylesheet = self.asset('site.css')
        fonts = self.asset('fonts.css')
        return f'''<!doctype html>
<html lang="{self.lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}"><meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#12292b"><link rel="icon" href="{favicon}"><link rel="stylesheet" href="{fonts}"><link rel="stylesheet" href="{stylesheet}"><script src="{javascript}" defer></script></head>
<body>{self.header()}<main id="main" tabindex="-1">{content}</main>{self.footer()}{dialog}</body></html>'''

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    copytree(ROOT / 'assets', OUT / 'assets', dirs_exist_ok=True)
    for file in (ROOT / 'static').iterdir():
        copy2(file, OUT / file.name)
    for lang in LANGS:
        for page in ROUTES:
            view = Page(page,lang)
            dest = OUT / view.path / 'index.html'
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text(view.render(), encoding='utf-8')
