#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera as páginas HTML do site FOYER a partir de partials compartilhados."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- partials

import html as _html
import urllib.parse as _uq

# O endereço público do site, que assina o canonical, o og:url, o sitemap e o
# robots. A virada para o domínio próprio (03/08/2026) é UM arquivo só: quando
# existe um CNAME na raiz, é ele que manda. É o mesmo arquivo que o GitHub
# Pages usa para reivindicar o domínio, então não há como o site dizer um
# endereço e o servidor responder por outro. Dá para forçar outro valor com a
# variável FOYER_BASE, útil para testar antes da hora.
def _endereco_do_site():
    forcado = os.environ.get('FOYER_BASE')
    if forcado:
        return forcado.rstrip('/')
    try:
        with open(os.path.join(ROOT, 'CNAME')) as _f:
            dominio = _f.read().strip().splitlines()[0].strip()
        if dominio:
            return 'https://' + dominio
    except Exception:
        pass
    return 'https://pedrocobron-ops.github.io/FOYER.DIGITAL---SITE'

BASE = _endereco_do_site()

# AS FOTOS MORAM FORA DO SITE (20/10/2026). O GitHub Pages aceita 1 GB por
# site e as fotos já passavam disso. Com FOYER_CDN no ambiente (o endereço do
# Cloudflare R2, hoje o r2.dev de teste, depois https://img.foyer.digital),
# toda referência a assets/uploads, acervo, thumbs e social nas páginas
# geradas passa a apontar para lá, no fim da montagem (_fotos_para_cdn). Sem
# FOYER_CDN (montagem no computador de alguém), tudo fica relativo, como era.
# Quem sobe as fotos para o R2 é tools/fotos_r2.py, nos fluxos de publicação.
CDN = (os.environ.get('FOYER_CDN') or '').strip().rstrip('/')
if CDN and not CDN.startswith('https://'):
    raise SystemExit(f'FOYER_CDN precisa começar com https:// (veio {CDN!r})')

# A ficha da organização aponta para as políticas que o site já publica
# (12/10/2026): princípios editoriais, correções, quem somos e contato. É o
# que o Google Notícias e o Trust Project leem para saber quem responde pelo
# que sai aqui. Só entra o que existe de verdade no site: nada de endereço,
# CNPJ ou data de fundação que não esteja escrito numa fonte da casa.
# Razão social e CNPJ da matriz informados pelo Pedro em 12/10/2026.
# 14/10/2026: a ficha ganha a descrição (a frase que o Quem somos já diz), o
# e-mail da redação (o emailContato de import/site.json, o mesmo da página de
# contato) e um ponto de contato. Sem data de fundação nem endereço: o site
# diz 2023 num lugar e o canal é anterior, e o rodapé diz São Paulo enquanto a
# privacidade diz Santos. Entram quando o Pedro decidir, não por chute.
# 02/12/2026: o Pedro decidiu, 2023 e São Paulo (ver foundingDate e address).
import json as _json_org
try:
    _EMAIL_CASA = (_json_org.load(open(os.path.join(ROOT, 'import/site.json'))).get('emailContato') or '').strip()
except Exception:
    _EMAIL_CASA = ''
ORG_LD = ('<script type="application/ld+json">' + _json_org.dumps({
    '@context': 'https://schema.org', '@type': 'NewsMediaOrganization',
    'name': 'FOYER', 'alternateName': 'Foyer Estúdio e Comunicação',
    'legalName': 'Pedro Amaral Martin & Cia Ltda', 'taxID': '31.153.535/0001-26',
    'description': ('O FOYER é um veículo de comunicação artístico: portal de jornalismo cultural e canal de '
                    'programas sobre teatro, música e artes, dedicado à cultura, à criatividade e à expressão artística.'),
    **({'email': _EMAIL_CASA,
        'contactPoint': [{'@type': 'ContactPoint', 'contactType': 'Redação', 'email': _EMAIL_CASA,
                          'url': f'{BASE}/contato.html', 'availableLanguage': 'pt-BR'}]} if _EMAIL_CASA else {}),
    'url': f'{BASE}/', 'logo': f'{BASE}/assets/logo/foyer-stacked-gold.png',
    # fundação e sede pública decididas pelo Pedro em 02/12/2026: 2023 e São
    # Paulo (a matriz da empresa, em Santos, segue na política de privacidade,
    # que identifica o controlador dos dados pelo CNPJ)
    'foundingDate': '2023',
    'address': {'@type': 'PostalAddress', 'addressLocality': 'São Paulo', 'addressRegion': 'SP', 'addressCountry': 'BR'},
    'sameAs': ['https://www.youtube.com/@Foyer.digital', 'https://www.instagram.com/foyer.digital/',
               'https://open.spotify.com/show/4GBFkc9ZaHC09krfoguHbm'],
    'publishingPrinciples': f'{BASE}/principios.html',
    'correctionsPolicy': f'{BASE}/principios.html#correcoes',
    'verificationFactCheckingPolicy': f'{BASE}/principios.html#apuracao',
    'ethicsPolicy': f'{BASE}/principios.html',
    'masthead': f'{BASE}/sobre.html',
    'ownershipFundingInfo': f'{BASE}/sobre.html',
    'actionableFeedbackPolicy': f'{BASE}/contato.html',
}, ensure_ascii=False) + '</script>')

# O WebSite da capa: nome e endereço do site. A caixa de pesquisa dentro do
# resultado (SearchAction) saiu em 12/10/2026: o Google deixou de mostrá-la
# em novembro de 2024 e a marcação virou peso morto. A busca do site segue
# aceitando busca.html?q=, para link de fora.
BUSCA_LD = ('<script type="application/ld+json">{"@context":"https://schema.org",'
            '"@type":"WebSite","name":"FOYER",'
            f'"url":"{BASE}/"}}</script>')

# Fonte preferida do Google (14/10/2026). Desde 30/04/2026 o leitor brasileiro
# pode marcar um site como fonte preferida (a estrela ao lado de Principais
# Notícias), e quem marca passa a ver o FOYER com prioridade ali e nas
# respostas de IA do Google. O botão é só um link para a tela do Google, em
# nova aba: nada do publisher.js que o Google oferece, para a página não
# ganhar script de terceiro nem a política de privacidade um terceiro novo.
# Entra no fim de cada matéria (junto do compartilhar), no Quem somos, no
# rodapé e no e-mail da revista (supabase/functions/enviar-revista/index.ts).
FONTE_PREF_URL = 'https://www.google.com/preferences/source?q=foyer.digital'
FONTE_PREF_NOTA = 'Quem marca passa a ver as nossas matérias em destaque nas Principais Notícias do Google.'
def fonte_pref_html():
    return (f'<div class="fonte-pref"><a class="sbtn fp-btn" href="{FONTE_PREF_URL}" target="_blank" rel="noopener">'
            '<span aria-hidden="true">★</span> Adicionar o FOYER como fonte preferida no Google</a>'
            f'<p class="fp-nota">{FONTE_PREF_NOTA}</p></div>')

# A arte padrão de compartilhamento (12/10/2026): 1200x630, a proporção que
# WhatsApp, Facebook e X esperam. O banner antigo (1128x320) saía cortado ou
# com faixas. Feita por tools/gera_og_padrao.py a partir do logo da casa.
OG_PADRAO = 'assets/logo/foyer-og-1200x630.jpg'
OG_PADRAO_ALT = 'FOYER: teatro, música e cultura'

# A publicidade do Google começa a ser pedida AQUI, no cabeçalho, e não só no
# fim da página (assets/ads.js): nas visitas curtas que vêm da busca, cada
# fração de segundo antes do primeiro anúncio é impressão a mais. O id do
# editor é o mesmo de assets/ads.js (mude nos dois).
ADS_EDITOR = 'ca-pub-5861702469763970'
ADS_HEAD = ('<link rel="preconnect" href="https://pagead2.googlesyndication.com" crossorigin>\n'
            '<link rel="preconnect" href="https://googleads.g.doubleclick.net" crossorigin>\n'
            '<link rel="preconnect" href="https://tpc.googlesyndication.com" crossorigin>\n'
            '<script>/* anúncio do Google: pede cedo; quem escolheu "Só o essencial" recebe anúncio sem personalização (assets/ads.js explica) */\n'
            "try{if(!/[?&]ads=demo\\b/.test(location.search)){var _c=(JSON.parse(localStorage.getItem('foyer-consent')||'null')||{}).nivel||'';"
            "if(_c==='essencial'){(window.adsbygoogle=window.adsbygoogle||[]).requestNonPersonalizedAds=1;}"
            "var _s=document.createElement('script');_s.async=true;_s.crossOrigin='anonymous';"
            "_s.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + ADS_EDITOR + "';"
            "_s.onerror=function(){document.documentElement.classList.add('sem-ads');};document.head.appendChild(_s);}}catch(e){}</script>\n")

def head(title, desc, og_img=None, og_type='website', og_url='', ld='', ads=False, robots='', extra=''):
    """extra (12/10/2026): linhas a mais no cabeçalho, como as metas de artigo
    (article:published_time etc.) e o preconnect das páginas de vídeo."""
    t = _html.escape(title, quote=True)
    d = _html.escape(desc, quote=True)
    _img_raw = og_img or f'{BASE}/{OG_PADRAO}'
    if not _img_raw.startswith('http'):
        _img_raw = f'{BASE}/{_img_raw}'
    img = _html.escape(_img_raw, quote=True)
    # tamanho e texto alternativo só da arte padrão, que a casa conhece; a
    # foto da matéria leva o próprio alt pelo extra
    _img_dim = ('<meta property="og:image:width" content="1200">\n'
                '<meta property="og:image:height" content="630">\n'
                f'<meta property="og:image:alt" content="{_html.escape(OG_PADRAO_ALT, quote=True)}">\n') if not og_img else ''
    url = _html.escape(f'{BASE}/{og_url}', quote=True)
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<script>/* o tema antes da primeira pintura: a casa abre com a luz da sala em
todo aparelho, e só fica no Blackout se o leitor tiver apertado o botão. Fica
aqui, no alto do cabeçalho, para não haver piscada de claro antes do escuro. */
try{{var t=localStorage.getItem('foyer-tema');if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}</script>
<meta name="description" content="{d}">
<meta name="theme-color" content="#4E0F09">
<meta name="robots" content="{robots or 'max-image-preview:large'}">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="assets/logo/pwa-192.png">
<meta property="og:site_name" content="FOYER">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="{img}">
{_img_dim}<meta property="og:url" content="{url}">
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
{extra}<title>{t}</title>
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="FOYER — Últimas" href="{BASE}/feed.xml">
<link rel="icon" type="image/png" href="assets/logo/foyer-icon.png">
<link rel="preload" href="fonts/AbrilFatface-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/Archivo-var.woff2" as="font" type="font/woff2" crossorigin>
{ADS_HEAD if ads else ''}<link rel="stylesheet" href="assets/site.css">
{ORG_LD}{ld}
</head>
<body>
<a class="skip-link" href="#conteudo" onclick="var m=document.getElementById('conteudo');if(m)m.setAttribute('tabindex','-1');if(m)m.focus();location.hash='conteudo';return false;">Pular para o conteúdo</a>
'''

DEFS = '''<!-- artes de palco (placeholders de foto e capas da revista) -->
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <filter id="grain">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
    <pattern id="heads" width="62" height="44" patternUnits="userSpaceOnUse">
      <circle cx="31" cy="28" r="16" fill="#170606"/>
    </pattern>
    <pattern id="bulbs" width="46" height="46" patternUnits="userSpaceOnUse">
      <circle cx="23" cy="23" r="6" fill="#CEB26A"/>
    </pattern>
    <symbol id="ph-1" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice">
      <rect width="600" height="400" fill="#380A06"/>
      <polygon points="300,-30 130,400 470,400" fill="#E9CB85" opacity=".2"/>
      <ellipse cx="300" cy="378" rx="160" ry="26" fill="#E9CB85" opacity=".3"/>
      <circle cx="300" cy="278" r="27" fill="#120505"/>
      <rect x="268" y="308" width="64" height="92" rx="10" fill="#120505"/>
      <rect width="600" height="400" filter="url(#grain)" opacity=".12"/>
    </symbol>
    <symbol id="ph-2" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice">
      <rect width="600" height="400" fill="#4E0F09"/>
      <rect x="18"  width="26" height="400" fill="#380A06"/><rect x="82"  width="30" height="400" fill="#380A06"/>
      <rect x="150" width="24" height="400" fill="#380A06"/><rect x="212" width="32" height="400" fill="#380A06"/>
      <rect x="286" width="26" height="400" fill="#380A06"/><rect x="348" width="30" height="400" fill="#380A06"/>
      <rect x="416" width="24" height="400" fill="#380A06"/><rect x="478" width="32" height="400" fill="#380A06"/>
      <rect x="548" width="26" height="400" fill="#380A06"/>
      <rect y="0" width="600" height="70" fill="#E9CB85" opacity=".14"/>
      <!-- a cortina termina na ribalta; abaixo dela, o piso do palco -->
      <rect y="348" width="600" height="52" fill="#2B0805"/>
      <rect y="336" width="600" height="12" fill="#CEB26A" opacity=".85"/>
      <rect width="600" height="400" filter="url(#grain)" opacity=".12"/>
    </symbol>
    <symbol id="ph-3" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice">
      <rect width="600" height="400" fill="#380A06"/>
      <ellipse cx="300" cy="80" rx="330" ry="130" fill="#E9CB85" opacity=".14"/>
      <rect y="230" width="600" height="170" fill="url(#heads)"/>
      <!-- a pessoa que se destaca na plateia: sentada NUMA cadeira da malha (62x44, centro 31+62k / 28+44m) -->
      <circle cx="341" cy="248" r="16" fill="#CEB26A"/>
      <rect width="600" height="400" filter="url(#grain)" opacity=".12"/>
    </symbol>
    <symbol id="ph-4" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice">
      <!-- teatro de arena: plateia completa e alinhada dos dois lados, um ator só no centro -->
      <rect width="600" height="400" fill="#4E0F09"/>
      <g fill="#1F0805">
        <circle cx="30" cy="34" r="12"/><circle cx="84" cy="34" r="12"/><circle cx="138" cy="34" r="12"/><circle cx="192" cy="34" r="12"/><circle cx="246" cy="34" r="12"/><circle cx="300" cy="34" r="12"/><circle cx="354" cy="34" r="12"/><circle cx="408" cy="34" r="12"/><circle cx="462" cy="34" r="12"/><circle cx="516" cy="34" r="12"/><circle cx="570" cy="34" r="12"/>
        <circle cx="30" cy="78" r="12"/><circle cx="84" cy="78" r="12"/><circle cx="138" cy="78" r="12"/><circle cx="192" cy="78" r="12"/><circle cx="246" cy="78" r="12"/><circle cx="300" cy="78" r="12"/><circle cx="354" cy="78" r="12"/><circle cx="408" cy="78" r="12"/><circle cx="462" cy="78" r="12"/><circle cx="516" cy="78" r="12"/><circle cx="570" cy="78" r="12"/>
        <circle cx="30" cy="322" r="12"/><circle cx="84" cy="322" r="12"/><circle cx="138" cy="322" r="12"/><circle cx="192" cy="322" r="12"/><circle cx="246" cy="322" r="12"/><circle cx="300" cy="322" r="12"/><circle cx="354" cy="322" r="12"/><circle cx="408" cy="322" r="12"/><circle cx="462" cy="322" r="12"/><circle cx="516" cy="322" r="12"/><circle cx="570" cy="322" r="12"/>
        <circle cx="30" cy="366" r="12"/><circle cx="84" cy="366" r="12"/><circle cx="138" cy="366" r="12"/><circle cx="192" cy="366" r="12"/><circle cx="246" cy="366" r="12"/><circle cx="300" cy="366" r="12"/><circle cx="354" cy="366" r="12"/><circle cx="408" cy="366" r="12"/><circle cx="462" cy="366" r="12"/><circle cx="516" cy="366" r="12"/><circle cx="570" cy="366" r="12"/>
      </g>
      <rect x="120" y="136" width="360" height="128" fill="#380A06" stroke="#CEB26A" stroke-width="3"/>
      <ellipse cx="300" cy="200" rx="72" ry="34" fill="#E9CB85" opacity=".16"/>
      <circle cx="300" cy="200" r="13" fill="#CEB26A"/>
      <rect width="600" height="400" filter="url(#grain)" opacity=".12"/>
    </symbol>
    <symbol id="ph-5" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice">
      <rect width="600" height="400" fill="#380A06"/>
      <rect x="96"  width="5" height="400" fill="#CEB26A" opacity=".55"/>
      <rect x="206" width="5" height="400" fill="#CEB26A" opacity=".4"/>
      <rect x="316" width="5" height="400" fill="#CEB26A" opacity=".55"/>
      <rect x="426" width="5" height="400" fill="#CEB26A" opacity=".4"/>
      <rect x="516" width="5" height="400" fill="#CEB26A" opacity=".55"/>
      <rect x="78"  y="210" width="42" height="78" fill="#CEB26A" opacity=".32"/>
      <rect x="298" y="120" width="42" height="78" fill="#CEB26A" opacity=".32"/>
      <rect x="498" y="270" width="42" height="78" fill="#CEB26A" opacity=".32"/>
      <rect width="600" height="400" filter="url(#grain)" opacity=".12"/>
    </symbol>
    <symbol id="ph-6" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice">
      <rect width="600" height="400" fill="#4E0F09"/>
      <rect x="0"   y="330" width="140" height="70" fill="#CEB26A" opacity=".8"/>
      <rect x="140" y="260" width="140" height="140" fill="#380A06"/>
      <rect x="280" y="190" width="140" height="210" fill="#CEB26A" opacity=".55"/>
      <rect x="420" y="120" width="180" height="280" fill="#380A06"/>
      <circle cx="510" cy="80" r="34" fill="#E9CB85" opacity=".7"/>
      <rect width="600" height="400" filter="url(#grain)" opacity=".12"/>
    </symbol>
  </defs>
</svg>
'''

UTIL = '''<div class="util">
  <div class="wrap">
    <span class="cell" id="today">São Paulo, BR</span>
    <span class="right">
      <a href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">YouTube ↗</a>
      <a href="https://open.spotify.com/show/4GBFkc9ZaHC09krfoguHbm" target="_blank" rel="noopener">Spotify ↗</a>
      <a href="https://www.instagram.com/foyer.digital/" target="_blank" rel="noopener">Instagram ↗</a>
      <a href="revista.html#assinar">Assine</a>
      <a href="anuncie.html">Anuncie</a>
      <a href="busca.html" class="lupa" aria-label="Buscar no site" title="Buscar">⌕</a>
      <button class="theme-btn" id="theme" type="button" aria-label="Blackout (tema escuro)">Blackout</button>
    </span>
  </div>
</div>
'''

NAV_ITEMS = [
    ('index.html', 'Capa'),
    ('noticias.html', 'Notícias'),
    # Enciclopédia subiu para o 3º lugar (vistoria de 06/10/2026): no celular só
    # os três primeiros itens aparecem sem rolar, e ela ficava fora da tela.
    ('enciclopedia.html', 'Enciclopédia'),
    ('opiniao.html', 'Opinião'),
    ('critica.html', 'Crítica'),
    ('revista.html', 'Revista'),
    ('programas.html', 'Programas'),
    # Agenda ESCONDIDA do menu por decisão do Pedro (06/08/2026), após a
    # prestação de contas das duas semanas: 3 leituras em 14 dias, 17s de
    # permanência, 40 páginas na frente. A página CONTINUA sendo gerada em
    # agenda.html — pronta para voltar ao menu recolocando a linha abaixo —
    # e a coleta do campo `evento` segue intacta, porque as agendas da
    # revista e o relógio dependem dela.
    # ('agenda.html', 'Agenda'),
    ('entrevistas.html', 'Entrevistas'),
]

def nav(current):
    ON = ' class="on" aria-current="page"'
    # A Capa aponta para "./" (a raiz), não para index.html (12/10/2026): o
    # canonical da capa é o endereço sem index.html, e todo o menu levava ao
    # outro, que é uma cópia. "./" funciona no domínio e no servidor local.
    links = '\n'.join(
        f'    <a href="{"./" if href == "index.html" else href}"{ON if href == current else ""}>{label}</a>'
        for href, label in NAV_ITEMS
    )
    return f'''<nav class="main" aria-label="Seções">
  <div class="row">
    <a href="./" class="brand" aria-label="FOYER — capa">
      <img class="only-light" src="assets/logo/foyer-stacked-wine-sm.png" alt="" width="173" height="160" loading="lazy">
      <img class="only-dark" src="assets/logo/foyer-stacked-gold-sm.png" alt="" width="173" height="160" loading="lazy">
    </a>
{links}
    <a href="busca.html" class="busca">⌕ Buscar</a>
  </div>
</nav>
'''

def band(kicker, h1, note):
    # região com o nome do próprio título: sem ser <header> (o cabeçalho do
    # site já é o .topo), a faixa precisa de um marco para não ficar solta
    return f'''<section class="page-band" aria-labelledby="pb-titulo">
  <div class="wrap">
    <span class="kicker">{kicker}</span>
    <h1 id="pb-titulo">{h1}</h1>
    <p class="note">{note}</p>
  </div>
</section>
'''

# Logos no tamanho em que aparecem (12/10/2026): o grande do rodapé tinha
# 2000 px para um espaço de 350 px no celular, e os do rodapé e do menu não
# tinham loading="lazy". No menu, o lazy também evita baixar a versão do tema
# que está escondida (display:none com lazy não é pedido pelo navegador).
# Os arquivos menores saem de tools/gera_og_padrao.py.
FOOTER = '''<footer>
  <div class="wrap">
    <div class="foot-cols">
      <div class="foot-brand">
        <img class="mini-logo" src="assets/logo/foyer-stacked-gold-sm.png" alt="FOYER" width="173" height="160" loading="lazy">
        <p>Portal de teatro, música e cultura — e um canal de programas sobre a arte de quem faz o palco.</p>
        <a class="foot-pref" href="''' + FONTE_PREF_URL + '''" target="_blank" rel="noopener"><span aria-hidden="true">★</span> Adicionar o FOYER como fonte preferida no Google</a>
        <small class="foot-pref-nota">''' + FONTE_PREF_NOTA + '''</small>
      </div>
      <div class="foot-col">
        <h2>Editorias</h2>
        <a href="noticias.html">Notícias</a>
        <a href="opiniao.html">Opinião</a>
        <a href="critica.html">Crítica</a>
        <a href="entrevistas.html">Entrevistas</a>
      </div>
      <div class="foot-col">
        <h2>Programas</h2>
        <a href="programas.html">Programa do Foyer</a>
        <a href="programas.html">Críticas Teatrais · Por Bruno Cavalcanti</a>
        <a href="programas.html">Trivia Musical · Astro em Cena</a>
        <a href="programas.html">Session Musical · Coxixo de Coxia</a>
      </div>
      <div class="foot-col">
        <h2>Foyer</h2>
        <a href="revista.html">A Revista</a>
        <a href="enciclopedia.html">Enciclopédia</a>
        <a href="sobre.html">Quem somos</a>
        <a href="contato.html">Contato</a>
        <a href="anuncie.html">Anuncie no FOYER</a>
        <a href="producoes.html">Produções do FOYER</a>
        <a href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">YouTube ↗</a>
        <a href="https://open.spotify.com/show/4GBFkc9ZaHC09krfoguHbm" target="_blank" rel="noopener">Spotify ↗</a>
        <a href="https://www.instagram.com/foyer.digital/" target="_blank" rel="noopener">Instagram ↗</a>
        <a href="principios.html">Princípios Editoriais</a>
        <a href="privacidade.html">Política de Privacidade</a>
        <a href="termos.html">Termos de Uso</a>
        <a href="#" data-lgpd>Preferências de cookies</a>
        <a href="#" data-sino>🔔 Notificações</a>
      </div>
    </div>
    <div class="foot-legal">
      <span>© 2026 Foyer Estúdio e Comunicação · Pedro Amaral Martin &amp; Cia Ltda · CNPJ 31.153.535/0001-26 · Todos os direitos reservados</span>
      <span>São Paulo — Brasil</span>
    </div>
  </div>
  <div class="foot-giant" aria-hidden="true">
    <img src="assets/logo/foyer-horizontal-gold-800.png" srcset="assets/logo/foyer-horizontal-gold-800.png 800w, assets/logo/foyer-horizontal-gold-1400.png 1400w" sizes="94vw" alt="" width="1400" height="362" loading="lazy">
  </div>
</footer>
<script src="assets/site.js"></script>
<script src="assets/ads.js"></script>
'''

def ph(sym, cap=True, extra='', href='materia.html'):
    c = '<span class="ph-cap">Foto — Divulgação</span>' if cap else ''
    return (f'<a class="ph" href="{href}" aria-label="Foto da matéria">'
            f'<svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#{sym}"/></svg>{extra}{c}</a>')

def ad(slot):
    return f'<div class="ad-slot" data-ad-slot="{slot}"></div>'

# ---------------------------------------------------------------- publicidade da casa
# Anúncios vendidos pelo "Anuncie no FOYER": a Faixa (rodapé fixo), a Cortina
# (abertura, 1x por dia) e o Entreato (no meio da matéria). Tudo controlado
# por import/anuncios/site.json (a Coxia edita) e SEMPRE rotulado Publicidade.
import datetime as _dtmod
import json as _json0
try:
    _ANUN = _json0.load(open(os.path.join(ROOT, 'import/anuncios/site.json')))
except Exception:
    _ANUN = {}

# publicidade reservada para edições da revista (inclusive as que ainda não existem):
# a reserva vive num arquivo só, e a edição continua sendo objeto editorial
try:
    _RESERVAS = (_json0.load(open(os.path.join(ROOT, 'import/anuncios/revista.json'))) or {}).get('reservas', [])
except Exception:
    _RESERVAS = []

def _aplica_reservas(ed):
    """Encaixa na edição a publicidade vendida para o número dela."""
    num = ed.get('numero')
    minhas = [r for r in _RESERVAS if str(r.get('numero')) == str(num) and r.get('img')]
    if not minhas:
        return ed
    import copy as _copy
    pgs = _copy.deepcopy(list(ed.get('paginas') or []))   # a edição no disco nunca é tocada
    for r in minhas:
        dados = {'img': r.get('img', ''), 'legenda': r.get('legenda', ''),
                 'link': r.get('link', ''), 'pedido': r.get('pedido', '')}
        if r.get('formato') == 'meia-pagina':
            livres = [p for p in pgs if p.get('tipo') == 'materia' and not p.get('anuncioMeia')]
            if livres:
                livres[-1]['anuncioMeia'] = dados
            else:
                print(f'  AVISO revista: edição {num} sem matéria livre para a meia página de {r.get("pedido","")}')
        else:
            pagina = dict(dados); pagina['tipo'] = 'patrocinio'
            i = next((k for k, p in enumerate(pgs) if p.get('tipo') == 'expediente'), len(pgs))
            pgs.insert(i, pagina)
    ed = dict(ed); ed['paginas'] = pgs
    return ed

def _pub_chave(formato, cfg=None):
    """O nome do anúncio nas métricas: pub:<formato>[:<protocolo do pedido>]."""
    proto = ((cfg or {}).get('pedido') or '').strip()
    return f'pub:{formato}' + (f':{proto}' if proto else '')

# Quantos anunciantes cabem em cada formato ao mesmo tempo (ordem do Pedro,
# 31/07/2026). A Cortina interrompe a leitura: duas seria hostil, fica em 1.
# Entreato e Cartaz convivem com o texto e aceitam até 3, em rodízio.
VAGAS = { 'cortina': 1, 'entreato': 3, 'cartaz': 3 }
# Teto de civilidade: uma matéria nunca mostra mais de 2 anúncios no corpo,
# não importa quantos estejam vendidos. Quem sobra aparece em outras matérias.
ADS_POR_MATERIA = 2

def _anun_lista(k):
    """Os anúncios NO AR hoje neste formato, em ordem de contratação. A
    temporada é contada em DIAS CHEIOS: entra à meia-noite do dia 'de' e sai no
    fim do dia 'ate' (ordem do Pedro, 30/07/2026).

    O arquivo aceita as duas formas: um anúncio só (como era até 30/07) ou uma
    lista de anúncios (desde 31/07, quando o mesmo formato passou a caber mais
    de um anunciante). Assim nenhum arquivo antigo quebra."""
    bruto = _ANUN.get(k)
    itens = bruto if isinstance(bruto, list) else [bruto or {}]
    hoje = _dtmod.date.today().isoformat()
    vivos = []
    for a in itens:
        if not isinstance(a, dict) or not (a.get('img') or a.get('texto')):
            continue
        de = (a.get('de') or '').strip()
        if de and hoje < de:
            continue                     # temporada ainda não começou
        ate = (a.get('ate') or '').strip()
        if ate and hoje > ate:
            continue                     # temporada terminou
        vivos.append(a)
    return vivos[:VAGAS.get(k, 1)]

def _anun_ativo(k):
    """O primeiro anúncio no ar do formato (para quem só precisa de um)."""
    l = _anun_lista(k)
    return l[0] if l else None

def _rodizio(itens, semente):
    """Escolhe qual anunciante entra AQUI. Com um só contratado, é sempre ele
    e nada muda. Com dois ou três, o lugar gira: cada matéria (e cada dia, na
    capa) começa por um anunciante diferente, para ninguém ficar sempre com a
    sobra. A conta é a mesma toda vez que a página é remontada, então o site
    não fica piscando anúncio a cada build."""
    if not itens:
        return []
    n = len(itens)
    p = (abs(hash(str(semente))) if not isinstance(semente, int) else semente) % n
    return itens[p:] + itens[:p]

def _semente_slug(slug):
    """Um número estável tirado do endereço da matéria (o hash do Python muda
    a cada processo; este não)."""
    n = 0
    for ch in str(slug):
        n = (n * 31 + ord(ch)) % 1000003
    return n

def _dia_do_ano():
    return _dtmod.date.today().timetuple().tm_yday

def _pub_alt(a):
    """Texto alternativo da arte do anunciante. A arte é a única coisa dentro
    do link: com a legenda vazia, o link ficava sem nome para o leitor de tela
    (auditoria de 12/10/2026). Sem legenda, vale 'Publicidade: domínio'."""
    leg = (a.get('legenda') or '').strip()
    if leg:
        return leg
    from urllib.parse import urlparse as _up
    dom = (_up(a.get('link') or '').hostname or '').replace('www.', '', 1)
    return 'Publicidade: ' + (dom or 'anunciante')

def _monta_ads_casa():
    """A publicidade que mora no site inteiro. Hoje é só a Cortina: a Faixa de
    rodapé saiu em 30/07/2026 (ordem do Pedro) porque exigia uma arte muito
    específica e não cabia uma imagem de verdade do espetáculo."""
    ct = _anun_ativo('cortina')
    if not ct:
        return ''
    css = ['<style>']
    corpo = []
    js = []
    if ct:
        css.append('''.pub-cortina[hidden]{ display:none !important; }
.pub-cortina{ position:fixed; inset:0; z-index:120; display:flex; align-items:center;
  justify-content:center; background:rgba(20,6,3,.78); padding:20px; }
.pub-cortina .caixa{ position:relative; background:var(--paper); border:3px solid var(--ink);
  max-width:520px; width:100%; box-shadow:0 20px 60px rgba(0,0,0,.5); }
.pub-cortina .rotulo{ display:block; font-family:var(--mono); font-size:.52rem; font-weight:700;
  letter-spacing:.22em; text-transform:uppercase; color:var(--ink-soft); padding:10px 14px 0; }
/* teto de altura: arte muito em pé não pode empurrar o botão de fechar para
   fora da tela. O que passar do teto vira margem de papel, nunca corte. */
.pub-cortina img{ display:block; width:100%; height:auto; object-fit:contain;
  max-height:calc(100vh - 170px); padding:10px 14px; box-sizing:border-box; }
.pub-cortina .leg{ padding:0 14px 14px; font-size:.85rem; }
.pub-cortina .fechar{ position:absolute; top:-14px; right:-14px; width:34px; height:34px;
  border:2px solid var(--ink); background:var(--gold); color:var(--wine); font-weight:700;
  cursor:pointer; font-size:1rem; line-height:1; }''')
        _lc = ct.get('link') or '#'
        _kc = _pub_chave('cortina', ct)
        corpo.append(f'<div class="pub-cortina" id="pub-cortina" data-pub-chave="{_html.escape(_kc)}" hidden><div class="caixa">'
                     '<button class="fechar" type="button" id="pub-cortina-x" aria-label="Fechar">✕</button>'
                     '<span class="rotulo">Publicidade</span>'
                     f'<a href="{_html.escape(_lc)}" target="_blank" rel="noopener sponsored" '
                     f'data-pub="{_html.escape(_kc)}">'
                     f'<img src="{_html.escape(ct.get("img", ""))}" alt="{_html.escape(_pub_alt(ct))}"></a>'
                     + (f'<div class="leg">{_html.escape(ct["legenda"])}</div>' if ct.get('legenda') else '')
                     + '</div></div>')
        js.append('''(function(){
  var k = 'foyer-pub-cortina-' + new Date().toISOString().slice(0, 10);
  try{ if(localStorage.getItem(k)) return; }catch(e){}
  function livre(){ try{ return !!localStorage.getItem('foyer-consent'); }catch(e){ return true; } }
  var c = document.getElementById('pub-cortina');
  function entra(){
    setTimeout(function(){
      c.hidden = false;
      if(window.foyerPubVista) window.foyerPubVista(c.getAttribute('data-pub-chave'));
      // 1x por dia de verdade: vista ao abrir, e não só ao fechar
      try{ localStorage.setItem(k, '1'); }catch(e){}
    }, 900);
  }
  function fecha(){ c.hidden = true; try{ localStorage.setItem(k, '1'); }catch(e){} }
  document.getElementById('pub-cortina-x').addEventListener('click', fecha);
  c.addEventListener('click', function(e){ if(e.target === c) fecha(); });
  document.addEventListener('keydown', function(e){ if(e.key === 'Escape' && !c.hidden) fecha(); });
  if(livre()) entra();
  else var iv = setInterval(function(){ if(livre()){ clearInterval(iv); entra(); } }, 600);
})();''')
    css.append('</style>')
    return '\n'.join(css) + '\n' + '\n'.join(corpo) + '\n<script>\n' + '\n'.join(js) + '\n</script>\n'

ADS_CASA = _monta_ads_casa()

def _entreato_html(en=None):
    en = en or _anun_ativo('entreato')
    if not en:
        return ''
    _l = en.get('link') or '#'
    _ke = _pub_chave('entreato', en)
    leg = f'<figcaption>{_html.escape(en["legenda"])}</figcaption>' if en.get('legenda') else ''
    return (f'<aside class="pub-entreato" data-pub-slot="entreato" data-pub-chave="{_html.escape(_ke)}"><em>Publicidade</em>'
            f'<a href="{_html.escape(_l)}" target="_blank" rel="noopener sponsored" data-pub="{_html.escape(_ke)}">'
            f'<img src="{_html.escape(en.get("img", ""))}" alt="{_html.escape(_pub_alt(en))}" loading="lazy"></a>'
            f'{leg}</aside>')

# ---------------------------------------------------------------- O CARTAZ (quadrado)
# O formato que o produtor já tem pronto: a arte quadrada do Instagram, a mesma
# do cartaz do espetáculo. Entra no meio da matéria e também na capa, em dois
# lugares. (Formato criado em 30/07/2026, no lugar da Faixa.)
def _cartaz_html(ca=None, onde='materia'):
    ca = ca or _anun_ativo('cartaz')
    if not ca or not ca.get('img'):
        return ''
    _l = ca.get('link') or '#'
    _k = _pub_chave('cartaz', ca)
    _leg = _html.escape(ca.get('legenda', ''))
    _arte = (f'<a href="{_html.escape(_l)}" target="_blank" rel="noopener sponsored" '
             f'data-pub="{_html.escape(_k)}">'
             f'<img src="{_html.escape(ca["img"])}" alt="{_html.escape(_pub_alt(ca))}" loading="lazy"></a>')
    if onde == 'giro':
        return (f'<div class="giro-cartaz" data-pub-slot="cartaz" data-pub-chave="{_html.escape(_k)}">'
                f'<em>Publicidade</em>{_arte}'
                + (f'<span>{_leg}</span>' if _leg else '') + '</div>\n')
    if onde == 'grade':
        return (f'<article class="news-cell cell-cartaz" data-pub-slot="cartaz" data-pub-chave="{_html.escape(_k)}">'
                f'<em>Publicidade</em>{_arte}'
                + (f'<span class="leg">{_leg}</span>' if _leg else '') + '</article>\n')
    return (f'<aside class="pub-cartaz" data-pub-slot="cartaz" data-pub-chave="{_html.escape(_k)}"><em>Publicidade</em>'
            f'{_arte}' + (f'<figcaption>{_leg}</figcaption>' if _leg else '') + '</aside>')

def _elenco_pub(formatos=('entreato', 'cartaz')):
    """O elenco de anunciantes no ar hoje, que a página leva consigo para o
    sorteio acontecer no navegador. Só entra quem tem mais de um contratado no
    formato: com um só não há o que sortear, e o JSON não precisa existir."""
    pool = {}
    for f in formatos:
        vivos = _anun_lista(f)
        if len(vivos) > 1:
            pool[f] = [{'chave': _pub_chave(f, a), 'img': a.get('img', ''),
                        'link': a.get('link') or '#', 'legenda': a.get('legenda', '')}
                       for a in vivos if a.get('img')]
    if not pool:
        return ''
    return ('<script id="foyer-pub-elenco" type="application/json">'
            + _json0.dumps(pool, ensure_ascii=False).replace('<', '\\u003c') + '</script>')

def _google_meio(corpo):
    """Terceiro espaço do Google no meio do texto. Texto longo (12 parágrafos
    ou mais) recebe depois do 7º parágrafo, entre o Entreato (4º) e o Cartaz
    (10º) da casa. Texto de 7 a 11 parágrafos mas com 350 palavras ou mais
    (vistoria de 07/10/2026: 46% das matérias ficavam sem nada no meio mesmo
    sendo longas) recebe no parágrafo do meio, desde que a casa não tenha
    anunciante no Entreato, que já ocupa esse lugar."""
    n = corpo.count('</p>')
    if n < 7:
        return corpo
    if n < 12:
        palavras = len(_re.sub(r'<[^>]+>', ' ', corpo).split())
        if palavras < 350 or _anun_ativo('entreato'):
            return corpo
        pos = max(4, n // 2)
    else:
        pos = 7
    partes = corpo.split('</p>', pos)
    return '</p>'.join(partes[:pos]) + '</p>\n  <div class="ad-slot ad-meio" data-ad-slot="2002" data-ad-formato="artigo"></div>\n' + partes[pos]

def _injeta_ads_materia(corpo, slug=''):
    """A publicidade DENTRO da matéria, com duas regras de casa:

    1. No máximo DOIS anúncios por texto, sempre com parágrafos entre eles. O
       Entreato abre depois do 4º parágrafo; o Cartaz entra depois do 10º, e
       em matéria mais curta ele fecha a leitura, sem interromper ninguém.
    2. Com mais de um anunciante no mesmo formato, o lugar gira de matéria em
       matéria: cada um pega a vez, e a conta é sempre a mesma para o mesmo
       endereço, então a página não fica trocando de anúncio a cada remontagem.
    """
    ents = _rodizio(_anun_lista('entreato'), _semente_slug(slug))
    cars = _rodizio(_anun_lista('cartaz'), _semente_slug(slug) + 1)
    if not (ents or cars):
        return corpo
    n_par = corpo.count('</p>')
    saida = corpo
    # o Cartaz primeiro, para o corte do Entreato não mexer na contagem
    if cars:
        bloco = _cartaz_html(cars[0])
        if bloco:
            if n_par >= 12:
                partes = saida.split('</p>', 10)
                saida = '</p>'.join(partes[:10]) + '</p>\n' + bloco + partes[10]
            else:
                saida = saida + '\n' + bloco     # matéria curta: fecha o texto
    if ents and n_par >= 6:
        bloco = _entreato_html(ents[0])
        if bloco:
            partes = saida.split('</p>', 4)
            if len(partes) >= 5:
                saida = '</p>'.join(partes[:4]) + '</p>\n' + bloco + partes[4]
    return saida
def news_cell(sym, tag, title, meta, desc=None, big=False):
    d = f'\n        <p>{desc}</p>' if desc else ''
    cap = '<span class="ph-cap">Foto — Divulgação</span>' if big else ''
    return f'''    <article class="news-cell{' big' if big else ''}">
      <a class="ph" href="materia.html" aria-label="Foto da matéria">
        <svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#{sym}"/></svg>{cap}
      </a>
      <div class="cbody">
        <span class="tag">{tag}</span>
        <h3><a href="materia.html">{title}</a></h3>{d}
        <div class="meta-row">
          <span class="meta-l">{meta}</span>
          <button class="share-min" data-share="native" data-title="{title}">Compartilhar ↗</button>
        </div>
      </div>
    </article>'''

# auditoria de 12/10/2026: a barra útil (data, redes, Assine, tema) ficava fora
# de qualquer região da página, e a matéria não tinha cabeçalho (banner). Agora
# ela mora num <header> em toda página; a faixa de título virou <div>, para não
# haver dois cabeçalhos de site na mesma tela.
TOPO = '<header class="topo">\n' + UTIL + '</header>'

def page(fname, title, desc, current, body, quiet=False, og_img=None, og_type='website', ld='', robots='', extra=''):
    # a publicidade da casa entra em todo o site, MENOS na Coxia e dentro da
    # revista (a edição fechada não carrega anúncio de site)
    _pub = '' if (fname.startswith('coxia') or fname.startswith('revista-ed-')
                  or fname.startswith('revista-prova-') or fname.startswith('anuncie')
                  or fname.startswith('producoes')) else ADS_CASA
    # Página que o próprio site tira do Google (noindex: verbete magro) não
    # leva anúncio: sem espaço, o cabeçalho não pede o script e o ads.js não
    # faz nada. Política do AdSense: anúncio só em tela com conteúdo do editor.
    if 'noindex' in (robots or ''):
        body = _re.sub(r'\s*<div class="ad-slot"[^>]*></div>', '', body)
    _ads = ('class="ad-slot"' in body) and not fname.startswith(('revista', 'coxia', 'anuncie'))
    html = head(title, desc, og_img=og_img, og_type=og_type, og_url=fname, ld=ld, ads=_ads, robots=robots, extra=extra) + '\n' + DEFS + '\n' + TOPO + '\n' + nav(current) + '\n' + body + '\n' + _pub + FOOTER + '</body>\n</html>\n'
    with open(os.path.join(ROOT, fname), 'w') as f:
        f.write(html)
    if not quiet:
        print('•', fname, len(html)//1024, 'KB')

# ---------------------------------------------------------------- NOTÍCIAS

noticias_body = band('Editoria', 'Notícias', 'Tudo o que acontece no teatro, na música e na cultura — atualizado o dia inteiro') + f'''
<main id="conteudo" class="wrap">
  <div class="filters" aria-label="Filtrar por editoria">
    <a href="#" class="on">Todas</a><a href="#">Teatro</a><a href="#">Musicais</a><a href="#">Dança</a>
    <a href="#">Ópera</a><a href="#">Música</a><a href="#">Política cultural</a><a href="#">Mercado</a>
  </div>
  <div class="news-grid">
{news_cell('ph-6','Política cultural','Novo edital federal muda as regras do fomento ao teatro — entenda ponto a ponto','Análise — há 1 h','O que abre de oportunidade e onde estão as armadilhas para grupos independentes.',big=True)}
{news_cell('ph-2','Rio de Janeiro','Casa de espetáculos anuncia temporada dedicada à dramaturgia negra','há 2 h')}
{news_cell('ph-3','Circuito','Interior de SP ganha rota de festivais com curadoria compartilhada','há 3 h')}
{news_cell('ph-1','Dança','Companhia paulista leva espetáculo premiado para turnê europeia','há 4 h')}
{news_cell('ph-5','Ópera','Montagem histórica retorna ao palco 30 anos depois da estreia','há 6 h')}
{news_cell('ph-4','Musicais','Turnê nacional esgota o primeiro lote de ingressos em 40 minutos','há 7 h')}
{news_cell('ph-3','Formação','Escola livre de teatro abre 200 vagas com bolsa integral','há 8 h')}
{news_cell('ph-2','Música','Orquestra jovem abre inscrições gratuitas para instrumentistas','há 9 h')}
{news_cell('ph-5','Bastidores','A profissão invisível que desenha a luz do espetáculo','ontem')}
  </div>
  <button class="load-more" type="button">Carregar mais notícias ↓</button>
  <div class="ad-slot" data-ad-slot="1003"></div>
</main>
'''

# ---------------------------------------------------------------- CRÍTICA

def crit(sym, score, stars, title, quote, meta):
    return f'''    <article class="crit">
      <a class="ph" href="materia.html" aria-label="Foto do espetáculo">
        <svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#{sym}"/></svg>
        <span class="ph-cap">Foto — Divulgação</span>
      </a>
      <div class="crit-body">
        <div class="score-row"><span class="score">{score}</span><span class="stars">{stars}</span></div>
        <h3><a href="materia.html">{title}</a></h3>
        <blockquote>{quote}</blockquote>
        <div class="meta-row">
          <span class="meta-l">{meta}</span>
          <button class="share-min" data-share="native" data-title="Crítica: {title}">Compartilhar ↗</button>
        </div>
      </div>
    </article>'''

critica_body = band('Editoria', 'Crítica', 'A redação assiste, pensa e assina — sem medo de opinião') + f'''
<main id="conteudo" class="wrap">
  <div class="crit-grid">
{crit('ph-2','9.1','★★★★★','Uma montagem que ousa reescrever o clássico — e acerta','“A leitura contemporânea encontra o texto sem trair a sua alma. É a produção mais corajosa do ano.”','Teatro — Estreia nacional')}
{crit('ph-4','7.5','★★★★☆','O musical biográfico que canta melhor do que conta','“Números musicais impecáveis sustentam uma dramaturgia que ainda tropeça no segundo ato.”','Musical — Em cartaz em SP')}
{crit('ph-1','8.4','★★★★☆','Dança-teatro que transforma o palco em campo de batalha','“Um elenco em estado de urgência. Saímos do teatro com o corpo alerta.”','Dança — Temporada curta')}
{crit('ph-5','6.8','★★★☆☆','A comédia que ri de si mesma antes do público','“Quando confia no próprio texto, funciona. Quando pisca para a plateia, perde o passo.”','Teatro — Em cartaz no RJ')}
{crit('ph-3','9.4','★★★★★','O monólogo que cala uma sala de oitocentos lugares','“Uma hora e quarenta sem respirar. Interpretação que já nasce referência.”','Teatro — Última semana')}
{crit('ph-6','8.0','★★★★☆','Ópera de câmara encontra o sertão — e o resultado é elétrico','“A partitura conversa com a rabeca como se sempre tivessem sido vizinhas.”','Ópera — Turnê nacional')}
  </div>
</main>
'''

# ---------------------------------------------------------------- ENTREVISTAS

def quote_card(sym, q, who, role):
    return f'''    <article class="quote-card">
      {ph(sym)}
      <div class="qbody">
        <p class="q">“{q}”</p>
        <span class="who">{who}</span>
        <span class="role">{role}</span>
        <div class="meta-row">
          <span class="meta-l">Entrevista</span>
          <button class="share-min" data-share="native" data-title="Entrevista: {who}">Compartilhar ↗</button>
        </div>
      </div>
    </article>'''

entrevistas_body = band('Editoria', 'Entrevistas', 'Conversas longas com quem faz o palco acontecer') + f'''
<main id="conteudo" class="wrap">
  <div class="quote-grid">
{quote_card('ph-1','O palco é o único lugar onde eu digo a verdade inteira','Marina Villas','Atriz — em cartaz com A Cidade Cantada')}
{quote_card('ph-3','O público do interior não é vitrine, é raiz','Téo Andrade','Diretor — turnê nacional 2026')}
{quote_card('ph-5','A coxia ensina mais que qualquer escola','Bia Camargo','Desenhista de luz — 34 produções')}
{quote_card('ph-2','Musical brasileiro não é tradução, é invenção','Lúcia Ferrante','Coreógrafa e pesquisadora')}
{quote_card('ph-4','Rir é o jeito mais rápido de falar sério','Rafael Doming','Ator e comediante')}
{quote_card('ph-6','Produzir cultura no Brasil é um ato de teimosia','Helena Prado','Produtora executiva')}
  </div>
</main>
'''

# ---------------------------------------------------------------- AGENDA

def agd(day, month, what, meta, tag):
    return f'''    <a class="agd-row" href="espetaculo.html">
      <span class="agd-date"><b>{day}</b><small>{month}</small></span>
      <span class="agd-what"><h3>{what}</h3><span class="agd-meta">{meta}</span></span>
      <span class="tag agd-tag">{tag}</span>
    </a>'''

agenda_body = band('Serviço', 'Agenda', 'O que estreia, o que sai de cartaz e o que não dá para perder') + f'''
<main id="conteudo" class="wrap">
  <div class="agd">
{agd('24','Jul — Sex','Estreia: A Cidade Cantada','Theatro Municipal — São Paulo · 21h','Musical')}
{agd('25','Jul — Sáb','Última sessão: Noturno','Teatro de Câmara — Rio de Janeiro · 20h','Teatro')}
{agd('26','Jul — Dom','Circuito de teatro de rua ocupa o centro','Praça das Artes — São Paulo · 15h · Grátis','Rua')}
{agd('29','Jul — Qua','Abertura do Festival de Inverno','Palácio das Artes — Belo Horizonte · 19h','Festival')}
{agd('31','Jul — Sex','Cabaré do Fim do Mundo — temporada nova','Teatro Oficina — São Paulo · 22h','Cabaré')}
{agd('02','Ago — Dom','Ópera de câmara no sertão — turnê','Teatro José de Alencar — Fortaleza · 19h','Ópera')}
{agd('05','Ago — Qua','Trivia Musical — gravação com plateia','Estúdio Foyer — São Paulo · 20h','Foyer')}
{agd('08','Ago — Sáb','Mostra de dança contemporânea','Teatro Riachuelo — Natal · 21h','Dança')}
  </div>
</main>
'''

# ---------------------------------------------------------------- PROGRAMAS

def epis(sym, epn, title, meta):
    return f'''    <article class="ep-cell">
      <a class="ph" href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener" aria-label="Assistir episódio">
        <svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#{sym}"/></svg>
        <span class="play">▶</span>
      </a>
      <div class="ep-body">
        <span class="meta-l">{epn}</span>
        <h3>{title}</h3>
        <div class="meta-row">
          <span class="meta-l">{meta}</span>
          <button class="share-min" data-share="native" data-title="{title}">Compartilhar ↗</button>
        </div>
      </div>
    </article>'''

programas_body = band('O canal', 'Os Programas', 'YouTube &amp; Spotify — novos episódios toda semana') + f'''
<section class="programas first">
  <div class="wrap">
    <div class="prog-grid" style="margin-top:40px">
      <a class="show" href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">
        <span class="ep">Talk — Bastidores</span><span class="tri">▶</span>
        <h3>Programa do Foyer</h3>
        <p>Conversas com elencos e os bastidores do teatro musical.</p>
      </a>
      <a class="show" href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">
        <span class="ep">Game show</span><span class="tri">▶</span>
        <h3>Trivia Musical</h3>
        <p>Artistas duelam no universo dos musicais. Quem sabe mais?</p>
      </a>
      <a class="show" href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">
        <span class="ep">Papo — Astrologia</span><span class="tri">▶</span>
        <h3>Astro em Cena</h3>
        <p>Astrologia e artes em conversas cheias de insights.</p>
      </a>
      <a class="show" href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">
        <span class="ep">Economia criativa</span><span class="tri">▶</span>
        <h3>Off Stage</h3>
        <p>Tudo o que move a cultura fora dos palcos.</p>
      </a>
      <a class="show" href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">
        <span class="ep">Coxia — Humor</span><span class="tri">▶</span>
        <h3>Coxixo de Coxia</h3>
        <p>O papo solto de quem vive o teatro por trás da cortina.</p>
      </a>
    </div>
    <div class="prog-cta">
      <a href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">Assistir no YouTube ↗</a>
      <a href="https://open.spotify.com/show/4GBFkc9ZaHC09krfoguHbm" target="_blank" rel="noopener">Ouvir no Spotify ↗</a>
    </div>
  </div>
</section>
<main id="conteudo" class="wrap">
  <div class="ad-slot" data-ad-slot="1400"></div>
  <div class="sec-head">
    <h2>Últimos episódios</h2>
    <span class="note">Direto do canal</span>
    <a href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener" class="all">Ver no YouTube ↗</a>
  </div>
  <div class="ep-grid">
{epis('ph-1','Programa do Foyer — EP 087','O elenco de A Cidade Cantada abre o jogo sobre a criação','Esta semana')}
{epis('ph-4','Trivia Musical — EP 042','Duelo: quem sabe mais sobre musicais nacionais?','Esta semana')}
{epis('ph-3','Astro em Cena — EP 035','O mapa astral dos grandes estreantes da temporada','Há 1 semana')}
{epis('ph-5','Off Stage — EP 029','Quanto custa manter um teatro aberto no Brasil','Há 1 semana')}
{epis('ph-2','Coxixo de Coxia — EP 051','Histórias que a cortina não deixou o público ver','Há 2 semanas')}
{epis('ph-6','Programa do Foyer — EP 086','A nova geração da direção musical brasileira','Há 2 semanas')}
  </div>
</main>
'''

# ---------------------------------------------------------------- ENCICLOPÉDIA

def erow(nm, of, ct):
    return f'''    <a class="ency-row" href="artista.html">
      <span class="nm">{nm}</span><span class="of">{of}</span><span class="ct">{ct}</span><span class="ar">→</span>
    </a>'''

enciclopedia_body = band('Projeto Foyer', 'Enciclopédia do Teatro Musical Brasileiro', 'Memória viva — cada nome clicável leva à trajetória completa') + f'''
<main id="conteudo" class="wrap">
  <div class="ency-stats">
    <div class="stat"><span class="n" data-v="312">0</span><span class="l">Espetáculos</span></div>
    <div class="stat"><span class="n" data-v="1240">0</span><span class="l">Artistas &amp; equipes</span></div>
    <div class="stat"><span class="n" data-v="96">0</span><span class="l">Teatros mapeados</span></div>
  </div>
  <form class="ency-search" onsubmit="return false;">
    <input type="search" placeholder="Busque por artista, espetáculo, teatro ou função…" aria-label="Buscar na enciclopédia">
    <button type="submit">Buscar</button>
  </form>
  <div class="ency-table" role="group" aria-label="Índice de artistas">
    <div class="ency-row head">
      <span>Nome</span><span class="of">Ofício</span><span class="ct">Produções</span><span class="ar"></span>
    </div>
{erow('Marina Villas','Atriz · Diretora musical','012')}
{erow('Téo Andrade','Diretor · Dramaturgo','021')}
{erow('Lúcia Ferrante','Coreógrafa','017')}
{erow('Rafael Doming','Ator · Cantor','009')}
{erow('Bia Camargo','Desenhista de luz','034')}
{erow('Helena Prado','Produtora executiva','026')}
{erow('Caio Bezerra','Diretor musical · Arranjador','019')}
{erow('Duda Marinho','Atriz · Bailarina','011')}
{erow('Otávio Lins','Cenógrafo','023')}
{erow('Sofia Rezende','Figurinista','028')}
  </div>
  <div class="ency-note">
    <span>Fase 2 — banco de dados completo com ficha técnica de cada produção</span>
    <a href="mailto:contato@foyer.digital?subject=Sugest%C3%A3o%20de%20verbete" class="go">Sugerir um verbete →</a>
  </div>
</main>
'''

# ---------------------------------------------------------------- REVISTA

def ed_card(sym, num, date, title, sum_, cover_title):
    return f'''    <article class="ed-card">
      <a class="ed-cover" href="#" data-open-reader aria-label="Ler a edição {num}">
        <svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#{sym}"/></svg>
        <span class="m">
          <img src="assets/logo/foyer-stacked-gold-sm.png" alt="FOYER">
          <span>Edição {num}<br>{date}</span>
        </span>
        <span class="t">{cover_title}</span>
      </a>
      <div class="ed-body">
        <span class="meta-l"><b>Edição {num}</b> — {date}</span>
        <p class="sum">{sum_}</p>
        <div class="ed-actions">
          <button class="go" data-open-reader type="button">Ler online</button>
          <button class="pdf" type="button" disabled title="Disponível na versão final">PDF — em breve</button>
        </div>
      </div>
    </article>'''

revista_body = band('Newsletter semanal', 'A Revista do Foyer', 'Toda sexta, uma edição fechada — como uma revista impressa, para ler na tela ou baixar') + f'''
<main id="conteudo" class="wrap">
  <div class="rev-hero" id="assinar">
    <div class="rev-copy">
      <h2>Uma revista de verdade, toda quinta para assinantes</h2>
      <p>A semana do teatro brasileiro editada com começo, meio e fim: reportagem de capa, críticas da semana, agenda comentada e os bastidores dos programas — diagramada como uma revista impressa.</p>
      <div class="feats">
        <span>Edição fechada semanal — sem rolagem infinita</span>
        <span>Leia no site como revista ou baixe o PDF</span>
        <span>Grátis no seu e-mail, toda quinta às 7h — um dia antes de todo mundo</span>
      </div>
    </div>
    <div class="signup-card" id="signup-conversa">
      <h3>Assinante lê na quinta, às 7h</h3>
      <p class="sg-chamada">Uma edição fechada, com começo, meio e fim, na sua caixa de entrada. De graça.</p>
      <button type="button" class="sg-abrir" data-conversa>🎟 Quero a minha</button>
      <span class="fine">Sem spam, cancele quando quiser. Nunca vendemos seus dados. <a href="privacidade.html">Privacidade</a></span>
    </div>
  </div>

  <div class="sec-head">
    <h2>Edições anteriores</h2>
    <span class="note">Arquivo completo — uma por semana</span>
  </div>
  <div class="ed-grid">
{ed_card('ph-1','Nº 214','17 Jul 2026','O ano do musical brasileiro','Reportagem de capa sobre a dramaturgia nacional, 3 críticas, agenda de 12 estreias.','O ano do musical brasileiro')}
{ed_card('ph-2','Nº 213','10 Jul 2026','Atrás da cortina','A economia invisível da coxia: quem sustenta o espetáculo quando a luz apaga.','Atrás da cortina')}
{ed_card('ph-3','Nº 212','03 Jul 2026','A plateia voltou','Os números da retomada: ocupação recorde nas casas de espetáculo do país.','A plateia voltou')}
{ed_card('ph-4','Nº 211','26 Jun 2026','Letreiro aceso','Especial: os 10 teatros históricos que voltaram à ativa na última década.','Letreiro aceso')}
{ed_card('ph-5','Nº 210','19 Jun 2026','Ofícios do palco','Da contrarregragem ao desenho de som: os ofícios que ninguém aplaude de pé.','Ofícios do palco')}
{ed_card('ph-6','Nº 209','12 Jun 2026','Degraus','Formação teatral no Brasil: onde estudar, quanto custa, quem está subindo.','Degraus')}
  </div>
</main>

<!-- leitor da revista -->
<div class="reader" id="reader" role="dialog" aria-modal="true" aria-label="Leitor da revista">
  <div class="pg capa on">
    <img src="assets/logo/foyer-stacked-gold.png" alt="FOYER">
    <span class="ed-n">Edição Nº 214 — 17 de julho de 2026</span>
    <h2>O ano do musical brasileiro</h2>
    <span class="ed-n">Reportagem de capa · Crítica · Agenda</span>
  </div>
  <div class="pg">
    <div class="folio"><span>Foyer — Edição Nº 214</span><span>Sumário</span></div>
    <h3>Nesta edição</h3>
    <ul class="sumario">
      <li><span>Carta da redação — o palco como praça</span><span class="n">02</span></li>
      <li><span>Capa: o ano do musical brasileiro</span><span class="n">04</span></li>
      <li><span>Crítica: três estreias, três veredictos</span><span class="n">09</span></li>
      <li><span>Entrevista: Marina Villas abre o jogo</span><span class="n">12</span></li>
      <li><span>Agenda comentada da semana</span><span class="n">15</span></li>
      <li><span>Coxia: o que a cortina escondeu</span><span class="n">18</span></li>
    </ul>
  </div>
  <div class="pg">
    <div class="folio"><span>Reportagem de capa</span><span>04</span></div>
    <h3>O ano do musical brasileiro</h3>
    <div class="cols">
      <p class="drop">Durante décadas, o musical brasileiro viveu de licenças: títulos da Broadway traduzidos, coreografias importadas quadro a quadro, cenografias replicadas sob contrato. A temporada que agora se encerra virou essa página. Das vinte maiores bilheterias do ano, catorze são de dramaturgia original — número impensável há dez anos.</p>
      <p>A virada não aconteceu por acaso. Uma geração inteira de autores, arranjadores e diretores formada nos cursos livres dos anos 2010 chegou à maturidade criativa ao mesmo tempo em que o público demonstrou apetite por histórias com sotaque próprio.</p>
      <p>Os produtores ouvidos pela redação apontam o mesmo dado: o espectador que antes comprava o selo internacional hoje compra o tema — e quer se ver no palco. O resultado está nas casas lotadas e nas filas de espera por ingressos de última hora.</p>
      <p>O desafio da próxima temporada é de fôlego: transformar o momento em movimento, e o movimento em mercado permanente.</p>
    </div>
  </div>
  <div class="pg capa">
    <img src="assets/logo/foyer-stacked-gold.png" alt="FOYER">
    <span class="ed-n">Até sexta que vem</span>
    <h2>A próxima edição já está sendo escrita</h2>
    <span class="ed-n">foyer.digital — São Paulo, Brasil</span>
  </div>
  <div class="reader-ctrl">
    <button type="button" id="rd-prev">← Anterior</button>
    <span id="rd-count">1 / 4</span>
    <button type="button" id="rd-next">Próxima →</button>
    <button type="button" id="rd-close">Fechar ✕</button>
  </div>
</div>

<script>
// leitor da revista — paginação simples
(function(){{
  var reader = document.getElementById('reader');
  var pages = reader.querySelectorAll('.pg');
  var count = document.getElementById('rd-count');
  var i = 0;
  function show(n){{
    i = Math.max(0, Math.min(pages.length - 1, n));
    pages.forEach ? null : null;
    for(var k = 0; k < pages.length; k++) pages[k].classList.toggle('on', k === i);
    count.textContent = (i + 1) + ' / ' + pages.length;
  }}
  document.addEventListener('click', function(e){{
    if(e.target.closest('[data-open-reader]')){{ e.preventDefault(); reader.classList.add('open'); show(0); }}
  }});
  document.getElementById('rd-prev').addEventListener('click', function(){{ show(i - 1); }});
  document.getElementById('rd-next').addEventListener('click', function(){{ show(i + 1); }});
  document.getElementById('rd-close').addEventListener('click', function(){{ reader.classList.remove('open'); }});
  document.addEventListener('keydown', function(e){{
    if(!reader.classList.contains('open')) return;
    if(e.key === 'Escape') reader.classList.remove('open');
    if(e.key === 'ArrowRight') show(i + 1);
    if(e.key === 'ArrowLeft') show(i - 1);
  }});
}})();
</script>
'''

# ---------------------------------------------------------------- CAPA (index)

index_body = '''<!-- ===================== TICKER ===================== -->
<div class="ticker" role="marquee" aria-label="Últimas notícias">
  <div class="ticker-inner">
    <div class="ticker-seq">
      <span><b>Últimas</b> Musical brasileiro anuncia turnê em 12 capitais</span>
      <span>Edital federal destina R$ 180 mi às artes cênicas</span>
      <span>Prêmio de teatro divulga os finalistas de 2026</span>
      <span>Estreia: a ópera que reabre o teatro histórico do centro</span>
      <span>Festival de Curitiba confirma datas da próxima edição</span>
    </div>
    <div class="ticker-seq" aria-hidden="true">
      <span><b>Últimas</b> Musical brasileiro anuncia turnê em 12 capitais</span>
      <span>Edital federal destina R$ 180 mi às artes cênicas</span>
      <span>Prêmio de teatro divulga os finalistas de 2026</span>
      <span>Estreia: a ópera que reabre o teatro histórico do centro</span>
      <span>Festival de Curitiba confirma datas da próxima edição</span>
    </div>
  </div>
</div>

<!-- ===================== MASTHEAD ===================== -->
<header class="masthead">
  <div class="wrap">
    <div class="mast-side left">
      <span class="ln">Edição Nº 214</span>
      <span>Ano I — Diária</span>
      <span>Teatro · Música · Cultura</span>
    </div>
    <a class="logo-link" href="./" aria-label="FOYER — voltar à capa">
      <img class="logo-img" src="assets/logo/foyer-stacked-gold-200.png" srcset="assets/logo/foyer-stacked-gold-200.png 216w, assets/logo/foyer-stacked-gold-400.png 432w" sizes="(max-width:600px) 91px, 216px" alt="FOYER" width="216" height="200">
    </a>
    <div class="mast-side right">
      <span class="ln">São Paulo — Brasil</span>
      <span>Portal + Canal</span>
      <span>foyer.digital</span>
    </div>
    <div class="mast-tagline">O saguão do teatro brasileiro</div>
  </div>
</header>
'''

# nota: o masthead vem ANTES da nav na capa; o gerador da capa monta na ordem certa
index_main = '''<main id="conteudo">
<section class="frontpage wrap">
  <div class="fp-grid">
    <article class="manchete">
      <a class="ph cover" href="materia.html" aria-label="Foto da reportagem de capa">
        <svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#ph-1"/></svg>
        <span class="ph-cap">Foto — Divulgação</span>
      </a>
      <div class="manchete-body">
        <div class="tags">
          <span class="tag wine">Em cartaz</span>
          <span class="tag">Reportagem de capa</span>
        </div>
        <h1><a href="materia.html">A temporada em que o musical brasileiro decidiu contar as próprias histórias</a></h1>
        <p class="dek">De biografias a fábulas urbanas, as grandes produções da estação abandonam a tradução literal da Broadway para inventar uma dramaturgia com sotaque nacional — e o público respondeu lotando as casas.</p>
        <div class="share-row" role="group" aria-label="Compartilhar esta matéria">
          <button class="sbtn" data-share="whats" data-title="A temporada em que o musical brasileiro decidiu contar as próprias histórias">WhatsApp</button>
          <button class="sbtn" data-share="x" data-title="A temporada em que o musical brasileiro decidiu contar as próprias histórias">X / Twitter</button>
          <button class="sbtn" data-share="face" data-title="A temporada em que o musical brasileiro decidiu contar as próprias histórias">Facebook</button>
          <button class="sbtn" data-share="copy" data-title="A temporada em que o musical brasileiro decidiu contar as próprias histórias">Copiar link</button>
        </div>
        <div class="foot">
          <span>Por Redação Foyer — 8 min de leitura</span>
          <a href="materia.html" class="ler">Ler a reportagem →</a>
        </div>
      </div>
    </article>

    <aside class="giro" aria-label="Notícias em tempo real">
      <div class="giro-head">
        <span class="live"><span class="dot"></span> O Giro</span>
        <span>Atualizado agora</span>
      </div>
      <div class="giro-list">
        <a class="giro-item" href="materia.html"><span class="t">14:20</span><span class="h">Turnê nacional esgota o primeiro lote em 40 minutos</span></a>
        <a class="giro-item" href="materia.html"><span class="t">13:05</span><span class="h">Diretora brasileira é convidada para festival em Avignon</span></a>
        <a class="giro-item" href="materia.html"><span class="t">11:48</span><span class="h">Teatro histórico do centro reabre após cinco anos de restauro</span></a>
        <a class="giro-item" href="materia.html"><span class="t">10:31</span><span class="h">Musical infantil ganha sessão com acessibilidade em Libras</span></a>
        <a class="giro-item" href="materia.html"><span class="t">09:56</span><span class="h">Elenco da nova montagem é anunciado; ensaios começam em agosto</span></a>
        <a class="giro-item" href="materia.html"><span class="t">09:12</span><span class="h">Prêmio da crítica divulga a lista de finalistas do ano</span></a>
        <a class="giro-item" href="materia.html"><span class="t">08:40</span><span class="h">Circuito de teatro de rua ocupa o centro neste fim de semana</span></a>
      </div>
      <a class="giro-more" href="noticias.html">+ 32 notícias hoje →</a>
    </aside>
  </div>

  <div class="fp-sub">
    <article>
      <a class="ph" href="materia.html" aria-label="Foto da matéria">
        <svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#ph-5"/></svg>
        <span class="ph-cap">Foto — Divulgação</span>
      </a>
      <div class="sub-body">
        <span class="num">002 — Bastidores</span>
        <h3><a href="materia.html">A profissão invisível que desenha a luz do espetáculo</a></h3>
        <p>Um ofício que decide o que a plateia enxerga — e o que não.</p>
        <div class="meta-row">
          <span class="meta-l">há 3 h</span>
          <button class="share-min" data-share="native" data-title="A profissão invisível que desenha a luz do espetáculo">Compartilhar ↗</button>
        </div>
      </div>
    </article>
    <article>
      <a class="ph" href="#" aria-label="Foto da matéria">
        <svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#ph-4"/></svg>
        <span class="ph-cap">Foto — Divulgação</span>
      </a>
      <div class="sub-body">
        <span class="num">003 — Mercado</span>
        <h3><a href="materia.html">Quanto custa montar um musical no Brasil em 2026</a></h3>
        <p>Planilhas abertas: produtores detalham o caminho do dinheiro.</p>
        <div class="meta-row">
          <span class="meta-l">há 5 h</span>
          <button class="share-min" data-share="native" data-title="Quanto custa montar um musical no Brasil em 2026">Compartilhar ↗</button>
        </div>
      </div>
    </article>
    <article>
      <a class="ph" href="#" aria-label="Foto da matéria">
        <svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#ph-3"/></svg>
        <span class="ph-cap">Foto — Divulgação</span>
      </a>
      <div class="sub-body">
        <span class="num">004 — Perfil</span>
        <h3><a href="materia.html">A atriz que trocou a televisão pelo teatro de câmara</a></h3>
        <p>Sobre risco, silêncio e o que sobra depois dos aplausos.</p>
        <div class="meta-row">
          <span class="meta-l">ontem</span>
          <button class="share-min" data-share="native" data-title="A atriz que trocou a televisão pelo teatro de câmara">Compartilhar ↗</button>
        </div>
      </div>
    </article>
  </div>
</section>

<!-- ===================== NOTÍCIAS ===================== -->
<section id="noticias" class="wrap">
  <div class="sec-head">
    <h2>Notícias</h2>
    <span class="note">Edição de hoje — 24 publicadas</span>
    <a href="noticias.html" class="all">Ver todas →</a>
  </div>
  <div class="news-grid">
''' + news_cell('ph-6','Política cultural','Novo edital federal muda as regras do fomento ao teatro — entenda ponto a ponto','Análise — há 1 h','O que abre de oportunidade e onde estão as armadilhas para grupos independentes.',big=True) + '\n' + \
news_cell('ph-2','Rio de Janeiro','Casa de espetáculos anuncia temporada dedicada à dramaturgia negra','há 2 h') + '\n' + \
news_cell('ph-3','Circuito','Interior de SP ganha rota de festivais com curadoria compartilhada','há 3 h') + '\n' + \
news_cell('ph-1','Dança','Companhia paulista leva espetáculo premiado para turnê europeia','há 4 h') + '\n' + \
news_cell('ph-5','Ópera','Montagem histórica retorna ao palco 30 anos depois da estreia','há 6 h') + '''
  </div>
  <div class="ad-slot" data-ad-slot="1001"></div>
</section>

<!-- ===================== CRÍTICA ===================== -->
<section id="critica" class="wrap">
  <div class="sec-head">
    <h2>Crítica</h2>
    <span class="note">Em vídeo, por Kyra Piscitelli — os espetáculos em cartaz</span>
    <a href="critica.html" class="all">Todas as críticas →</a>
  </div>
  <div class="ep-grid">
__CRITICA_CAPA__
  </div>
  <div class="ad-slot" data-ad-slot="1002"></div>
</section>

<!-- ===================== PROGRAMAS ===================== -->
<section id="programas" class="programas">
  <div class="wrap">
    <div class="sec-head">
      <h2>Os Programas</h2>
      <span class="note">YouTube &amp; Spotify — novos episódios toda semana</span>
    </div>
    <div class="prog-grid">
      <a class="show" href="programas.html">
        <span class="ep">Talk — Bastidores</span><span class="tri">▶</span>
        <h3>Programa do Foyer</h3>
        <p>Conversas com elencos e os bastidores do teatro musical.</p>
      </a>
      <a class="show" href="programas.html">
        <span class="ep">Game show</span><span class="tri">▶</span>
        <h3>Trivia Musical</h3>
        <p>Artistas duelam no universo dos musicais. Quem sabe mais?</p>
      </a>
      <a class="show" href="programas.html">
        <span class="ep">Papo — Astrologia</span><span class="tri">▶</span>
        <h3>Astro em Cena</h3>
        <p>Astrologia e artes em conversas cheias de insights.</p>
      </a>
      <a class="show" href="programas.html">
        <span class="ep">Economia criativa</span><span class="tri">▶</span>
        <h3>Off Stage</h3>
        <p>Tudo o que move a cultura fora dos palcos.</p>
      </a>
      <a class="show" href="programas.html">
        <span class="ep">Coxia — Humor</span><span class="tri">▶</span>
        <h3>Coxixo de Coxia</h3>
        <p>O papo solto de quem vive o teatro por trás da cortina.</p>
      </a>
    </div>
    <div class="prog-cta">
      <a href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">Assistir no YouTube ↗</a>
      <a href="https://open.spotify.com/show/4GBFkc9ZaHC09krfoguHbm" target="_blank" rel="noopener">Ouvir no Spotify ↗</a>
    </div>
  </div>
</section>

<!-- ===================== ENCICLOPÉDIA ===================== -->
<section id="enciclopedia" class="wrap">
  <div class="sec-head">
    <h2>Enciclopédia do Teatro Musical Brasileiro</h2>
    <span class="note">Memória viva — em catalogação</span>
    <a href="enciclopedia.html" class="all">Explorar →</a>
  </div>
  <div class="ency-stats">
    <div class="stat"><span class="n" data-v="312">0</span><span class="l">Espetáculos</span></div>
    <div class="stat"><span class="n" data-v="1240">0</span><span class="l">Artistas &amp; equipes</span></div>
    <div class="stat"><span class="n" data-v="96">0</span><span class="l">Teatros mapeados</span></div>
  </div>
  <div class="ency-table" role="group" aria-label="Índice de artistas">
    <div class="ency-row head">
      <span>Nome</span><span class="of">Ofício</span><span class="ct">Produções</span><span class="ar"></span>
    </div>
''' + erow('Marina Villas','Atriz · Diretora musical','012') + '\n' + \
erow('Téo Andrade','Diretor · Dramaturgo','021') + '\n' + \
erow('Lúcia Ferrante','Coreógrafa','017') + '\n' + \
erow('Bia Camargo','Desenhista de luz','034') + '''
  </div>
  <div class="ency-note">
    <span>Clique em qualquer nome e veja a trajetória inteira — cada papel, cada ficha técnica</span>
    <a href="enciclopedia.html" class="go">Explorar a enciclopédia →</a>
  </div>
</section>
</main>

<!-- ===================== REVISTA ===================== -->
<section class="news-bar" aria-labelledby="h-revista-capa">
  <div class="wrap">
    <h2 id="h-revista-capa">A Revista do Foyer — assinante lê um dia antes</h2>
    <div class="go-rev">
      <button type="button" data-conversa>🎟 Assinar em um minuto</button>
      <a href="revista.html">conhecer a revista →</a>
    </div>
  </div>
</section>
'''

# ---------------------------------------------------------------- COXIA (admin)

coxia_body = open(os.path.join(ROOT, 'tools/coxia_body.html'), encoding='utf-8').read()

# ---------------------------------------------------------------- MATÉRIA (modelo)

materia_body = '''<main id="conteudo" class="wrap">
<article class="art">
  <div class="art-head">
    <div class="tags">
      <span class="tag wine">Em cartaz</span>
      <span class="tag">Reportagem de capa</span>
    </div>
    <h1>A temporada em que o musical brasileiro decidiu contar as próprias histórias</h1>
    <div class="art-byline">
      <span>Por <b>Redação Foyer</b> — São Paulo</span>
      <span>22.07.2026 · 8 min de leitura</span>
    </div>
    <div class="share-row" role="group" aria-label="Compartilhar esta matéria">
      <button class="sbtn" data-share="whats" data-title="A temporada em que o musical brasileiro decidiu contar as próprias histórias">WhatsApp</button>
      <button class="sbtn" data-share="x" data-title="A temporada em que o musical brasileiro decidiu contar as próprias histórias">X / Twitter</button>
      <button class="sbtn" data-share="face" data-title="A temporada em que o musical brasileiro decidiu contar as próprias histórias">Facebook</button>
      <button class="sbtn" data-share="copy" data-title="A temporada em que o musical brasileiro decidiu contar as próprias histórias">Copiar link</button>
    </div>
  </div>
  <figure class="art-cover">
    <span class="ph"><svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#ph-1"/></svg></span>
    <figcaption>O elenco no ensaio aberto da nova temporada — Foto: Divulgação</figcaption>
  </figure>
  <div class="ad-slot" data-ad-slot="2001" data-ad-formato="artigo"></div>
  <div class="art-body">
    <p class="drop">Durante décadas, o musical brasileiro viveu de licenças: títulos da Broadway traduzidos, coreografias importadas quadro a quadro, cenografias replicadas sob contrato. A temporada que agora se encerra virou essa página.</p>
    <h2>O público comprou o tema</h2>
    <p>Os produtores ouvidos pela redação apontam o mesmo dado: o espectador que antes comprava o selo internacional hoje compra o tema — e quer se ver no palco.</p>
    <blockquote class="pull">“O espectador que antes comprava o selo internacional hoje compra o tema — e quer se ver no palco.”</blockquote>
    <div class="ad-slot" data-ad-slot="2002"></div>
    <p>O desafio da próxima temporada: transformar o momento em movimento, e o movimento em mercado permanente.</p>
  </div>
  <div class="art-foot">
    <div class="tags"><span class="tag">Teatro musical</span><span class="tag">Mercado</span></div>
  </div>
</article>
<section>
  <div class="sec-head">
    <h2>Leia também</h2>
    <span class="note">Da mesma editoria</span>
  </div>
  <div class="news-grid three">
''' + news_cell('ph-5','Bastidores','A profissão invisível que desenha a luz do espetáculo','há 3 h') + '\n' + \
news_cell('ph-4','Mercado','Quanto custa montar um musical no Brasil em 2026','há 5 h') + '\n' + \
news_cell('ph-3','Perfil','A atriz que trocou a televisão pelo teatro de câmara','ontem') + '''
  </div>
  <div class="ad-slot" data-ad-slot="2003"></div>
</section>
</main>
'''

# ---------------------------------------------------------------- ARTISTA (verbete)

def credit(prod, fn, teatro, ano):
    return f'''    <a class="ency-row four" href="espetaculo.html">
      <span class="nm">{prod}</span><span class="of">{fn}</span><span class="of">{teatro}</span><span class="ct">{ano}</span>
    </a>'''

artista_body = band('Enciclopédia — Verbete', 'Marina Villas', 'Atriz · Cantora · Diretora musical — São Paulo, SP') + '''
<main id="conteudo" class="wrap">
  <div class="ency-stats">
    <div class="stat"><span class="n" data-v="12">0</span><span class="l">Produções</span></div>
    <div class="stat"><span class="n" data-v="15">0</span><span class="l">Anos de carreira</span></div>
    <div class="stat"><span class="n" data-v="3">0</span><span class="l">Prêmios</span></div>
  </div>
  <div class="sec-head">
    <h2>Trajetória</h2>
    <span class="note">Cada espetáculo é clicável — siga o fio</span>
  </div>
  <div class="ency-table" role="group" aria-label="Produções de Marina Villas">
    <div class="ency-row head four">
      <span>Espetáculo</span><span class="of">Função</span><span class="of">Teatro</span><span class="ct">Ano</span>
    </div>
''' + credit('A Cidade Cantada','Protagonista','Theatro Municipal — SP','2025') + '\n' + \
credit('Rua de Baixo, o Musical','Direção musical','Teatro Porto — SP','2024') + '\n' + \
credit('Noturno','Elenco','Teatro de Câmara — RJ','2023') + '\n' + \
credit('Cabaré do Fim do Mundo','Solista','Teatro Oficina — SP','2022') + '''
  </div>
  <div class="ad-slot" data-ad-slot="3001"></div>
</main>
'''

# ---------------------------------------------------------------- ESPETÁCULO

def ficha(fn, nome):
    return f'''    <a class="ency-row" href="artista.html">
      <span class="of">{fn}</span><span class="nm">{nome}</span><span class="ct"></span><span class="ar">→</span>
    </a>'''

espetaculo_body = band('Enciclopédia — Espetáculo', 'A Cidade Cantada', 'Musical original — 2025 · Theatro Municipal, São Paulo') + '''
<main id="conteudo" class="wrap">
  <div class="sec-head">
    <h2>Ficha técnica</h2>
    <span class="note">Cada nome é clicável — veja a trajetória completa</span>
  </div>
  <div class="ency-table" role="group" aria-label="Ficha técnica">
    <div class="ency-row head">
      <span class="of">Função</span><span>Nome</span><span class="ct"></span><span class="ar"></span>
    </div>
''' + ficha('Protagonista','Marina Villas') + '\n' + \
ficha('Direção','Téo Andrade') + '\n' + \
ficha('Coreografia','Lúcia Ferrante') + '\n' + \
ficha('Desenho de luz','Bia Camargo') + '\n' + \
ficha('Direção musical','Caio Bezerra') + '''
  </div>
  <div class="ad-slot" data-ad-slot="3002"></div>
</main>
'''

# ---------------------------------------------------------------- BUSCA

# O olho da busca era um número escrito na mão, congelado numa contagem
# antiga: dizia 1.514 enquanto a enciclopédia dizia 1.578 e o rodapé da mesma
# tela dizia 4.221. Três respostas para "de que tamanho é esta casa" fazem o
# leitor duvidar de tudo o mais. Agora o número sai da contagem de verdade.
# O número entra como marca (__ACERVO__) e só é trocado na hora de gravar a
# página, porque aqui em cima o acervo ainda nem foi lido do disco.
busca_body = band('Ferramenta', 'Buscar',
                  'Todo o acervo do Foyer — __ACERVO__ matérias, mais artistas e espetáculos') + '''
<main id="conteudo" class="wrap">
  <form class="ency-search" role="search" aria-label="Buscar no acervo" style="border-top:var(--b); margin-top:26px" onsubmit="return false;">
    <input type="search" id="q" placeholder="Digite: espetáculo, artista, teatro…" aria-label="Buscar no site" autofocus>
    <button type="submit">Buscar</button>
  </form>
  <!-- só a contagem (#busca-mais) é anunciada; a lista inteira relida a cada
       tecla era ruído para o leitor de tela (auditoria de 12/10/2026) -->
  <div class="ency-table" id="res"></div>
  <p class="meta-l" style="display:block; padding:12px 4px 0" id="busca-mais" aria-live="polite"></p>
  <p class="meta-l" style="display:block; padding:18px 4px" id="busca-info">Carregando o índice do acervo…</p>
</main>
<script>
(function(){
  var IDX = [], FALHOU = false;
  var info = document.getElementById('busca-info');
  var mais = document.getElementById('busca-mais');
  var q = document.getElementById('q'), res = document.getElementById('res');
  fetch('assets/busca-index.json').then(function(r){ return r.json(); }).then(function(d){
    IDX = d;
    // os campos já normalizados uma vez só, na chegada do índice: antes cada
    // tecla tirava acento de 5 mil títulos de novo (12/10/2026)
    for(var j=0; j<IDX.length; j++){
      var x = IDX[j];
      x._t = norm(x.t || ''); x._p = norm(x.p || ''); x._ca = norm((x.c || '') + ' ' + (x.a || ''));
    }
    // O índice junta matéria, verbete de pessoa e as seções do site.
    // Chamar os 4.221 de "matérias" era contar 2.643 pessoas como matéria,
    // e o leitor via isso brigando com o número do olho da própria página.
    var mat = 0, pes = 0, out = 0;
    for(var i=0; i<IDX.length; i++){
      var u = IDX[i].u || '';
      if(u.indexOf('post-') === 0) mat++;
      else if(u.indexOf('pessoa-') === 0) pes++;
      else out++;
    }
    var n = function(x){ return x.toLocaleString('pt-BR'); };
    // o resto são as seções (Agenda, Revista...), não episódios (auditoria de 10/10/2026)
    info.textContent = n(mat) + ' matérias, ' + n(pes) + ' pessoas'
      + (out ? ' e ' + n(out) + ' seções do site' : '') + ' — digite para buscar';
    // quem digitou antes de o índice chegar ficava com "Nada encontrado"
    // até apagar e digitar de novo (auditoria de 10/10/2026)
    if(q.value.trim().length >= 2) render();
  }).catch(function(){
    FALHOU = true;
    info.textContent = 'Não foi possível carregar o índice.';
    if(q.value.trim().length >= 2) render();
  });
  function norm(s){ return s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,''); }
  // O título de uma matéria é escrito por gente e pode ter < ou > um dia
  // (uma peça chamada "Peça <Anônima>", um verbete com aspas). Como a lista
  // é montada com innerHTML, texto sem tratamento viraria marcação de
  // verdade. Escapar aqui é barato e fecha a porta antes de ela existir.
  function esc(s){
    return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){
      return { '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' }[c];
    });
  }
  var TETO = 40;
  // a data da matéria no resultado (12/10/2026): "12/10/2026"
  function data(d){ return /^\\d{4}-\\d{2}-\\d{2}/.test(d || '') ? d.slice(8,10) + '/' + d.slice(5,7) + '/' + d.slice(0,4) : ''; }
  function render(){
    var v = norm(q.value.trim());
    if(v.length < 2){ res.innerHTML=''; mais.textContent=''; return; }
    if(!IDX.length){
      res.innerHTML = '<div class="ency-row"><span class="of">' + (FALHOU
        ? 'Não foi possível carregar o índice. Recarregue a página para buscar.'
        : 'Carregando o índice do acervo…') + '</span></div>';
      mais.textContent = '';
      return;
    }
    var hits = [], achados = 0;
    // Palavras em qualquer ordem (12/10/2026): "raiz newton" acha "A Raiz",
    // de Newton Moreno. Cada palavra precisa aparecer em algum lugar (título,
    // quem aparece, editoria ou autor). Pontuação (vistoria de 06/10/2026):
    // nome de verbete igual ao termo > frase inteira no título > todas as
    // palavras no título > em quem aparece > editoria/autor. Empate fica na
    // ordem do índice, que já é a mais nova primeiro.
    var pals = v.split(/\\s+/).filter(function(x){ return x.length > 0; });
    for(var i=0; i<IDX.length; i++){
      var it = IDX[i];
      var t = it._t, pes = it._p, ca = it._ca;
      var tudo = t + ' ' + pes + ' ' + ca, ok = true, noTit = true, nTit = 0;
      for(var k=0; k<pals.length; k++){
        if(tudo.indexOf(pals[k]) < 0){ ok = false; break; }
        if(t.indexOf(pals[k]) < 0) noTit = false; else nTit++;
      }
      if(!ok) continue;
      var s = 0;
      if(t === v) s = 100; else if(t.indexOf(v) === 0) s = 60; else if(t.indexOf(v) >= 0) s = 50;
      else if(noTit) s = 40;
      if(!s && pes.indexOf(v) >= 0) s = 30;
      if(!s) s = 10 + Math.min(nTit, 5) * 4;  // mais palavras no título, mais acima
      if(it.c === 'Enciclopédia' && s >= 50) s += 5;
      if(it.c === 'Seção') s += 3;
      achados++;
      hits.push({ it: it, s: s, i: i });
    }
    hits.sort(function(x, y){ return y.s - x.s || x.i - y.i; });
    hits = hits.slice(0, TETO).map(function(h){ return h.it; });
    res.innerHTML = hits.length
      ? hits.map(function(i){ return '<a class="ency-row" href="'+esc(i.u)+'"><span class="nm">'+esc(i.t)+'</span><span class="of">'+esc(i.c)+'</span><span class="ct">'+esc([i.a||'', data(i.d)].filter(Boolean).join(' · '))+'</span><span class="ar">→</span></a>'; }).join('')
      : '<div class="ency-row"><span class="of">Nada encontrado. Tente a <a href="enciclopedia.html">Enciclopédia</a> ou as <a href="noticias.html">Notícias</a>.</span></div>';
    // cortar em 40 sem avisar fazia toda busca grande parecer pequena
    mais.textContent = achados > hits.length
      ? 'Mostrando ' + hits.length + ' de ' + achados.toLocaleString('pt-BR') + ' resultados. Escreva mais para afinar a busca.'
      : (achados ? achados.toLocaleString('pt-BR') + (achados === 1 ? ' resultado' : ' resultados') : '');
  }
  // espera a pessoa parar de digitar (150 ms) antes de refazer a lista: no
  // celular cada tecla custava até 250 ms de tela travada (12/10/2026)
  var _espera = null;
  q.addEventListener('input', function(){ clearTimeout(_espera); _espera = setTimeout(render, 150); });
  // busca.html?q=alguma-coisa já chega procurando. Serve para link de fora,
  // para o buscador do Google (a caixa de pesquisa que ele mostra abaixo do
  // site) e para a pessoa poder mandar o resultado de uma busca a alguém.
  try{
    var veio = new URLSearchParams(location.search).get('q');
    if(veio){
      q.value = veio;
      var tenta = 0;
      (function espera(){
        if(IDX.length || tenta++ > 40){ render(); return; }
        setTimeout(espera, 100);
      })();
    }
  }catch(e){}
})();
</script>
'''

# ---------------------------------------------------------------- PRIVACIDADE

# 12/10/2026 (auditoria, achados 86 e 73): a política dizia que o site
# coletava "apenas" nome e e-mail e que a lista não ia a terceiros. O código
# grava também cidade, frequência, interesses e conteúdos (assets/site.js),
# guarda inscrições de avisos (foyer_push), métricas de leitura
# (foyer_metricas) e pedidos de anúncio com CPF ou CNPJ e endereço
# (anuncie.html), e usa Supabase, Brevo, GitHub Pages e Google AdSense.
# O texto abaixo descreve só o que o código faz hoje. Ao mudar o que o site
# coleta ou com quem fala, mude aqui também.
# Controlador: razão social e CNPJ informados pelo Pedro em 12/10/2026.
# Encarregado (art. 41): o próprio Pedro, por decisão dele em 13/10/2026.
# EM ABERTO PARA O PEDRO: prazos exatos de guarda das métricas e dos pedidos
# de anúncio.
try:
    _PRIV_EMAIL = (_json0.load(open(os.path.join(ROOT, 'import/site.json'))) or {}).get('emailContato') or ''
except Exception:
    _PRIV_EMAIL = ''
_PRIV_EMAIL = _PRIV_EMAIL or 'contato@foyer.digital'
_PRIV_MAIL = f'<a href="mailto:{_html.escape(_PRIV_EMAIL)}">{_html.escape(_PRIV_EMAIL)}</a>'
_PRIV_CONTATO = _PRIV_MAIL + ' ou a página de <a href="contato.html">contato</a>'

privacidade_body = band('Institucional', 'Política de Privacidade', 'Última atualização: 12 de outubro de 2026') + f'''
<main id="conteudo" class="wrap">
  <div class="legal">
    <h2>Quem cuida dos seus dados</h2>
    <p>O controlador dos dados pessoais tratados neste site é o <b>FOYER.DIGITAL</b> (foyer.digital), portal de jornalismo cultural publicado por <b>Pedro Amaral Martin &amp; Cia Ltda</b> (nome fantasia Foyer Estúdio e Comunicação), CNPJ 31.153.535/0001-26, com sede em Santos (SP) e filial em São Paulo (SP). O encarregado pelo tratamento de dados pessoais (art. 41 da LGPD) é <b>Pedro Amaral Martin</b>. Para qualquer assunto sobre os seus dados, inclusive para exercer os direitos listados abaixo, use {_PRIV_CONTATO}.</p>

    <h2>O que coletamos, para quê e com que base legal</h2>

    <h3>Revista do FOYER (newsletter)</h3>
    <p>Quando você assina, guardamos o <b>nome</b>, o <b>e-mail</b> e as respostas da conversa de cadastro: <b>cidade</b>, <b>com que frequência vai a espetáculos</b>, <b>linguagens que interessam</b> e <b>tipos de conteúdo que prefere</b>. Usamos esses dados para enviar a revista, escolher o que entra nela e conhecer o público. Em números somados, sem identificar ninguém (por exemplo, a cidade mais citada pelos assinantes), essas respostas também aparecem na página <a href="anuncie.html">Anuncie no FOYER</a>.</p>
    <p><b>Base legal:</b> o seu consentimento (art. 7º, I, da LGPD), dado ao assinar. Todo e-mail traz no rodapé um link para cancelar na hora.</p>

    <h3>Avisos de matéria nova no navegador</h3>
    <p>Se você ativar os avisos, o navegador cria um endereço técnico de entrega, que guardamos para enviar os avisos. Esse endereço não traz nome nem e-mail.</p>
    <p><b>Base legal:</b> consentimento. Para parar, desative as notificações do FOYER nas configurações do navegador.</p>

    <h3>Pedido de anúncio</h3>
    <p>Quem pede um anúncio na página <a href="anuncie.html">Anuncie no FOYER</a> informa nome, e-mail, WhatsApp, Instagram (se quiser), <b>CPF ou CNPJ</b>, nome ou razão social para a cobrança, nome fantasia e inscrição municipal (empresas), <b>endereço completo</b>, a arte, o link do anúncio e uma mensagem. Usamos esses dados para responder ao pedido, fechar e cumprir o contrato e fazer a cobrança e os documentos fiscais. Ao digitar o CEP, o formulário consulta o serviço público ViaCEP para preencher o endereço; só o CEP é enviado a ele.</p>
    <p><b>Base legal:</b> procedimentos antes do contrato e execução do contrato (art. 7º, V) e, para os dados de cobrança, cumprimento de obrigação legal (art. 7º, II).</p>

    <h3>Métricas de leitura</h3>
    <p>Para saber o que é lido, o site registra em cada visita: a página e a matéria abertas, o tempo de leitura e quanto da página foi rolado, o site de onde você veio, o tipo de aparelho (celular, computador ou aplicativo), o idioma do navegador e um código de sessão que deixa de valer quando a aba é fechada. Nesses registros não entram nome, e-mail nem endereço IP. Quem é da equipe do FOYER não é contado.</p>
    <p><b>Base legal:</b> legítimo interesse (art. 7º, IX) em entender a audiência e melhorar o conteúdo. Se você escolher <b>Aceitar tudo</b> no aviso de cookies, o navegador também guarda um código aleatório que permite contar quem volta ao site. Sem essa escolha, esse código não é criado. A base legal dele é o consentimento.</p>

    <h3>Escolhas guardadas no seu navegador</h3>
    <p>A sua resposta ao aviso de cookies (<b>Aceitar tudo</b> ou <b>Só o essencial</b>, com a data), o tema claro ou escuro e outras preferências do site ficam guardadas no próprio navegador, para não perguntarmos de novo. Elas não são enviadas para nós. Para refazer a escolha de cookies, use o link no rodapé.</p>

    <h3>Publicidade do Google</h3>
    <p>O site exibe anúncios do Google AdSense, que sustentam a redação. O Google pode usar cookies e identificadores para mostrar e medir anúncios, inclusive com base em visitas anteriores a este e a outros sites. Se você escolher <b>Só o essencial</b>, os anúncios passam a ser pedidos sem personalização. Você também pode ajustar isso nas <a href="https://adssettings.google.com" target="_blank" rel="noopener">configurações de anúncios do Google</a>. O Google trata esses dados conforme a <a href="https://policies.google.com/technologies/partner-sites?hl=pt-BR" target="_blank" rel="noopener">política dele para sites parceiros</a>. A revista enviada por e-mail não traz anúncios do Google.</p>
    <p><b>Base legal:</b> legítimo interesse na exibição de anúncios, com a personalização recusável a qualquer momento em <b>Só o essencial</b>.</p>

    <h2>Serviços que tratam dados para o FOYER</h2>
    <p>Não vendemos dados pessoais. Para o site funcionar, alguns serviços recebem dados em nosso nome ou exibem conteúdo dentro das páginas:</p>
    <ul>
      <li><b>Supabase</b>: banco de dados onde ficam a lista da revista, as inscrições de avisos, as métricas de leitura e os pedidos de anúncio.</li>
      <li><b>Brevo</b>: entrega a revista por e-mail e, para isso, recebe o nome e o e-mail de quem assina.</li>
      <li><b>GitHub Pages</b>: hospeda o site e, como todo servidor, registra dados técnicos de acesso, como o endereço IP.</li>
      <li><b>Google AdSense</b>: exibe os anúncios, como descrito acima.</li>
      <li><b>Serviço de notificações do seu navegador</b> (do Google, da Mozilla ou da Apple, conforme o navegador): entrega os avisos de matéria nova.</li>
      <li><b>ViaCEP</b>: preenche o endereço a partir do CEP no pedido de anúncio.</li>
      <li><b>YouTube, Spotify e X (Twitter)</b>: vídeos, áudios e posts embutidos em algumas páginas. Nas matérias novas, o YouTube é carregado no modo de privacidade reforçada (youtube-nocookie.com); nas matérias mais antigas do acervo, o vídeo vem do endereço comum do YouTube. Esses serviços seguem as próprias políticas de privacidade.</li>
    </ul>

    <h2>Dados fora do Brasil</h2>
    <p>Alguns desses serviços guardam ou processam dados em servidores fora do Brasil, por exemplo nos Estados Unidos e na União Europeia. Essa transferência acontece para que o serviço funcione, nos termos do art. 33 da LGPD.</p>

    <h2>Por quanto tempo guardamos</h2>
    <ul>
      <li><b>Revista:</b> enquanto a assinatura estiver ativa. Ao cancelar pelo link do e-mail, os envios param na hora. Se quiser que o cadastro seja apagado de vez, peça pelo contato abaixo.</li>
      <li><b>Avisos no navegador:</b> enquanto os avisos estiverem ativos, ou até você pedir a exclusão.</li>
      <li><b>Pedidos de anúncio:</b> enquanto durar a relação comercial e, depois, pelo prazo que a lei fiscal e contábil exigir.</li>
      <li><b>Métricas de leitura:</b> enquanto servirem aos relatórios de audiência da redação. Elas não trazem nome nem e-mail.</li>
      <li><b>Escolhas no navegador:</b> até você apagar os dados do site no próprio navegador.</li>
    </ul>

    <h2>Seus direitos</h2>
    <p>Pelo art. 18 da Lei nº 13.709/2018 (LGPD), você pode pedir a qualquer momento:</p>
    <ul>
      <li>confirmação de que tratamos dados seus e acesso a eles;</li>
      <li>correção de dados incompletos, errados ou desatualizados;</li>
      <li>anonimização, bloqueio ou eliminação de dados desnecessários, excessivos ou tratados fora do que a lei permite;</li>
      <li>portabilidade dos seus dados para outro fornecedor;</li>
      <li>eliminação dos dados tratados com o seu consentimento;</li>
      <li>informação sobre com quem compartilhamos os seus dados;</li>
      <li>informação sobre a possibilidade de não dar o consentimento e o que acontece se você não der;</li>
      <li>revogação do consentimento.</li>
    </ul>
    <p>Você também pode se opor a um tratamento feito com base no legítimo interesse.</p>
    <p><b>Como pedir:</b> escreva para {_PRIV_MAIL} (ou use a página de <a href="contato.html">contato</a>), dizendo o que deseja e, se for sobre a revista, o e-mail usado no cadastro. Respondemos o quanto antes. Se não ficar satisfeito com a resposta, você pode reclamar à Autoridade Nacional de Proteção de Dados (ANPD), pelo site <a href="https://www.gov.br/anpd" target="_blank" rel="noopener">gov.br/anpd</a>.</p>

    <h2>Mudanças nesta política</h2>
    <p>Quando esta política mudar, a data no topo da página muda junto.</p>
  </div>
</main>
'''

# ---------------------------------------------------------------- MATÉRIAS REAIS (importadas do Wix)
import json as _json, re as _re
from datetime import datetime, timezone

MATERIAS = _json.load(open(os.path.join(ROOT, 'import/materias.json')))

# ---- matérias criadas na Coxia (publica as que chegaram na hora marcada)
_MESES_PT = ['janeiro','fevereiro','março','abril','maio','junho','julho',
             'agosto','setembro','outubro','novembro','dezembro']

def _credito_padrao(c):
    """'Divulgação', 'foto divulgação', 'Imagem: de Divulgação' viram um só texto;
    crédito com fonte depois da barra ('Foto: Divulgação/Sony') fica como está."""
    c = (c or '').strip()
    return 'Foto: Divulgação' if _re.match(r'^(foto|imagem)?\s*:?\s*(de\s+)?divulga[çc][ãa]o\.?\s*$', c, _re.I) else c

_SLUGS_ENC = None
def _slugs_enc():
    """Os verbetes que existem de verdade (import/enciclopedia.json menos os
    excluídos): um link [Nome](pessoa-x.html) para quem não tem verbete sai
    sem link, em vez de levar a um 404 (vistoria de 06/10/2026: 17 links)."""
    global _SLUGS_ENC
    if _SLUGS_ENC is None:
        try:
            _e = _json.load(open(os.path.join(ROOT, 'import/enciclopedia.json')))
            _SLUGS_ENC = set((_e.get('pessoas') or {}).keys())
        except Exception:
            _SLUGS_ENC = set()
        # a Coxia grava {"slugs": [...]} (auditoria de 12/10/2026: set() de um
        # dict pegava só a chave "slugs" e nenhum excluído saía); lista pura
        # também vale, para o formato antigo
        _SLUGS_ENC -= _excluidos_enc()
    return _SLUGS_ENC

def _excluidos_enc():
    try:
        _exc = _json.load(open(os.path.join(ROOT, 'import/enciclopedia-excluidos.json'))) or []
        return set((_exc.get('slugs') or []) if isinstance(_exc, dict) else _exc)
    except Exception:
        return set()

def _link_interno(m):
    txt, alvo = m.group(1), m.group(2)
    if alvo.startswith('pessoa-') and alvo[7:-5] not in _slugs_enc():
        return txt
    return f'<a href="{alvo}">{txt}</a>'

def _md_blocos(txt):
    """Os blocos do texto (separados por linha em branco). Intertítulo (#, ##,
    ###), linha de botão, foto ou vídeo e trecho de citação (>) colados ao
    texto sem linha em branco viram blocos próprios (auditoria de 10/10/2026:
    um '## ' sem linha em branco engolia o bloco inteiro num h2, com a ficha
    técnica, a citação e o botão dentro). A galeria segue com suas linhas."""
    out = []
    for bloco in _re.split(r'\n\s*\n', txt.strip()):
        b = bloco.strip()
        if not b or b.startswith('galeria:'):
            out.append(b)
            continue
        atual, tipo = [], ''
        for ln in b.split('\n'):
            s = ln.strip()
            if _re.match(r'#{1,6}(?:\s|$)|(?:botao|img|video|spotify):', s):
                if atual:
                    out.append('\n'.join(atual).strip())
                out.append(s)
                atual, tipo = [], ''
                continue
            t = 'q' if s.startswith(('> ', '&gt; ')) else 't'
            if atual and t != tipo:
                out.append('\n'.join(atual).strip())
                atual = []
            atual.append(ln)
            tipo = t
        if atual:
            out.append('\n'.join(atual).strip())
    return out

def md_lite(txt, titulo=''):
    """Formato simples da Coxia -> HTML: parágrafos, ## intertítulo,
    > citação, **negrito**, *itálico*, [texto](url), img:URL | legenda.
    'titulo': o título da matéria; um intertítulo igual a ele é descartado."""
    import html as _h
    def _mesmo(a):
        return _re.sub(r'\W+', ' ', a.replace('*', '')).strip().lower()
    out = []
    for bloco in _md_blocos(txt):
        b = bloco.strip()
        if not b:
            continue
        if b.startswith('img:'):
            # img:endereço | legenda | crédito — legenda e crédito opcionais.
            # O crédito ganhou casa própria em 05/08/2026: foto de jornal leva
            # os dois, e antes o crédito ia espremido dentro da legenda.
            partes = [x.strip() for x in b[4:].strip().split('|')]
            url = partes[0] if partes else ''
            cap = partes[1] if len(partes) > 1 else ''
            cred = _credito_padrao(partes[2] if len(partes) > 2 else '')
            dentro = _h.escape(cap)
            if cred:
                dentro += f' <span class="fig-cred">{_h.escape(cred)}</span>'
            capt = f'<figcaption>{dentro}</figcaption>' if (cap or cred) else ''
            out.append(f'<figure class="art-img"><img src="{_h.escape(url)}" alt="{_h.escape(cap)}" loading="lazy">{capt}</figure>')
            continue
        _mh = _re.match(r'(#{1,6})(?:\s+(.*))?$', b)
        if _mh:
            # '#' e '###' também são intertítulo (saíam crus); intertítulo vazio
            # ou repetindo o título da matéria some (auditoria de 10/10/2026)
            _tt = (_mh.group(2) or '').strip().rstrip('#').strip()
            if _tt and not (titulo and _mesmo(_tt) == _mesmo(titulo)):
                out.append(f'<h2>{_h.escape(_tt)}</h2>')
            continue
        if b.startswith('video:'):
            _u = b[6:].strip()
            _m = _re.search(r'(?:youtu\.be/|v=|shorts/|embed/)([A-Za-z0-9_-]{6,20})', _u)
            if _m:
                out.append(f'<div class="art-video"><iframe src="https://www.youtube-nocookie.com/embed/{_m.group(1)}" title="Vídeo" loading="lazy" allowfullscreen frameborder="0"></iframe></div>')
            continue
        # Post do X (Twitter) embutido (15/10/2026, pedido do Pedro): o link
        # sozinho num parágrafo, ou com 'post:' na frente, vira o post do X na
        # matéria. Sem o script do X (bloqueador, rede lenta), fica a citação
        # com o link, que continua legível.
        _mx = _re.match(r'^(?:post:|tweet:)?\s*(https?://(?:www\.|mobile\.)?(?:x|twitter)\.com/([A-Za-z0-9_]{1,15})/status/(\d{5,25}))\S*$', b)
        if _mx:
            _tu = f'https://twitter.com/{_mx.group(2)}/status/{_mx.group(3)}'
            out.append(f'<div class="art-post"><blockquote class="twitter-tweet" data-lang="pt" data-dnt="true">'
                       f'<p>Post de @{_h.escape(_mx.group(2))} no X</p>'
                       f'<a href="{_h.escape(_tu)}">Ver o post no X</a></blockquote>'
                       f'<script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script></div>')
            continue
        if b.startswith('spotify:'):
            _u = b[8:].strip().split('?')[0]
            _u = _u.replace('open.spotify.com/intl-pt/', 'open.spotify.com/').replace('open.spotify.com/', 'open.spotify.com/embed/')
            if 'open.spotify.com/embed/' in _u:
                out.append(f'<div class="art-spotify"><iframe src="{_h.escape(_u)}" title="Spotify" loading="lazy" frameborder="0" allow="encrypted-media"></iframe></div>')
            continue
        if b.startswith('galeria:'):
            # Duas grafias (05/08/2026, pedido do Pedro: legenda e crédito POR FOTO):
            #   antiga, uma linha:  galeria:a.jpg | b.jpg | c.jpg   (sem legendas)
            #   nova, uma foto por linha:
            #     galeria:
            #     a.jpg | legenda | crédito
            #     b.jpg | legenda
            _linhas = b.split('\n')
            _r0 = _linhas[0][8:].strip()
            _itens = []

            def _g_item(s):
                _ps = [x.strip() for x in s.split('|')]
                return (_ps[0] if _ps else '',
                        _ps[1] if len(_ps) > 1 else '',
                        _ps[2] if len(_ps) > 2 else '')
            if _r0:
                _ps0 = [x.strip() for x in _r0.split('|') if x.strip()]
                _so_caminhos = len(_ps0) > 1 and all(
                    _re.search(r'\.(jpe?g|png|webp|gif)(\?.*)?$', p, _re.I)
                    or p.startswith(('assets/', 'http'))
                    for p in _ps0)
                if _so_caminhos:
                    _itens += [(p, '', '') for p in _ps0]
                else:
                    _itens.append(_g_item(_r0))
            for _ln in _linhas[1:]:
                _ln = _ln.strip()
                if _ln:
                    _itens.append(_g_item(_ln))
            _cells = []
            for _u, _cap, _cred in _itens:
                _cred = _credito_padrao(_cred)
                _dentro = _h.escape(_cap)
                if _cred:
                    _dentro += f' <span class="fig-cred">{_h.escape(_cred)}</span>'
                _capt = f'<figcaption>{_dentro}</figcaption>' if (_cap or _cred) else ''
                _cells.append(f'<figure><img src="{_h.escape(_u)}" alt="{_h.escape(_cap)}" loading="lazy">{_capt}</figure>')
            out.append(f'<div class="art-galeria">{"".join(_cells)}</div>')
            continue
        if b.startswith('botao:'):
            _rot, _, _url = b[6:].partition('|')
            # 12/10/2026 (auditoria, achado 85): o botão aceitava qualquer
            # endereço, até javascript:. Agora só http(s) ou caminho do próprio
            # site (sem esquema e sem //). Espaço e caractere de controle no
            # meio também barram, porque o navegador apaga a tabulação e "java" +
            # tabulação + "script:" viraria javascript:. Barra invertida também,
            # porque o navegador a lê como barra. Endereço recusado: o botão não sai.
            _url = _url.strip()
            if not (_re.match(r'https?://[^\s\x00-\x1f\x7f]+$', _url, _re.I)
                    or _re.match(r'(?![a-zA-Z][a-zA-Z0-9+.-]*:)(?!//)[^\s\x00-\x1f\x7f\\]+$', _url)):
                _url = ''
            if _url:
                out.append(f'<p class="art-cta"><a href="{_h.escape(_url.strip())}" target="_blank" rel="noopener">{_h.escape(_rot.strip())}</a></p>')
            continue
        if b.strip('* ') == '' and '*' in b:
            out.append('<div class="art-div" aria-hidden="true">✦ ✦ ✦</div>')
            continue
        e = _h.escape(b)
        # (?s) + \s*: o negrito pode atravessar a quebra de linha. O Pedro
        # marcou "**frase" numa linha e fechou "**" na seguinte (05/08/2026) e
        # os asteriscos saíram crus na página. A folga engole a quebra.
        e = _re.sub(r'(?s)\*\*\s*(.+?)\s*\*\*', r'<strong>\1</strong>', e)
        e = _re.sub(r'\*(.+?)\*', r'<em>\1</em>', e)
        e = _re.sub(r'\[(.+?)\]\((https?://[^)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', e)
        e = _re.sub(r'\[(.+?)\]\(((?:post-|pessoa-|cat-)[a-z0-9-]+\.html)\)', _link_interno, e)
        e = e.replace('\\&quot;', '&quot;')  # aspas escapadas com barra no texto da Coxia saíam com a barra
        e = e.replace('\n', '<br>')
        if b.startswith('&gt; ') or b.startswith('> '):
            # citação de várias linhas: o '>' de cada linha sai (não só o da primeira)
            e = _re.sub(r'(^|<br>)(&gt;|>)\s*', r'\1', e)
            out.append(f'<blockquote class="pull">{e}</blockquote>')
        else:
            out.append(f'<p>{e}</p>')
    return '\n'.join(out)

_novas_dir = os.path.join(ROOT, 'import/novas')
_agendadas = 0
if os.path.isdir(_novas_dir):
    _agora = datetime.now(timezone.utc).isoformat()
    os.makedirs(os.path.join(ROOT, 'import/corpo'), exist_ok=True)
    _novas = []
    for _f in sorted(os.listdir(_novas_dir)):
        if not _f.endswith('.json'):
            continue
        try:
            _n = _json.load(open(os.path.join(_novas_dir, _f)))
        except Exception:
            continue
        _pub = _n.get('publishAt') or ''
        if _pub and _pub > _agora:
            _agendadas += 1
            continue
        _slug = _n['slug']
        _corpo_md = _n.get('corpo', '')
        # linha fina (08/10/2026): quando existe, é ela a descrição para o Google,
        # o WhatsApp, o feed e os cartões; sem ela, o começo do texto, como antes
        _lf = _re.sub(r'\s+', ' ', (_n.get('linhaFina') or '').replace('*', '')).strip()
        if not _lf:
            # 12/10/2026 (auditoria): 6 em cada 10 matérias da Coxia abrem o
            # texto com a linha fina escrita como 1º parágrafo todo em negrito
            # (o campo próprio nasceu em 08/10). Na página ela saía como
            # parágrafo comum, e a matéria ficava sem linha fina sob o título.
            # Quando o 1º parágrafo é inteiro em negrito e curto, ele sobe para
            # linha fina e sai do corpo (não aparece duas vezes). Só na
            # montagem: o arquivo da matéria em import/novas fica como está.
            _blocos_lf = _re.split(r'(\n\s*\n)', _corpo_md.strip())
            _k = 0
            while _k < len(_blocos_lf) and (not _blocos_lf[_k].strip()
                                             or _re.fullmatch(r'\s*#{1,6}\s*', _blocos_lf[_k])):
                _k += 1
            if _k < len(_blocos_lf):
                _mlf = _re.fullmatch(r'\s*\*\*\s*(.+?)\s*\*\*\s*', _blocos_lf[_k], _re.S)
                _cand = _re.sub(r'\s+', ' ', _mlf.group(1)).strip() if _mlf else ''
                if _cand and '**' not in _cand and 40 <= len(_cand) <= 320:
                    _lf = _cand
                    _corpo_md = ''.join(_blocos_lf[_k + 1:]).strip()
        _corpo = md_lite(_corpo_md, _n.get('title', ''))
        open(os.path.join(ROOT, 'import/corpo', _slug + '.html'), 'w').write(_corpo)
        _txt = _re.sub(r'<[^>]+>', '', _corpo)
        # sem linha fina, o começo do texto cortado em palavra inteira com "…"
        # (12/10/2026: o corte fixo em 230 letras deixava "…uma criança que d"
        # na linha fina da manchete da capa)
        _t230 = _re.sub(r'\s+', ' ', _txt).strip()
        if len(_t230) > 230:
            # o texto ainda tem as entidades do HTML (&quot;): o corte não pode
            # deixar uma pela metade
            _t230 = _re.sub(r'&[#a-zA-Z0-9]*$', '', _t230[:230].rsplit(' ', 1)[0]).rstrip(' ,;:') + '…'
        _desc = _lf or (_t230 or _n.get('title',''))
        _iso = (_pub or _agora)[:10]
        # horário de publicação em Brasília (as antigas do Wix não têm hora registrada)
        _hora = ''
        try:
            from zoneinfo import ZoneInfo as _ZI
            _dtp = datetime.fromisoformat((_pub or _agora).replace('Z', '+00:00'))
            _dtb = _dtp.astimezone(_ZI('America/Sao_Paulo'))
            _hora = f'{_dtb.hour}h{_dtb.minute:02d}'
            _iso_full = _dtb.isoformat(timespec='seconds')
            # o DIA também é o de Brasília (auditoria de 10/10/2026): cortado do
            # texto em UTC, a matéria publicada entre 21h e 23h59 saía com a data
            # do dia seguinte na assinatura, nos cartões e no sitemap
            _iso = _dtb.strftime('%Y-%m-%d')
        except Exception:
            _iso_full = ''
        _y, _mo, _dd = _iso.split('-')
        _novas.append({
            # *asteriscos* no título marcam o trecho que vai em itálico vinho
            # na capa tipográfica (coluna sem foto); fora dela o título é limpo
            'title': _n['title'].replace('*', ''), 'slug': _slug, 'desc': _desc, 'linhaFina': _lf,
            'titleMarcado': _n['title'] if '*' in _n['title'] else '',
            'cat': _n.get('cat', 'Notícia'), 'author': _n.get('author', 'Redação Foyer'),
            'date': f'{int(_dd)} de {_MESES_PT[int(_mo)-1]} de {_y}',
            'hora': _hora, 'isoFull': _iso_full,
            'short': f'{_dd}.{_mo}', 'iso': _iso,
            'img': _n.get('img', ''), 'credito': _n.get('imgCredito', ''),
            'legenda': _n.get('imgLegenda', ''),
            'atualizado': _n.get('atualizadoEm', ''),
            'correcao': _n.get('correcao') or None,
            'evento': _n.get('evento') or None,
            'cats': [c for c in (_n.get('cats') or []) if c][:3],
            'url': '', 'min': max(1, len(_txt)//1100),
            'secao': _n.get('secao', ''), 'tipo': _n.get('tipo', ''),
            'coluna': _n.get('coluna', ''), 'autorFuncao': _n.get('autorFuncao', ''),
            # as fontes apuradas na Coxia (12/10/2026): saem no fim da matéria
            'fontes': [f for f in (_n.get('fontes') or []) if isinstance(f, str)][:20],
        })
    if _novas:
        _slugs_novos = {x['slug'] for x in _novas}
        MATERIAS = [_m for _m in MATERIAS if _m['slug'] not in _slugs_novos]
        # no mesmo dia, a ordem é a da hora de publicação (isoFull); antes era a
        # ordem alfabética dos arquivos, e uma matéria da manhã podia ficar na
        # frente de uma da tarde (visto em 05/10/2026, com a coluna do Pedro)
        MATERIAS = sorted(_novas + MATERIAS, key=lambda x: (x.get('iso',''), x.get('isoFull','')), reverse=True)
        print(f'• {len(_novas)} matéria(s) da Coxia no ar · {_agendadas} agendada(s) aguardando')
    elif _agendadas:
        print(f'• {_agendadas} matéria(s) agendada(s) aguardando a hora')

# ---- OPINIÃO: seção própria (pedido do Pedro, 01/10/2026). Os textos de
# opinião continuam na lista geral (capa, página de autor, busca, feeds),
# mas saem de Notícias e das páginas de editoria. O tipo (coluna, artigo,
# editorial) define o formato; a etiqueta de assunto segue no campo cat.
try:
    _OPINIAO = _json.load(open(os.path.join(ROOT, 'import/opiniao.json')))
except Exception:
    _OPINIAO = {'colunistas': []}
COLUNISTAS = {c['nome']: c for c in _OPINIAO.get('colunistas', []) if c.get('nome')}
_TIPO_ROTULO = {'coluna': 'Coluna', 'artigo': 'Artigo', 'editorial': 'Editorial'}
def _eh_opiniao(p):
    return p.get('secao') == 'opiniao'
def _tipo_rotulo(p):
    return _TIPO_ROTULO.get(p.get('tipo'), 'Opinião')
def _selo_opiniao(p):
    """'Coluna · Nome da coluna', 'Artigo' ou 'Editorial'."""
    if p.get('tipo') == 'coluna' and p.get('coluna'):
        return 'Coluna · ' + p['coluna']
    return _tipo_rotulo(p)
def _funcao_autor(p):
    c = COLUNISTAS.get((p.get('author') or '').strip())
    return (p.get('autorFuncao') or (c or {}).get('funcao') or '').strip()
NOTICIAS = [p for p in MATERIAS if not _eh_opiniao(p)]
OPINIAO = [p for p in MATERIAS if _eh_opiniao(p)]

# crédito real da capa nos CARTÕES: extrai a legenda do fotógrafo do corpo
# (mesma fonte que a página da matéria usa) para valorizar o nome, não "Divulgação"
_n_creds = 0
for _p in MATERIAS:
    if _p.get('credito') or not _p.get('img'):
        continue
    _cf = os.path.join(ROOT, 'import/corpo', _p['slug'] + '.html')
    if not os.path.exists(_cf):
        continue
    _mc = _re.search(r'<figure class="art-img"><img src="' + _re.escape(_p['img']) +
                     r'"[^>]*>(?:<figcaption>(.*?)</figcaption>)?</figure>',
                     open(_cf).read(), _re.S)
    if _mc and _mc.group(1):
        # a legenda vem do HTML do corpo, com '&amp;' e cia.: volta a texto
        # puro, porque safe() escapa na saída (12/10/2026, achado 83)
        _capc = _html.unescape(_re.sub(r'<[^>]+>', '', _mc.group(1))).strip()
        if _capc:
            _p['credito'] = _capc
            _n_creds += 1
if _n_creds:
    print(f'• crédito de fotógrafo herdado do corpo em {_n_creds} capas de cartão')

# ---- vídeos do YouTube dentro das matérias (12/10/2026, auditoria)
# _VIDEOS_MAT: os vídeos embutidos em cada matéria, na ordem do texto.
# _MAT_DO_VIDEO: a matéria do site de cada vídeo (a mais recente), para os
# cartões de Programas, Crítica e Entrevistas levarem para o site, e não
# só para o YouTube.
_YT_EMBED = _re.compile(r'youtube(?:-nocookie)?\.com/embed/([A-Za-z0-9_-]{6,20})')
_VIDEOS_MAT, _MAT_DO_VIDEO = {}, {}
for _p in MATERIAS:
    try:
        with open(os.path.join(ROOT, 'import/corpo', _p['slug'] + '.html')) as _fv:
            _ids = list(dict.fromkeys(_YT_EMBED.findall(_fv.read())))
    except OSError:
        continue
    if _ids:
        _VIDEOS_MAT[_p['slug']] = _ids
        for _iv in _ids:
            _MAT_DO_VIDEO.setdefault(_iv, _p['slug'])

def _yt_indisponiveis(ids):
    """Vídeos que deixaram de ser públicos ou embutíveis. O oEmbed do YouTube
    responde 401/403/404 para vídeo privado, removido ou com incorporação
    desligada; nesses casos a matéria mostra um aviso no lugar do player
    quebrado (um vídeo de 2023 virou privado e a página exibia "This video
    is private"). A resposta fica guardada em assets/thumbs/ (cache do
    GitHub Actions): vídeo bom é conferido de novo a cada 7 dias, vídeo fora
    do ar a cada dia. Sem rede, nada muda: vale o que estava guardado."""
    import time as _time, urllib.request as _ur, urllib.error as _ue
    from concurrent.futures import ThreadPoolExecutor as _TPE
    arq = os.path.join(ROOT, 'assets/thumbs/yt-oembed.json')
    try:
        cache = _json.load(open(arq))
    except Exception:
        cache = {}
    agora = _time.time()
    def _vencido(i):
        c = cache.get(i)
        return not c or agora - c.get('t', 0) > (7 * 86400 if c.get('ok') else 86400)
    falta = [i for i in ids if _vencido(i)][:400]
    if falta and not os.environ.get('FOYER_SEM_REDE'):
        def _checa(i):
            u = ('https://www.youtube.com/oembed?format=json&url='
                 + _uq.quote('https://www.youtube.com/watch?v=' + i, safe=''))
            try:
                _ur.urlopen(_ur.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=6).read(200)
                return i, True
            except _ue.HTTPError as e:
                return i, (False if e.code in (401, 403, 404) else None)
            except Exception:
                return i, None
        with _TPE(8) as _ex:
            for i, ok in _ex.map(_checa, falta):
                if ok is not None:
                    cache[i] = {'ok': ok, 't': agora}
        try:
            os.makedirs(os.path.dirname(arq), exist_ok=True)
            _json.dump(cache, open(arq, 'w'))
        except Exception:
            pass
    return {i for i in ids if (cache.get(i) or {}).get('ok') is False}

_YT_FORA = _yt_indisponiveis(sorted({i for v in _VIDEOS_MAT.values() for i in v}))
if _YT_FORA:
    print(f'• {len(_YT_FORA)} vídeo(s) do YouTube fora do ar nas matérias: ' + ', '.join(sorted(_YT_FORA)))

# Miniatura grande do vídeo (14/10/2026). A hqdefault (480x360) tem faixas
# pretas e fica abaixo dos 1200 px que o Discover pede para destacar imagem;
# para o VideoObject, a prévia de link e a capa das matérias de vídeo sem foto
# vale a maxresdefault (1280x720), que só existe quando o vídeo subiu em HD.
# Conferimos por HEAD, uma vez por vídeo, qual a maior que existe
# (maxresdefault, senão hq720, senão hqdefault, que todo vídeo tem) e guardamos
# em assets/thumbs/yt-maxres.json, como o yt-oembed.json: a resposta boa não
# vence; a que caiu numa menor é conferida de novo a cada 7 dias, porque o
# YouTube pode gerar a grande depois. Sem rede, vale o que estava guardado;
# sem nada guardado, a hqdefault. Os CARTÕES dos programas seguem com a
# miniatura pequena (_yt_img), que foi escolhida por desempenho.
def _yt_miniaturas_grandes(ids):
    import time as _time, urllib.request as _ur, urllib.error as _ue
    from concurrent.futures import ThreadPoolExecutor as _TPE
    arq = os.path.join(ROOT, 'assets/thumbs/yt-maxres.json')
    try:
        cache = _json.load(open(arq))
    except Exception:
        cache = {}
    agora = _time.time()
    def _vencido(i):
        c = cache.get(i)
        return not c or (c.get('n') != 'maxresdefault' and agora - c.get('t', 0) > 7 * 86400)
    falta = [i for i in ids if _vencido(i)][:400]
    if falta and not os.environ.get('FOYER_SEM_REDE'):
        def _checa(i):
            for n in ('maxresdefault', 'hq720'):
                try:
                    _ur.urlopen(_ur.Request(f'https://i.ytimg.com/vi/{i}/{n}.jpg', method='HEAD',
                                            headers={'User-Agent': 'Mozilla/5.0'}), timeout=6)
                    return i, n
                except _ue.HTTPError as e:
                    if e.code not in (404, 403):
                        return i, None
                except Exception:
                    return i, None
            return i, 'hqdefault'
        with _TPE(8) as _ex:
            for i, n in _ex.map(_checa, falta):
                if n:
                    cache[i] = {'n': n, 't': agora}
        try:
            os.makedirs(os.path.dirname(arq), exist_ok=True)
            _json.dump(cache, open(arq, 'w'))
        except Exception:
            pass
    return {i: (cache.get(i) or {}).get('n') or 'hqdefault' for i in ids}

_YT_GRANDE = _yt_miniaturas_grandes(sorted({v[0] for v in _VIDEOS_MAT.values() if v and v[0] not in _YT_FORA}))

def _yt_capa(vid):
    """Endereço da maior miniatura conhecida do vídeo (JPG, 16:9 na maxresdefault e na hq720)."""
    return f'https://i.ytimg.com/vi/{vid}/{_YT_GRANDE.get(vid, "hqdefault")}.jpg'

# Matéria de vídeo sem foto de capa (as do "Teatro a Sangue Frio" vinham com
# <img src=""> e prévia de link genérica): a miniatura do vídeo vira a capa do
# cartão e a imagem da prévia. Na página da matéria ela não aparece em cima,
# porque o próprio player já abre o texto. O crédito fica vazio.
# 14/10/2026: a miniatura é a grande (_yt_capa), não mais a hqdefault.
for _p in MATERIAS:
    if _p.get('img'):
        continue
    _vs = [i for i in _VIDEOS_MAT.get(_p['slug'], []) if i not in _YT_FORA]
    if _vs and _p.get('secao') != 'opiniao':
        _p['img'] = _yt_capa(_vs[0])
        _p['imgDoVideo'] = True

_MES_N = {'Jan':'01','Feb':'02','Mar':'03','Apr':'04','May':'05','Jun':'06',
          'Jul':'07','Aug':'08','Sep':'09','Oct':'10','Nov':'11','Dec':'12'}

def _dia_brasilia(iso):
    """'AAAA-MM-DD' de Brasília para um carimbo com hora (com fuso ou em UTC);
    data sem hora volta como veio (auditoria de 10/10/2026: cortar o texto em
    UTC adiantava um dia o que foi feito entre 21h e 23h59)."""
    iso = str(iso or '')
    if len(iso) <= 10:
        return iso
    try:
        from zoneinfo import ZoneInfo as _ZId
        d = datetime.fromisoformat(iso.replace('Z', '+00:00'))
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(_ZId('America/Sao_Paulo')).strftime('%Y-%m-%d')
    except Exception:
        return iso[:10]

_ANO_ATUAL = _dia_brasilia(datetime.now(timezone.utc).isoformat())[:4]

def short_date(p):
    """Data curta dos cartões e listas. 'DD.MM' no ano corrente; 'DD.MM.AA' nos
    outros anos (vistoria de 06/10/2026: uma matéria de 2023 e uma de 2025
    saíam iguais, lado a lado). Vai em <time> para o Google e leitores de tela."""
    iso = (p.get('iso') or '')[:10]
    if len(iso) == 10 and iso[4] == '-':
        y, m, d = iso.split('-')
        txt = f'{d}.{m}' if y == _ANO_ATUAL else f'{d}.{m}.{y[2:]}'
        return f'<time datetime="{iso}">{txt}</time>'
    return p.get('short', '')

def _desc_reserva(p):
    """Matéria sem descrição (as de vídeo do Wix saíam com description vazia,
    auditoria de 10/10/2026): o começo do texto do corpo; se o corpo só tem o
    vídeo, uma frase com o título e quem assina. O JSON da matéria fica igual."""
    corpo = ''
    try:
        corpo = open(os.path.join(ROOT, 'import/corpo', p.get('slug', '') + '.html')).read()
    except Exception:
        pass
    t = _re.sub(r'\s+', ' ', _html.unescape(_re.sub(r'<[^>]+>', ' ', corpo))).strip()
    if t:
        return t
    tit = _re.sub(r'\s+', ' ', p.get('title') or '').strip()
    if not tit:
        return ''
    if tit[-1] not in '.!?…':
        tit += '.'
    quem = (p.get('author') or '').strip()
    quem = '' if (not quem or 'reda' in quem.lower()) else ' de ' + quem
    return f"{tit} {'Vídeo' if 'art-video' in corpo else 'Matéria'}{quem} no FOYER."

def _desc_saida(p, n=200):
    """A description que vai para o Google, o WhatsApp e o feed: sem entidade
    HTML visível (&quot;), cortada no fim de frase ou, se não der, em palavra
    inteira com reticências. Nunca no meio da palavra (vistoria de 06/10/2026)."""
    t = _re.sub(r'\s+', ' ', _html.unescape(p.get('desc') or '')).strip() or _desc_reserva(p)
    if len(t) <= n:
        return t
    corte = t[:n]
    fim = max(corte.rfind('. '), corte.rfind('! '), corte.rfind('? '))
    if fim >= 100:
        return corte[:fim + 1]
    return corte.rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def _corta(t, n):
    """Corta em palavra inteira com reticências, e só quando precisa: uma
    linha fina curta e completa não ganha "…" no fim."""
    t = (t or '').strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def _dek_html(p):
    """A linha fina da matéria: abaixo do título, acima da assinatura."""
    lf = p.get('linhaFina')
    return f'\n    <p class="dek">{_html.escape(lf, quote=False)}</p>' if lf else ''


def safe(t):
    # 12/10/2026 (auditoria, achado 83): além de trocar a aspa reta pela
    # tipográfica (para caber em atributo), escapa & < >. Um título como
    # "A <Gaivota>" sumia da página, lido como tag. Os dados de import/ não
    # trazem entidade nem tag pronta (conferido), então não escapa duas vezes.
    return _html.escape(t.replace('"', '”'), quote=False)

def _e(t):
    """Texto de matéria (título, assinatura, editoria) indo para o HTML.
    Mesmo motivo de safe(), para os pontos que interpolavam o dado cru
    (auditoria de 12/10/2026, achado 83)."""
    return _html.escape(str(t if t is not None else ''), quote=True)


# assinaturas com página própria (a definição completa fica em AUTORES, mais abaixo)
_AUTOR_PAGINA = {
    'Pedro Amaral': 'autor-pedro-amaral.html',
    'Isabel Branquinha': 'autor-isabel-branquinha.html',
    'Redação Foyer': 'autor-redacao-foyer.html',
}

def _tempo_de_leitura(p):
    """Quatro matérias do acervo são só um vídeo — nenhum texto para cronometrar,
    e a linha da assinatura dizia '0 min de leitura', que soa a página com
    defeito. Nelas, o selo passa a anunciar o que a matéria de fato é."""
    try:
        m = int(p.get('min') or 0)
    except (TypeError, ValueError):
        m = 0
    if m >= 1:
        return f'{m} min de leitura'
    try:
        with open(os.path.join(ROOT, 'import/corpo', p['slug'] + '.html')) as _f:
            corpo = _f.read()
    except Exception:
        corpo = ''
    if 'art-video' in corpo or '<iframe' in corpo:
        return 'em vídeo'
    return '1 min de leitura'


def _byline_link(nome):
    """Nome de quem assina, com link para a página da assinatura quando existir.
    Assinatura dupla ("Pedro Amaral e Isabel Branquinha") linka as duas páginas."""
    n = (nome or 'Redação Foyer').strip()
    if n.lower() in ('redação', 'redacao'):
        n = 'Redação Foyer'
    alvo = _pagina_de_quem_assina(n)
    if alvo:
        return f'<a href="{alvo}" rel="author"><b>{_e(n)}</b></a>'
    partes = [p.strip() for p in n.split(' e ')]
    if len(partes) > 1 and all(_pagina_de_quem_assina(p) for p in partes):
        return ' e '.join(f'<a href="{_pagina_de_quem_assina(p)}" rel="author"><b>{_e(p)}</b></a>' for p in partes)
    return f'<b>{_e(n)}</b>'

def _pagina_de_quem_assina(nome):
    """Página da assinatura: a de autor, quando existe; senão o verbete da
    enciclopédia, se a pessoa está lá (Pedro Cantelli, Gerson Steves…)."""
    alvo = _AUTOR_PAGINA.get(nome)
    if alvo:
        return alvo
    sp = (globals().get('_NOME2SLUG') or {}).get(nome)
    return f'pessoa-{sp}.html' if sp else ''

def _redes_casa(nome):
    """Redes de uma pessoa gravadas numa fonte da casa (14/10/2026): hoje só
    o campo redes do verbete, editado na aba Enciclopédia da Coxia
    (import/enciclopedia-regras.json). Sem registro, lista vazia: um @
    chutado apontaria para outra pessoa."""
    sp = (globals().get('_NOME2SLUG') or {}).get(nome)
    pp = (globals().get('PESSOAS') or {}).get(sp) if sp else None
    return [v for v in ((pp or {}).get('redes') or {}).values() if isinstance(v, str) and v.startswith('http')]

# ---- miniaturas (05/10/2026): as fotos iam para a página no tamanho em que
# foram enviadas (200 a 930 KB cada; listas de 0,8 a 1,8 MB). Toda foto local
# usada em card, capa ou verbete ganha uma versão reduzida em assets/thumbs/,
# feita na hora da montagem (Pillow; sem ele, segue a original). O nome leva o
# tamanho do arquivo de origem: foto nova = miniatura nova, e a pasta é
# guardada entre publicações pelo cache do GitHub Actions (pages.yml).
try:
    from PIL import Image as _PILImage
    _PIL_OK = True
except Exception:
    _PIL_OK = False
_THUMB_CACHE = {}
_THUMB_FEITAS = [0]

def _thumb(url, w):
    if not _PIL_OK or not url or not url.startswith('assets/') or not url.lower().endswith(('.jpg', '.jpeg')):
        return url
    key = (url, w)
    if key in _THUMB_CACHE:
        return _THUMB_CACHE[key]
    src = os.path.join(ROOT, url)
    try:
        tam = os.path.getsize(src)
    except OSError:
        _THUMB_CACHE[key] = url
        return url
    base = os.path.splitext(os.path.basename(url))[0][:90]
    # WebP: 40% menor que JPEG na mesma qualidade (medido em 05/10/2026 numa
    # amostra do acervo); a prévia de link (og:image) usa a foto original,
    # porque os robôs do WhatsApp e do Facebook não pedem leveza
    # '-q82' no nome: a qualidade subiu em 15/10/2026 e as miniaturas antigas
    # (q75, guardadas no cache) não podem ser reaproveitadas
    # a de 1600 (capa grande e tela de alta definição) é a própria foto que a
    # Coxia grava, já com 1600 px: uma cópia em WebP dobraria o peso do site,
    # que tem de caber em 1 GB no GitHub Pages (15/10/2026)
    if w >= 1600:
        try:
            with _PILImage.open(src) as _im0:
                if _im0.width <= w:
                    _THUMB_CACHE[key] = url
                    return url
        except Exception:
            _THUMB_CACHE[key] = url
            return url
    out_rel = f'assets/thumbs/{base}-{w}-{tam}-q82.webp'
    out = os.path.join(ROOT, out_rel)
    if os.path.exists(out):
        _THUMB_CACHE[key] = out_rel
        return out_rel
    try:
        im = _PILImage.open(src)
        if im.width <= w and tam < 160_000:
            _THUMB_CACHE[key] = url
            return url
        im = im.convert('RGB')
        if im.width > w:
            im = im.resize((w, max(1, round(im.height * w / im.width))), _PILImage.LANCZOS)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im.save(out, 'WEBP', quality=82, method=5)
        _THUMB_FEITAS[0] += 1
        _THUMB_CACHE[key] = out_rel
        return out_rel
    except Exception:
        _THUMB_CACHE[key] = url
        return url

# Miniatura do YouTube (14/10/2026): a matéria de vídeo sem foto tem como
# capa a miniatura grande do vídeo (1280x720, ~140 KB), que serve à prévia de
# link e ao VideoObject. Num cartão ou numa lista ela passa por aqui como as
# fotos locais passam por _thumb: até 320 px vai a mqdefault (~17 KB), até
# 640 px a hqdefault (~32 KB, que todo vídeo tem); acima disso, a grande.
_YT_MINI = _re.compile(r'^https://i\.ytimg\.com/vi/([\w-]{6,})/(?:maxresdefault|hq720|sddefault|hqdefault|mqdefault|default)\.jpg$')

def wiximg(url, w=1200, h=675):
    if 'static.wixstatic.com/media/' in url and '/v1/' not in url:
        return f'{url}/v1/fill/w_{w},h_{h},al_c,q_82/cover.jpg'
    _my = _YT_MINI.match(url or '')
    if _my and w <= 640:
        return f'https://i.ytimg.com/vi/{_my.group(1)}/{"mqdefault" if w <= 320 else "hqdefault"}.jpg'
    # Teto de 1000 px até 15/10/2026: a capa da matéria (820 px na tela) e a
    # manchete da capa saíam borradas em celular e computador de tela de alta
    # definição, que pedem o dobro. Agora o teto é 1600 (o tamanho da capa que
    # a Coxia grava); as capas grandes ainda oferecem 1000 px a telas comuns
    # pelo srcset de _srcset_capa.
    return _thumb(url, min(w, 1600))

def _srcset_cartao(url):
    """srcset 800/1600 dos cartões (15/10/2026): no celular o cartão ocupa a
    largura toda e a tela de alta definição pedia mais que 800 px."""
    if not url or url.startswith('http'):
        return ''
    a, b = wiximg(url, 800, 450), wiximg(url, 1600)
    if a == b:
        return ''
    return f' srcset="{a} 800w, {b} 1600w" sizes="(max-width: 700px) 100vw, 400px"'

def _srcset_capa(url):
    """srcset 1000/1600 para as fotos grandes (capa da matéria e manchete):
    celular comum baixa a de 1000, tela de alta definição a de 1600."""
    if not url or url.startswith('http'):
        return ''
    a, b = wiximg(url, 1000), wiximg(url, 1600)
    if a == b:
        return ''
    return f' srcset="{a} 1000w, {b} 1600w" sizes="(max-width: 860px) 100vw, 820px"'

def _dim_local(url):
    """width/height de uma foto local, para o texto não pular enquanto ela carrega."""
    if not _PIL_OK or not url or url.startswith('http'):
        return ''
    try:
        from PIL import Image
        with Image.open(os.path.join(ROOT, url.split('?')[0].split('#')[0])) as im:
            w, h = im.size
        return f' width="{w}" height="{h}"'
    except Exception:
        return ''

# Aspas tipográficas no texto da matéria (auditoria de 12/10/2026): as citações
# em destaque abriam e fechavam com aspas retas ("), enquanto a mesma página
# usava “ ” em outros trechos. Troca só no TEXTO, nunca dentro de marcação
# (atributos) nem em <script>, <style>, <code>, <pre> ou <iframe>. A aspa abre
# depois de espaço, começo de bloco ou ( [ { e travessão; nos outros casos fecha.
_ASPAS_CRU = ('script', 'style', 'code', 'pre', 'iframe', 'textarea')
_ASPAS_BLOCO = ('p', 'br', 'li', 'blockquote', 'h1', 'h2', 'h3', 'h4', 'figcaption', 'div', 'td', 'th', 'ul', 'ol', 'figure')
def _aspas_curvas(html):
    if '"' not in html and '&quot;' not in html:
        return html
    out, cru, antes = [], 0, ' '
    for pt in _re.split(r'(<[^>]*>)', html):
        if pt.startswith('<'):
            nome = _re.match(r'</?\s*([a-zA-Z0-9]+)', pt)
            nome = nome.group(1).lower() if nome else ''
            if nome in _ASPAS_CRU:
                cru = max(0, cru + (-1 if pt.startswith('</') else 1))
            if nome in _ASPAS_BLOCO:
                antes = ' '
            out.append(pt)
            continue
        if cru or not pt:
            out.append(pt)
            continue
        t = pt.replace('&quot;', '"')
        novo = []
        for ch in t:
            if ch == '"':
                ch = '\u201c' if (antes.isspace() or antes in '([{\u2014\u2013-\u201c') else '\u201d'
            novo.append(ch)
            antes = ch
        out.append(''.join(novo))
    return ''.join(out)

def _fotos_do_texto(corpo):
    """Fotos dentro do texto (figuras e galerias) saem em miniatura, com
    width/height nas figuras (vistoria de 06/10/2026: 59 matérias mandavam
    até 1,3 MB de originais para fotos exibidas com 350 px). Foto do Wix usa
    'fit' (não corta); foto da casa passa pelo gerador de WebP."""
    def _menor(url, w, h):
        if 'static.wixstatic.com/media/' in url and '/v1/' not in url:
            return f'{url}/v1/fit/w_{w},h_{h},q_82/foto.jpg'
        if url.startswith('assets/'):
            return _thumb(url, w)
        return url
    def _fig(m):
        url = _html.unescape(m.group(1))
        return f'<figure class="art-img"><img src="{_html.escape(_menor(url, 1000, 1000), quote=True)}"{_dim_local(url)}'
    corpo = _re.sub(r'<figure class="art-img"><img src="([^"]+)"', _fig, corpo)
    def _gal_fig(m):
        url = _html.unescape(m.group(1))
        return f'<figure><img src="{_html.escape(_menor(url, 800, 800), quote=True)}"'
    corpo = _re.sub(r'<div class="art-galeria">.*?</div>',
                    lambda g: _re.sub(r'<figure><img src="([^"]+)"', _gal_fig, g.group(0)), corpo, flags=_re.S)
    return corpo

def _og_src(url):
    """Imagem para prévia de link e feed: a original (sem miniatura)."""
    if 'static.wixstatic.com/media/' in url and '/v1/' not in url:
        return f'{url}/v1/fill/w_1200,h_630,al_c,q_82/cover.jpg'
    return url

def _cred_limpo(c):
    """Crédito sem o rótulo que já veio escrito: 'Crédito: Foto: Fulano' vira
    'Fulano' (auditoria de 10/10/2026: a tarja da capa repetia o rótulo, e a
    capa da Revista dizia 'Foto: Foto:')."""
    return _re.sub(r'^(?:(?:cr[ée]dito(?:\s+da\s+foto)?|fotos?|fotp|imagem|reprodu[çc][ãa]o)\s*:\s*)+',
                   '', (c or '').strip(), flags=_re.I).strip()

def _tarja_cred(c, sep=' — '):
    """O crédito com o rótulo 'Foto' na frente. Crédito que já se apresenta
    ('Imagem gerada por IA', 'Ilustração...', 'Frame de vídeo: ...') vai sem
    rótulo, e imagem feita por inteligência artificial leva 'Imagem:', não 'Foto'."""
    if _re.match(r'(imagem|ilustra[çc][ãa]o|frame)\b', c, _re.I):
        return c
    if _re.search(r'intelig[êe]ncia artificial|\bia\b', c, _re.I):
        return 'Imagem: ' + c
    return 'Foto' + sep + c

def _cred_curto(p):
    """Crédito curto para tarjas de cartão: o NOME do fotógrafo vem antes da
    palavra 'Divulgação' (que só aparece quando não há fotógrafo conhecido)."""
    c = _cred_limpo(p.get('credito'))
    if '/' in c:
        antes = c.split('/')[0].strip()
        if antes and antes.lower() not in ('divulgação', 'divulgacao', 'reprodução', 'reproducao'):
            c = antes
    c = c.strip(' .')
    if len(c) > 38:
        c = c[:38].rsplit(' ', 1)[0].rstrip(',.;:') + '…'
    # sem crédito informado, nenhum crédito (12/10/2026): antes saía
    # "Divulgação" inventado, até em retrato de tapete vermelho
    if not c:
        return ''
    if _re.fullmatch(r'(fotos?\s+)?(de\s+)?divulga[çc][ãa]o', c, _re.I):
        return 'Divulgação'
    return c

def _title_cred(p):
    """O atributo title com o crédito da foto do cartão, ou nada quando a
    matéria não informa crédito."""
    c = _cred_curto(p)
    return f' title="{safe(_tarja_cred(c))}"' if c else ''

# ---------------------------------------------------------------- capa tipográfica
# Coluna, artigo ou editorial SEM foto (pedido do Pedro, 05/10/2026): no lugar
# da foto, o card ganha o título na fonte de títulos, o selo da coluna e "por
# Fulano", no molde dos posts de Instagram da casa. Vai no mesmo lugar e com o
# mesmo tamanho da foto, então a grade não muda. A Coxia gera a mesma capa em
# JPG para o feed, os stories e a prévia de link (tools/gera_social.py).
def _sem_foto_op(p):
    return _eh_opiniao(p) and not p.get('img')

def _titulo_capa_html(p):
    t = p.get('titleMarcado') or ''
    if '*' in t:
        return ''.join((f'<em>{safe(x)}</em>' if i % 2 else safe(x)) for i, x in enumerate(t.split('*')))
    return safe(p['title'])

def _selo_capa(p):
    if p.get('tipo') == 'coluna' and p.get('coluna'):
        return safe(p['coluna'])
    return _tipo_rotulo(p)

def _capa_tipo(p, href, grande=False, classe='ph ph-tipo'):
    quem = 'Editorial do Foyer' if p.get('tipo') == 'editorial' else 'por ' + safe(p['author'])
    return (f'<a class="{classe}{" grande" if grande else ""}" href="{href}" aria-label="{safe(p["title"])}">'
            f'<span class="pt-selo">{_selo_capa(p)}</span>'
            f'<span class="pt-titulo">{_titulo_capa_html(p)}</span>'
            f'<span class="pt-por">{quem}</span></a>')

_GS = None
def _og_tipo(p):
    """A imagem da prévia de link (WhatsApp etc.) da coluna sem foto: a mesma
    capa tipográfica em JPG, feita aqui no build se ainda não existir. Sem
    Pillow, fica o banner da casa."""
    global _GS
    if not _sem_foto_op(p):
        return None
    cam = f'assets/social/{p["slug"]}-og.jpg'
    full = os.path.join(ROOT, cam)
    if os.path.exists(full):
        return cam
    try:
        if _GS is None:
            import importlib.util as _iu
            _spec = _iu.spec_from_file_location('gera_social', os.path.join(ROOT, 'tools/gera_social.py'))
            _GS = _iu.module_from_spec(_spec); _spec.loader.exec_module(_GS)
        pg = {'title': p.get('titleMarcado') or p['title'], 'author': p['author'], 'secao': 'opiniao',
              'tipo': p.get('tipo', ''), 'coluna': p.get('coluna', ''), 'cat': p.get('cat', '')}
        os.makedirs(os.path.dirname(full), exist_ok=True)
        _GS.gerar_tipografica(pg, 'og').save(full, 'JPEG', quality=86)
        return cam
    except Exception as e:
        print(f'  (prévia de link da coluna "{p["slug"]}" fica com o banner: {e})')
        return None

def real_ph(p, href, cap=True, cedo=False, larg=None):
    """Foto do cartão. O link da foto leva ao mesmo lugar que o título logo
    abaixo, então fica fora do Tab e do leitor de tela: antes cada matéria
    era duas paradas, a primeira chamada 'Foto da matéria' (auditoria de
    10/10/2026). cedo=True é a foto do primeiro cartão da lista, o maior
    elemento da tela: baixa já, sem esperar a rolagem. larg é o atributo
    sizes da miniatura de vídeo, quando o cartão não é o da grade de notícias."""
    if _sem_foto_op(p):
        return _capa_tipo(p, href, grande=cap)
    # O crédito da foto não vai escrito sobre a foto nas capas e listas: como
    # no g1, Estadão, Folha, UOL e Guardian, ele fica na página da matéria e,
    # aqui, só no title da imagem (pedido do Pedro, 11/10/2026)
    carga = 'loading="eager" fetchpriority="high"' if cedo else 'loading="lazy"'
    if not p.get('img'):
        # sem foto e sem vídeo: a arte de palco da casa, nunca <img src="">
        # (12/10/2026; o src vazio pedia a própria página de novo ao servidor)
        return (f'<a class="ph" href="{href}" aria-hidden="true" tabindex="-1">'
                f'<svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#ph-2"/></svg></a>')
    _my = _YT_MINI.match(p['img']) if p.get('imgDoVideo') else None
    if _my:
        # matéria de vídeo sem foto (14/10/2026): o cartão não baixa a
        # miniatura grande (1280x720, ~140 KB), que fica para a prévia de link.
        # Vão as versões do YouTube em WebP no tamanho do cartão, como nos
        # cartões dos programas (_yt_img), e o maior candidato é a sddefault
        # (640 px). Se o WebP faltar, cai na mqdefault em JPG, que todo vídeo tem.
        _vid = _my.group(1)
        _larg = larg or ('(max-width:600px) 100vw, (max-width:1020px) 100vw, 660px' if cap
                         else '(max-width:600px) 100vw, (max-width:1020px) 50vw, 330px')
        return (f'<a class="ph" href="{href}" aria-hidden="true" tabindex="-1">'
                f'<img src="https://i.ytimg.com/vi_webp/{_vid}/mqdefault.webp" '
                f'srcset="https://i.ytimg.com/vi_webp/{_vid}/mqdefault.webp 320w, https://i.ytimg.com/vi_webp/{_vid}/hqdefault.webp 480w, '
                f'https://i.ytimg.com/vi_webp/{_vid}/sddefault.webp 640w" sizes="{_larg}" alt="{safe(p["title"])}" {carga} '
                f'onerror="this.onerror=null;this.removeAttribute(\'srcset\');this.src=\'https://i.ytimg.com/vi/{_vid}/mqdefault.jpg\'"></a>')
    return (f'<a class="ph" href="{href}" aria-hidden="true" tabindex="-1">'
            f'<img src="{wiximg(p["img"], 800, 450)}"{_srcset_cartao(p["img"])} alt="{safe(p["title"])}"{_title_cred(p)} {carga} onerror="this.style.display=\'none\'"></a>')

def real_cell(p, big=False, cedo=False):
    tipo = _sem_foto_op(p)   # capa tipográfica: o título e o selo já estão nela, o corpo não repete
    # resumo do cartão cortado em palavra inteira (12/10/2026; era no meio da palavra)
    d = f'\n        <p>{_corta(p["desc"], 160)}</p>' if big else (f'\n        <p>{_corta(p["desc"], 110)}</p>' if tipo else '')
    href = 'post-' + p['slug'] + '.html'
    cabeca = '' if tipo else (
        (('<span class="tag wine">' + _tipo_rotulo(p) + '</span>') if _eh_opiniao(p) else ('<span class="tag">' + _e(p['cat']) + '</span>'))
        + f'\n        <h3><a href="{href}">{_e(p["title"])}</a></h3>')
    return f'''    <article class="news-cell{' big' if big else ''}{' tipo' if tipo else ''}" data-cat="{_e(p['cat'])}">
      {real_ph(p, href, cap=big, cedo=cedo)}
      <div class="cbody">
        {cabeca}{d}
        <div class="meta-row">
          <span class="meta-l">{short_date(p)} — {_e(p['author'])}</span>
          <button class="share-min" data-share="native" data-title="{safe(p['title'])}" data-url="{BASE}/{href}">Compartilhar ↗</button>
        </div>
      </div>
    </article>'''

# --- ticker com manchetes reais
# 12/10/2026: o título da matéria mais recente também passa por _e() nos dois
# "Últimas": é o primeiro lugar onde um título novo com < ou & feito na Coxia aparece.
_tk = ''.join(f'<span>{_e(p["title"])}</span>\n      ' for p in MATERIAS[:5])
TICKER = f'''<div class="ticker" role="marquee" aria-label="Últimas notícias">
  <div class="ticker-inner">
    <div class="ticker-seq">
      <span><b>Últimas</b> <a href="post-{MATERIAS[0]['slug']}.html">{_e(MATERIAS[0]['title'])}</a></span>
      {''.join(f'<span><a href="post-{p["slug"]}.html">{_e(p["title"])}</a></span>' for p in MATERIAS[1:5])}
    </div>
    <div class="ticker-seq" aria-hidden="true">
      <span><b>Últimas</b> {_e(MATERIAS[0]['title'])}</span>
      {''.join(f'<span>{_e(p["title"])}</span>' for p in MATERIAS[1:5])}
    </div>
  </div>
</div>'''

# --- capa com conteúdo real
_p0 = MATERIAS[0]
_sub_cards = ''
for _i, _p in enumerate(MATERIAS[1:4]):
    _href = 'post-' + _p['slug'] + '.html'
    _sub_cards += f'''    <article>
      {real_ph(_p, _href, larg='(max-width:600px) 100vw, 440px')}
      <div class="sub-body">
        <span class="num">00{_i+2} — {_tipo_rotulo(_p) if _eh_opiniao(_p) else _e(_p['cat'])}</span>
        {'' if _sem_foto_op(_p) else f'<h3><a href="{_href}">{_e(_p["title"])}</a></h3>'}
        <p>{_corta(_p['desc'], 120)}</p>
        <div class="meta-row">
          <span class="meta-l">{short_date(_p)}</span>
          <button class="share-min" data-share="native" data-title="{safe(_p['title'])}" data-url="{BASE}/{_href}">Compartilhar ↗</button>
        </div>
      </div>
    </article>
'''

# Os Cartazes que vão para a CAPA hoje, já na ordem do dia. O rodízio é pelo
# dia do ano: com dois ou três contratados, quem abre o Giro muda todo dia, e
# ninguém fica sempre com o lugar de baixo.
_CARTAZ_CAPA = _rodizio(_anun_lista('cartaz'), _dia_do_ano())

def _giro_linhas():
    """O Giro da capa. Quando há Cartaz vendido, ele entra depois da terceira
    linha e ocupa o lugar de uma delas: a coluna não cresce, o leitor vê a arte
    sem rolar, e o anunciante fica ao lado da manchete do dia."""
    cartaz = _cartaz_html(_CARTAZ_CAPA[0], 'giro') if _CARTAZ_CAPA else ''
    mats = MATERIAS[4:10] if cartaz else MATERIAS[4:11]
    linha = lambda p: (f'''        <a class="giro-item" href="post-{p['slug']}.html">'''
                       f'''<span class="t">{short_date(p)}</span><span class="h">{_e(p['title'])}</span></a>\n''')
    if not cartaz:
        return ''.join(linha(p) for p in mats)
    return (''.join(linha(p) for p in mats[:3]) + '        ' + cartaz
            + ''.join(linha(p) for p in mats[3:]))
_giro = _giro_linhas()
# auditoria de 12/10/2026: o bloco Notícias pegava MATERIAS[4] a [8], as mesmas
# do Giro logo ao lado (MATERIAS[4:11]), e repetia cinco chamadas na mesma
# dobra. Agora ele começa onde o Giro termina.
_NOT_CAPA = MATERIAS[(10 if _CARTAZ_CAPA else 11):]
# O SEGUNDO lugar do Cartaz na capa: uma célula da grade de Notícias, do
# tamanho de um card. Só entra quando há um segundo anunciante contratado; com
# um só, ele fica no Giro e a grade continua inteira de matérias.
_cartaz_grade = ('  ' + _cartaz_html(_CARTAZ_CAPA[1], 'grade')) if len(_CARTAZ_CAPA) > 1 else ''

index_body = TICKER + '''

<!-- ===================== MASTHEAD ===================== -->
<div class="masthead">
  <div class="wrap">
    <div class="mast-side left">
      <span class="ln">Edição de hoje</span>
      <span>Diária — desde 2023</span>
      <span>Teatro · Música · Cultura</span>
    </div>
    <a class="logo-link" href="./" aria-label="FOYER — voltar à capa">
      <img class="logo-img" src="assets/logo/foyer-stacked-gold-200.png" srcset="assets/logo/foyer-stacked-gold-200.png 216w, assets/logo/foyer-stacked-gold-400.png 432w" sizes="(max-width:600px) 91px, 216px" alt="FOYER" width="216" height="200">
    </a>
    <div class="mast-side right">
      <span class="ln">São Paulo — Brasil</span>
      <span>Portal + Canal</span>
      <span>foyer.digital</span>
    </div>
    <div class="mast-tagline">O saguão do teatro brasileiro</div>
  </div>
</div>
'''

_manchete_capa = _capa_tipo(_p0, f"post-{_p0['slug']}.html", grande=True, classe='ph cover ph-tipo') if _sem_foto_op(_p0) else f'''<a class="ph cover" href="post-{_p0['slug']}.html" aria-hidden="true" tabindex="-1">
        <img src="{wiximg(_p0['img'], 1600)}"{_srcset_capa(_p0['img'])} alt=""{_title_cred(_p0)} loading="eager" fetchpriority="high" decoding="async" onerror="this.style.display='none'">
      </a>'''
# O título principal da capa era a manchete do dia, que muda todo dia. Agora
# é fixo, com a marca (auditoria de SEO de 21/11/2026); a manchete virou h2
# com o mesmo desenho (.manchete-tit no CSS).
index_main = f'''<main id="conteudo">
<h1 class="sr-only">FOYER, o saguão do teatro brasileiro</h1>
<section class="frontpage wrap">
  <div class="fp-grid">
    <article class="manchete">
      {_manchete_capa}
      <div class="manchete-body">
        <div class="tags">
          <span class="tag wine">{_tipo_rotulo(_p0) if _eh_opiniao(_p0) else _e(_p0['cat'])}</span>
          <span class="tag">Manchete</span>
        </div>
        {'' if _sem_foto_op(_p0) else f'<h2 class="manchete-tit"><a href="post-{_p0["slug"]}.html">{_e(_p0["title"])}</a></h2>'}
        <p class="dek">{_p0['desc']}</p>
        <div class="share-row" role="group" aria-label="Compartilhar esta matéria">
          <button class="sbtn" data-share="whats" data-title="{safe(_p0['title'])}" data-url="{BASE}/post-{_p0['slug']}.html">WhatsApp</button>
          <button class="sbtn" data-share="x" data-title="{safe(_p0['title'])}" data-url="{BASE}/post-{_p0['slug']}.html">X / Twitter</button>
          <button class="sbtn" data-share="face" data-title="{safe(_p0['title'])}" data-url="{BASE}/post-{_p0['slug']}.html">Facebook</button>
          <button class="sbtn" data-share="copy" data-title="{safe(_p0['title'])}" data-url="{BASE}/post-{_p0['slug']}.html">Copiar link</button>
        </div>
        <div class="foot">
          <span>Por {_e(_p0['author'])} — {_p0['date']}</span>
          <a href="post-{_p0['slug']}.html" class="ler">Ler a matéria →</a>
        </div>
      </div>
    </article>

    <aside class="giro" aria-label="Últimas matérias">
      <div class="giro-head">
        <span class="live"><span class="dot"></span> O Giro</span>
        <span>Últimas do Foyer</span>
      </div>
      <div class="giro-list">
{_giro}      </div>
      <a class="giro-more" href="noticias.html">Todas as matérias →</a>
    </aside>
  </div>
  <div class="ad-slot" data-ad-slot="1000"></div>
  <h2 class="sr-only">Outros destaques</h2>
  <div class="fp-sub">
{_sub_cards}  </div>
</section>

<!-- ===================== NOTÍCIAS ===================== -->
<section id="noticias" class="wrap">
  <div class="sec-head">
    <h2>Notícias</h2>
    <span class="note">Direto da redação</span>
    <a href="noticias.html" class="all">Ver todas →</a>
  </div>
  <div class="news-grid">
{real_cell(_NOT_CAPA[0], big=True)}
{real_cell(_NOT_CAPA[1])}
{real_cell(_NOT_CAPA[2])}
{_cartaz_grade}{real_cell(_NOT_CAPA[3])}
{real_cell(_NOT_CAPA[4])}
  </div>
  <div class="ad-slot" data-ad-slot="1001"></div>
</section>
<div class="wrap">__MAIS_LIDAS__</div>

<!-- ===================== CRÍTICA ===================== -->
<section id="critica" class="wrap">
  <div class="sec-head">
    <h2>Crítica</h2>
    <span class="note">Em vídeo, por Kyra Piscitelli — os espetáculos em cartaz</span>
    <a href="critica.html" class="all">Todas as críticas →</a>
  </div>
  <div class="ep-grid">
__CRITICA_CAPA__
  </div>
  <div class="ad-slot" data-ad-slot="1002"></div>
</section>

<!-- ===================== PROGRAMAS ===================== -->
<section id="programas" class="programas">
  <div class="wrap">
    <div class="sec-head">
      <h2>Os Programas</h2>
      <span class="note">YouTube &amp; Spotify — novos episódios toda semana</span>
    </div>
    <div class="prog-grid">
__PROGRAMAS_CAPA__
    </div>
    <div class="prog-cta">
      <a href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">Assistir no YouTube ↗</a>
      <a href="https://open.spotify.com/show/4GBFkc9ZaHC09krfoguHbm" target="_blank" rel="noopener">Ouvir no Spotify ↗</a>
    </div>
  </div>
</section>

<!-- ===================== ENCICLOPÉDIA ===================== -->
<section id="enciclopedia" class="wrap">
  <div class="sec-head">
    <h2>Enciclopédia do FOYER</h2>
    <span class="note">Toda pessoa que passa pelo FOYER, com histórico completo</span>
    <a href="enciclopedia.html" class="all">Explorar →</a>
  </div>
__ENCICLOPEDIA_CAPA__
  <div class="ency-note">
    <span>Clique em qualquer nome e veja a trajetória inteira no FOYER — matérias e programas</span>
    <a href="enciclopedia.html" class="go">Explorar a enciclopédia →</a>
  </div>
</section>
</main>
{_elenco_pub()}


<!-- ===================== REVISTA ===================== -->
<section class="news-bar" aria-labelledby="h-revista-capa">
  <div class="wrap">
    <h2 id="h-revista-capa">A Revista do Foyer — assinante lê um dia antes</h2>
    <div class="go-rev">
      <button type="button" data-conversa>🎟 Assinar em um minuto</button>
      <a href="revista.html">conhecer a revista →</a>
    </div>
  </div>
</section>
'''

# --- notícias paginadas (24 por página) + páginas por editoria
POR_PAGINA = 24

def _cat_slug(c):
    import unicodedata as _u
    x = _u.normalize('NFKD', c).encode('ascii','ignore').decode()
    return _re.sub(r'[^a-zA-Z0-9]+','-',x).strip('-').lower()

_cats = []
for _p in NOTICIAS:
    for _c in [_p['cat']] + _p.get('cats', []):
        if _c and _c != 'Em Cartaz' and _c not in _cats:
            _cats.append(_c)

_HOJE_EC = datetime.now(timezone.utc).date().isoformat()
def _em_cartaz(x):
    """Editoria Em Cartaz: atribuída na redação/aprovação; o campo evento,
    quando existe, vira janela de exibição (a matéria entra e sai sozinha)."""
    if 'Em Cartaz' not in [x['cat']] + x.get('cats', []):
        return False
    ev = x.get('evento') or {}
    if ev.get('inicio') and ev['inicio'] > _HOJE_EC:
        return False
    if ev.get('fim') and ev['fim'] < _HOJE_EC:
        return False
    return True

def _filters(active='*'):
    out = f'<a href="noticias.html"{" class=on aria-current=page" if active=="*" else ""}>Todas</a>'
    # ESCONDIDO em 12/08/2026 (pedido do Pedro): o filtro Em Cartaz servia à
    # Agenda, que saiu do site. A página cat-em-cartaz.html continua sendo
    # gerada — para reativar, descomente a linha abaixo (e o selo na Coxia).
    # out += f'<a href="cat-em-cartaz.html"{" class=on" if active=="Em Cartaz" else ""}>✦ Em Cartaz</a>'
    for c in sorted(_cats):
        cls = ' class="on" aria-current="page"' if active == c else ''
        out += f'<a href="cat-{_cat_slug(c)}.html"{cls}>{c}</a>'
    return out

def _pager(base, page, pages):
    if pages <= 1: return ''
    def href(n): return f'{base}.html' if n == 1 else f'{base}-p{n}.html'
    items = ''
    if page > 1: items += f'<a href="{href(page-1)}">← Anterior</a>'
    shown = sorted(set([1,2] + [page-1,page,page+1] + [pages-1,pages]))
    last = 0
    for n in shown:
        if n < 1 or n > pages: continue
        if last and n > last+1: items += '<span>…</span>'
        cls = ' class="on"' if n == page else ''
        items += f'<a href="{href(n)}"{cls}>{n}</a>'
        last = n
    if page < pages: items += f'<a href="{href(page+1)}">Próxima →</a>'
    return f'<nav class="pager" aria-label="Páginas">{items}</nav>'

def listing_body(posts, page, pages, base, titulo, nota, active='*'):
    ini = (page-1)*POR_PAGINA
    chunk = posts[ini:ini+POR_PAGINA]
    # um cartão de anúncio 'no feed' a cada 9 matérias (decisão do Pedro,
    # 07/10/2026): ocupa uma linha inteira da grade, com a marca Publicidade;
    # some sozinho enquanto a unidade do AdSense não estiver em assets/ads.js
    cells = []
    for _k, x in enumerate(chunk):
        if _k and _k % 9 == 0:
            cells.append(f'<div class="ad-slot ad-feed" data-ad-slot="{1004 + _k // 9}" data-ad-formato="feed"></div>')
        cells.append(real_cell(x, big=(_k == 0), cedo=(_k == 0)))
    grid = '\n'.join(cells)
    return band('Editoria', titulo, nota) + f"""
<main id="conteudo" class="wrap">
  <nav class="filters" aria-label="Filtrar por editoria">
    {_filters(active)}
  </nav>
  <h2 class="sr-only">Matérias</h2>
  <div class="news-grid">
{grid}
  </div>
  <div class="ad-slot" data-ad-slot="1003"></div>
  {_pager(base, page, pages)}
</main>
"""

# --- uma página por matéria (corpo completo importado do Wix)
def selo_atualizada(p):
    iso = p.get('atualizado', '')
    if not iso:
        return ''
    try:
        from zoneinfo import ZoneInfo as _ZI
        _upd = datetime.fromisoformat(iso).astimezone(_ZI('America/Sao_Paulo'))
        if _upd.strftime('%Y-%m-%d') <= (p.get('iso') or '9999'):
            return ''
    except Exception:
        pass
    try:
        from zoneinfo import ZoneInfo
        dt = datetime.fromisoformat(iso).astimezone(ZoneInfo('America/Sao_Paulo'))
        quando = dt.strftime('%d/%m/%Y às %Hh%M')
    except Exception:
        quando = iso[:10]
    return ('\n    <div style="font-family:var(--mono);font-size:.6rem;font-weight:600;'
            'letter-spacing:.14em;text-transform:uppercase;color:var(--wine);'
            'border:1.5px solid var(--gold);background:var(--paper-2);display:inline-block;'
            f'padding:7px 12px;margin-top:10px">✎ Matéria atualizada em {quando}</div>')

def nota_correcao(p):
    c = p.get('correcao') or {}
    txt = (c.get('texto') or '').strip()
    if not txt:
        return ''
    quando = ''
    try:
        from zoneinfo import ZoneInfo as _ZIc
        _dt = datetime.fromisoformat(c.get('quando', '')).astimezone(_ZIc('America/Sao_Paulo'))
        quando = _dt.strftime(' (%d/%m/%Y)')
    except Exception:
        pass
    if not txt.lower().startswith('corre'):
        txt = 'Correção: ' + txt
    return ('\n    <aside class="art-correcao" style="border-left:3px solid var(--wine);'
            'background:var(--paper-2);padding:12px 16px;margin:22px 0 4px;'
            'font-family:var(--sans);font-size:.92rem;line-height:1.6">'
            f'<b>{safe(txt)}</b><span style="color:var(--ink-soft)">{quando}</span></aside>')

def _abre_opiniao(p):
    """Abertura da coluna sem foto: a foto do colunista (ou a inicial), o nome
    da coluna e quem assina, no lugar onde ficaria a foto de capa."""
    if p.get('tipo') == 'editorial':
        return '<div class="op-abre"><b>Editorial do Foyer</b></div>'
    fn = _funcao_autor(p)
    return (f'<div class="op-abre">{_op_foto(p["author"], "grande")}'
            f'<span><b>{_selo_capa(p)}</b><small>{safe(p["author"])}{(" · " + safe(fn)) if fn else ""}</small></span></div>')

_WIX_TLD_FALSO = _re.compile(r'<a href="https?://[^"/]*\.[A-Z][a-z]+/?"[^>]*>(.*?)</a>', _re.S)

def _conserta_links(corpo):
    """Links tortos herdados do Wix, consertados na hora de montar a página
    (12/10/2026). O arquivo em import/corpo fica como está. Só os padrões
    sem ambiguidade:
    - texto que o Wix virou link sozinho ("18h. Na", "poética. Com",
      "Musical. Rio"): endereço sem caminho cujo final tem uma maiúscula
      seguida de minúsculas. Fica o texto, sai o link;
    - "Bilheteria" grudado no fim do endereço (".../musical-15323Bilheteria"):
      a palavra sai do endereço; se o endereço era só "/Bilheteria", sai o link;
    - âncora sem texto (só espaço), que não leva o leitor a lugar nenhum;
    - endereço do próprio site com http, www ou maiúscula
      ("http://www.foyer.digital/..."): vira caminho relativo, sem passar
      por redirecionamento."""
    def _casa(m):
        return m.group(1) + (m.group(2) or './') + '"'
    corpo = _re.sub(r'(<a href=")https?://(?:www\.)?foyer\.digital/?([^"]*)"', _casa, corpo, flags=_re.I)
    corpo = _WIX_TLD_FALSO.sub(lambda m: m.group(1), corpo)
    corpo = _re.sub(r'<a href="https?://[^"/]+/Bilheteria"[^>]*>(.*?)</a>', lambda m: m.group(1), corpo, flags=_re.S)
    corpo = _re.sub(r'(<a href="https?://[^"]+?[0-9a-z])Bilheteria"', r'\1"', corpo)
    corpo = _re.sub(r'<a href=[^>]*>((?:\s|&nbsp;|<u>\s*</u>)*)</a>',
                    lambda m: m.group(1).replace('<u>', '').replace('</u>', ''), corpo)
    return corpo

def _tira_videos_fora(corpo):
    """Player de vídeo que saiu do ar no YouTube (privado ou removido) vira
    um aviso: o leitor via "This video is private" dentro da matéria."""
    if not _YT_FORA:
        return corpo
    def _troca(m):
        if m.group(1) in _YT_FORA:
            return '<p class="art-video-fora">Este vídeo não está mais disponível no YouTube.</p>'
        return m.group(0)
    return _re.sub(r'<div class="art-video"><iframe src="https://www\.youtube(?:-nocookie)?\.com/embed/([A-Za-z0-9_-]{6,20})"[^>]*></iframe></div>',
                   _troca, corpo)

def _fontes_html(p):
    """As fontes apuradas na Coxia, no fim da matéria (12/10/2026): o campo
    existia em 112 matérias e nunca chegava ao leitor. Só endereço http(s)
    vira link, sempre escapado, com nofollow e em nova aba; o texto do link
    é o site e o caminho, sem o "https://"."""
    itens = []
    for u in p.get('fontes') or []:
        u = (u or '').strip()
        if not _re.match(r'https?://[^\s"<>]+$', u):
            continue
        rot = _re.sub(r'^https?://(www\.)?', '', u).rstrip('/')
        if len(rot) > 70:
            rot = rot[:70].rstrip('/-_.') + '…'
        itens.append(f'<li><a href="{_html.escape(u, quote=True)}" target="_blank" rel="noopener nofollow">{_html.escape(rot)}</a></li>')
    if not itens:
        return ''
    return ('<aside class="art-fontes" aria-label="Fontes"><h2>Fontes</h2><ul>'
            + ''.join(itens) + '</ul></aside>')

def _carrega_mais_lidas():
    """As mais lidas da semana (12/10/2026, auditoria): o site já conta as
    leituras (assets/site.js grava em foyer_metricas) e o Supabase expõe só
    o total por matéria, na visão foyer_ranking, que a Coxia já lê com a
    mesma chave pública. A montagem roda a cada 30 minutos, então a lista se
    renova sozinha. Sem rede ou sem a visão, o bloco simplesmente não aparece."""
    if os.environ.get('FOYER_SEM_REDE'):
        return []
    import urllib.request as _ur
    _k = 'sb_publishable_IeMSoNvrWisQxJg9uP-V1w_jmVMQ0YB'
    try:
        _rq = _ur.Request('https://jcaqjlrzmrtzjyfbljxh.supabase.co/rest/v1/foyer_ranking'
                          '?select=slug,views_semana&order=views_semana.desc&limit=80',
                          headers={'apikey': _k, 'Authorization': 'Bearer ' + _k})
        linhas = _json.loads(_ur.urlopen(_rq, timeout=8).read())
    except Exception as e:
        print(f'  (mais lidas fora desta montagem: {e})')
        return []
    por_slug = {m['slug']: m for m in MATERIAS}
    out = []
    for r in linhas or []:
        m = por_slug.get((r or {}).get('slug') or '')
        if m and int((r or {}).get('views_semana') or 0) > 0 and m not in out:
            out.append(m)
    return out[:8]

_MAIS_LIDAS = _carrega_mais_lidas()
if _MAIS_LIDAS:
    print(f'• mais lidas da semana: {len(_MAIS_LIDAS)} matérias')

def _mais_lidas_html(sem=''):
    """Bloco "Mais lidas" (5 títulos, sem a matéria aberta)."""
    itens = [m for m in _MAIS_LIDAS if m['slug'] != sem][:5]
    if len(itens) < 3:
        return ''
    lis = ''.join(f'<li><a href="post-{m["slug"]}.html">{m["title"]}</a></li>' for m in itens)
    return ('<section class="mais-lidas" aria-labelledby="ml-t"><div class="sec-head"><h2 id="ml-t">Mais lidas</h2>'
            '<span class="note">na última semana</span></div>'
            f'<ol>{lis}</ol></section>')


def post_page(i, p):
    _sps = globals().get('POR_MATERIA', {}).get(p['slug'], [])
    _pes = globals().get('PESSOAS', {})
    quem_bloco = ''
    # Quem assina a matéria não é personagem dela. O detector de nomes pegava
    # a assinatura no pé do texto e listava a repórter entre os retratados,
    # misturando quem apurou com quem foi apurado — justo na casa que promete
    # essa separação nos Princípios Editoriais.
    _assina = {n.strip().lower() for n in str(p.get('author') or '').replace(' e ', '|').split('|')}
    # Todos os nomes (auditoria de 12/10/2026): a lista parava em 14, em ordem
    # alfabética, e 33 verbetes ficavam sem nenhum link de entrada. Os 14
    # primeiros aparecem; o resto fica num "ver todos" que já está no HTML
    # (o robô de busca segue os links mesmo fechado).
    _lst = [f'<a class="tag" href="pessoa-{s}.html">{_pes[s]["nome"]}</a>'
            for s in _sps if s in _pes and _pes[s]['nome'].strip().lower() not in _assina]
    _chips = ''.join(_lst[:14])
    if len(_lst) > 14:
        _chips += (f'<details class="quem-mais"><summary>ver todos ({len(_lst)})</summary>'
                   f'<div class="tags">{"".join(_lst[14:])}</div></details>')
    if _chips:
        quem_bloco = ('<div class="art-foot" style="border-top:1px solid var(--line);padding-top:16px">'
                      '<div class="tags" style="align-items:center">'
                      '<span class="tag wine">Quem aparece nesta matéria</span>' + _chips + '</div></div>')
    corpo_path = os.path.join(ROOT, 'import/corpo', p['slug'] + '.html')
    corpo = open(corpo_path).read() if os.path.exists(corpo_path) else f"<p>{p['desc']}</p>"
    # a capa aparecia de novo dentro do texto (herança do Wix): remove a duplicata
    # e herda a legenda real (crédito do fotógrafo) para a foto de abertura
    credito_real = ''
    if p.get('img'):
        _pat_dup = _re.compile(
            r'<figure class="art-img"><img src="' + _re.escape(p['img']) +
            r'"[^>]*>(?:<figcaption>(.*?)</figcaption>)?</figure>\s*', _re.S)
        _mdup = _pat_dup.search(corpo)
        if _mdup:
            # texto puro: safe() escapa na saída (12/10/2026, achado 83)
            _cap = _html.unescape(_re.sub(r'<[^>]+>', '', _mdup.group(1) or '')).strip()
            if _cap:
                credito_real = _cap
            corpo = _pat_dup.sub('', corpo, count=1)
    # sem crédito informado, a capa sai sem crédito (12/10/2026): o
    # "Foto: Divulgação" automático creditava como divulgação até foto de
    # agência e retrato de evento. Quem completa o crédito é a redação.
    cred_capa = p.get('credito') or credito_real or ''
    if cred_capa and _re.match(r'^(foto|imagem)?\s*:?\s*(de\s+)?divulga[çc][ãa]o\.?\s*$', cred_capa, _re.I):
        cred_capa = 'Foto: Divulgação'  # 'Divulgação', 'foto divulgação', 'Foto: de Divulgação' viram um só texto
    _leia_h2, _leia_note = 'Leia também', f"Mais de {_e(p['cat'])}"
    if _eh_opiniao(p) and p.get('tipo') == 'coluna':
        # ao fim de uma coluna, as outras colunas do mesmo colunista
        rel = [x for x in OPINIAO if x.get('tipo') == 'coluna' and x['author'] == p['author'] and x['slug'] != p['slug']][:3]
        _leia_h2, _leia_note = f"Outras colunas de {_e(p['author'])}", (p.get('coluna') or 'Coluna')
        if not rel:
            rel = [x for x in OPINIAO if x['slug'] != p['slug']][:3]
            _leia_h2, _leia_note = 'Mais em Opinião', 'colunas, artigos e editoriais'
    elif _eh_opiniao(p):
        rel = [x for x in OPINIAO if x['slug'] != p['slug']][:3]
        _leia_h2, _leia_note = 'Mais em Opinião', 'colunas, artigos e editoriais'
    else:
        # por afinidade (14/10/2026): pessoas e espetáculo em comum antes da
        # editoria; a nota do bloco diz qual foi o critério que mandou, sem
        # prometer mais do que entrega (revisão de 14/10/2026): "Sobre o mesmo
        # assunto" só com espetáculo ou pessoa-assunto em comum
        rel, _afim = _leia_tambem(p)
        if _afim == 'assunto':
            _leia_note = 'Sobre o mesmo assunto'
        elif _afim == 'nomes':
            _leia_note = 'Com nomes em comum'
    if len(rel) < 3:
        rel += [x for x in MATERIAS if x['slug'] != p['slug'] and x not in rel and (_eh_opiniao(p) or not _eh_opiniao(x))][:3-len(rel)]
    rel_cells = '\n'.join(real_cell(r) for r in rel)
    if _eh_opiniao(p):
        _tags_html = (f'<span class="tag wine">{_selo_opiniao(p)}</span>'
                      f'<a class="tag" href="cat-{_cat_slug(p["cat"])}.html">{_e(p["cat"])}</a>'
                      + ''.join(f'<a class="tag" href="cat-{_cat_slug(c)}.html">{_e(c)}</a>' for c in p.get('cats', []) if c != 'Em Cartaz'))
        if p.get('tipo') == 'editorial':
            _por_html = '<b>Editorial do Foyer</b>'
        else:
            _fn = _funcao_autor(p)
            _por_html = 'por ' + _byline_link(p['author']) + (f', <span class="bl-funcao">{_fn}</span>' if _fn else '')
    else:
        _tags_html = (f'<a class="tag wine" href="cat-{_cat_slug(p["cat"])}.html">{_e(p["cat"])}</a>'
                      + (''.join(f'<a class="tag" href="cat-{_cat_slug(c)}.html">{_e(c)}</a>' for c in p.get('cats', []) if c != 'Em Cartaz') or '<span class="tag">Foyer</span>'))
        _por_html = 'Por ' + _byline_link(p['author'])
    # legenda e crédito só quando existem; sem os dois, sem figcaption vazio
    _capt = ' — '.join(safe(x) for x in (p.get('legenda') or '', cred_capa) if x)
    if _sem_foto_op(p):
        _capa_html = _abre_opiniao(p)
    elif not p.get('img') or p.get('imgDoVideo'):
        # matéria de vídeo: o player abre o texto, e a miniatura do vídeo
        # serve só aos cartões e à prévia de link (12/10/2026)
        _capa_html = ''
    else:
        _capa_html = f'''<figure class="art-cover">
    <span class="ph"><img src="{wiximg(p['img'], 1600)}"{_srcset_capa(p['img'])} alt="{safe(p.get('legenda') or p['title'])}" loading="eager" fetchpriority="high" decoding="async" onerror="this.style.display='none'"></span>
    {f'<figcaption>{_capt}</figcaption>' if _capt else ''}
  </figure>'''
    corpo = _conserta_links(corpo)
    corpo = _tira_videos_fora(corpo)
    return f"""<main id="conteudo" class="wrap">
<article class="art">
  <div class="art-head">
    <div class="tags">
      {_tags_html}
    </div>
    <h1>{_e(p['title'])}</h1>{_dek_html(p)}
    <div class="art-byline">
      <span class="bl-por">{_por_html}</span>
      <span class="bl-quando">{p['date']}{(', às ' + p['hora']) if p.get('hora') else ''} · {_tempo_de_leitura(p)}</span>
      <button class="share-one" type="button" data-share="menu" data-title="{safe(p['title'])}" aria-haspopup="menu" aria-expanded="false">↗ Compartilhar</button>
    </div>{selo_atualizada(p)}
  </div>

  {_capa_html}

  <div class="ad-slot" data-ad-slot="2001" data-ad-formato="artigo"></div>

  <div class="art-body">
{_injeta_ads_materia(_google_meio(_fotos_do_texto(_aspas_curvas(corpo))), p['slug'])}
  </div>
  {_fontes_html(p)}
  {nota_correcao(p)}
  {quem_bloco}
  <div class="art-foot">
    <div class="tags"><span class="tag">{_e(p['cat'])}</span><span class="tag">{_e(p['author'])}</span></div>
    <div class="share-row" role="group" aria-label="Compartilhar">
      <button class="sbtn" data-share="whats" data-title="{safe(p['title'])}">WhatsApp</button>
      <button class="sbtn" data-share="copy" data-title="{safe(p['title'])}">Copiar link</button>
    </div>
    {fonte_pref_html()}
  </div>
  <section class="cv-band" aria-label="Assine a revista">
    <div class="cv-band-txt">
      <b>Gostou desta leitura?</b>
      <span>A revista do FOYER sai toda quinta, às 7h, para assinantes. Aberta a todos só na sexta. De graça.</span>
    </div>
    <button type="button" data-conversa>🎟 Quero a minha</button>
  </section>
</article>

<section>
  <div class="sec-head">
    <h2>{_leia_h2}</h2>
    <span class="note">{_leia_note}</span>
  </div>
  <div class="news-grid three">
{rel_cells}
  </div>
  <div class="ad-slot" data-ad-slot="2003" data-ad-formato="multiplex"></div>
</section>
{_mais_lidas_html(p['slug'])}
</main>
{_elenco_pub()}
"""

# ---------------------------------------------------------------- REVISTA (edições reais)
import html as _html

def _rvesc(s):
    return _html.escape(str(s or ''))

EDICOES = []
_ed_dir = os.path.join(ROOT, 'import/revista/edicoes')
if os.path.isdir(_ed_dir):
    for _f in sorted(os.listdir(_ed_dir)):
        if _f.endswith('.json'):
            try:
                EDICOES.append(_aplica_reservas(_json.load(open(os.path.join(_ed_dir, _f)))))
            except Exception:
                pass
EDICOES.sort(key=lambda e: e.get('numero', 0), reverse=True)
ED_PUB = [e for e in EDICOES if e.get('status') == 'publicada']

_RV_CSS = '''<style>
/* ============ A REVISTA — leitor em formato de página impressa ============ */
.rv-stage{ margin:26px auto 90px; padding:0 14px; --rv-papel:#F6F1E6; }
html[data-theme="dark"] .rv-stage{ --rv-papel:var(--paper); }
/* no desktop largo, a revista abre em página dupla */
.rv-palco{ position:relative; overflow:hidden; }
.rv-book{ position:relative; display:flex; justify-content:center; align-items:stretch;
  perspective:2600px; margin:0; width:max-content; transform-origin:top left; }
.rv-pg{ display:none; border:3px solid var(--ink); background:var(--rv-papel);
  width:720px; height:972px; position:relative; overflow:hidden; animation:rvin .3s ease;
  flex-shrink:0; backface-visibility:hidden; }
.rv-pg.on{ display:flex; flex-direction:column; }
@keyframes rvin{ from{ opacity:0; transform:translateX(16px);} to{ opacity:1; transform:none;} }
/* lado esquerdo e direito da página dupla */
body.rv-duplo .rv-pg.on.pg-l{ border-right-width:1.5px; }
body.rv-duplo .rv-pg.on.pg-r{ border-left-width:1.5px; }
/* sombra da dobra central */
body.rv-duplo .rv-pg.on.pg-l::after{ content:''; position:absolute; top:0; bottom:0; right:0; width:56px;
  background:linear-gradient(270deg, rgba(35,8,5,.16), transparent); pointer-events:none; z-index:8; }
body.rv-duplo .rv-pg.on.pg-r::after{ content:''; position:absolute; top:0; bottom:0; left:0; width:56px;
  background:linear-gradient(90deg, rgba(35,8,5,.13), transparent); pointer-events:none; z-index:8; }
/* grão de papel de revista (sutil; some na impressão) */
.rv-pg::before{ content:''; position:absolute; inset:0; z-index:9; pointer-events:none;
  opacity:.5; mix-blend-mode:multiply;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='240'%3E%3Cfilter id='g'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 0.42 0 0 0 0 0.38 0 0 0 0 0.32 0 0 0 .05 0'/%3E%3C/filter%3E%3Crect width='240' height='240' filter='url(%23g)'/%3E%3C/svg%3E"); }
html[data-theme="dark"] .rv-pg::before{ opacity:.25; }
/* a virada de página */
.rv-pg.vira-sai-dir{ transform-origin:left center; animation:viraSaiDir .24s ease-in forwards; }
.rv-pg.vira-entra-dir{ transform-origin:left center; animation:viraEntraDir .26s ease-out; }
.rv-pg.vira-sai-esq{ transform-origin:right center; animation:viraSaiEsq .24s ease-in forwards; }
.rv-pg.vira-entra-esq{ transform-origin:right center; animation:viraEntraEsq .26s ease-out; }
@keyframes viraSaiDir{ from{ transform:rotateY(0); filter:brightness(1);} to{ transform:rotateY(-88deg); filter:brightness(.72);} }
@keyframes viraEntraDir{ from{ transform:rotateY(88deg); filter:brightness(.72);} to{ transform:rotateY(0); filter:brightness(1);} }
@keyframes viraSaiEsq{ from{ transform:rotateY(0); filter:brightness(1);} to{ transform:rotateY(88deg); filter:brightness(.72);} }
@keyframes viraEntraEsq{ from{ transform:rotateY(-88deg); filter:brightness(.72);} to{ transform:rotateY(0); filter:brightness(1);} }
@media (prefers-reduced-motion:reduce){
  .rv-pg.vira-sai-dir,.rv-pg.vira-entra-dir,.rv-pg.vira-sai-esq,.rv-pg.vira-entra-esq{ animation:none; }
  .rv-pg{ animation:none; } }
/* convite no canto: a pontinha da página dobra ao passar o mouse */
.rv-canto{ position:absolute; right:0; bottom:0; width:64px; height:64px; z-index:11; cursor:pointer;
  background:linear-gradient(315deg, var(--paper-2) 0%, var(--paper-2) 48%, transparent 50%);
  clip-path:polygon(100% 0, 100% 100%, 0 100%); opacity:0; transition:opacity .2s, transform .2s;
  transform:translate(8px,8px); border:0; padding:0; }
.rv-pg:hover .rv-canto{ opacity:.85; transform:none; }
.rv-canto:focus-visible{ opacity:1; transform:none; outline:2px solid var(--gold); }
/* sem mouse (celular), a pontinha fica sempre à vista */
@media (hover:none){ .rv-canto{ opacity:.55; transform:none; } }
/* a espessura: as folhas que faltam (direita) e as já lidas (esquerda) */
.rv-lombo{ position:absolute; top:8px; bottom:8px; width:0; z-index:0; pointer-events:none;
  background:repeating-linear-gradient(90deg, #d5cbb2 0 1px, #f6f1e6 1px 3px);
  border:1px solid var(--ink); border-left:0; transition:width .3s ease; }
.rv-lombo.esq{ right:100%; border:1px solid var(--ink); border-right:0;
  background:repeating-linear-gradient(270deg, #d5cbb2 0 1px, #f6f1e6 1px 3px); }
.rv-lombo.dir{ left:100%; }
html[data-theme="dark"] .rv-lombo{ background:repeating-linear-gradient(90deg, #1c1712 0 1px, #2e2820 1px 3px); }
html[data-theme="dark"] .rv-lombo.esq{ background:repeating-linear-gradient(270deg, #1c1712 0 1px, #2e2820 1px 3px); }
/* a fita marcadora */
.rv-fita{ position:absolute; top:-3px; right:8px; width:16px; height:52px; z-index:12; pointer-events:none;
  background:linear-gradient(180deg, var(--gold) 0%, #b89a55 100%);
  clip-path:polygon(0 0, 100% 0, 100% 100%, 50% 84%, 0 100%);
  box-shadow:0 3px 8px rgba(0,0,0,.3); }
/* o aviso da fita (volta de leitura) */
.rv-toast{ position:fixed; left:50%; bottom:86px; transform:translateX(-50%); z-index:60;
  background:var(--wine); color:var(--gold); border:2px solid var(--gold); padding:12px 20px;
  font-family:var(--mono); font-size:.62rem; letter-spacing:.14em; text-transform:uppercase;
  box-shadow:0 8px 30px rgba(0,0,0,.4); animation:rvToast 4.2s ease forwards; }
@keyframes rvToast{ 0%{ opacity:0; transform:translate(-50%,12px);} 8%{ opacity:1; transform:translate(-50%,0);}
  86%{ opacity:1; } 100%{ opacity:0; } }
/* sala de leitura: só a revista, luz apagada */
body.rv-sala{ background:#17100c; }
body.rv-sala .warn, body.rv-sala nav.main, body.rv-sala .ticker, body.rv-sala footer,
body.rv-sala .band, body.rv-sala .ad-slot, body.rv-sala #ck-bar, body.rv-sala .cookie-bar{ display:none !important; }
body.rv-sala .rv-stage{ margin-top:20px; }
body.rv-sala .rv-lombo{ border-color:#000; }
#rv-sala-sair{ display:none; position:fixed; top:14px; right:14px; z-index:70; border:2px solid var(--gold);
  background:rgba(23,16,12,.85); color:var(--gold); font-family:var(--mono); font-size:.6rem;
  letter-spacing:.14em; text-transform:uppercase; padding:10px 14px; cursor:pointer; }
body.rv-sala #rv-sala-sair{ display:block; }
#rv-sala-sair:hover{ background:var(--gold); color:var(--wine); }
.rv-folio{ position:absolute; left:0; right:0; bottom:0; display:flex; justify-content:space-between;
  align-items:center; padding:10px 62px; border-top:1.5px solid var(--line);
  font-family:var(--mono); font-size:.52rem; letter-spacing:.18em; text-transform:uppercase;
  color:var(--ink-soft); background:var(--rv-papel); z-index:9; }
.rv-folio b{ font-family:var(--didone); font-weight:400; font-size:1.05rem; color:var(--ink); }
.rv-kicker{ display:flex; justify-content:space-between; align-items:center;
  border-bottom:2px solid var(--ink); padding:12px 22px; font-family:var(--mono);
  font-size:.54rem; font-weight:600; letter-spacing:.22em; text-transform:uppercase; }
.rv-kicker .tagz{ background:var(--wine); color:var(--gold); padding:4px 10px; }

/* ---------- CAPA: três zonas numa grade de 24 (cabeçalho, foto, texto) ---------- */
.rv-capa2{ background:var(--rv-papel); }
.rv-capa2 .nameplate{ padding:20px 24px 0; }
.rv-capa2 .nameplate img{ width:100%; display:block; }
.rv-capa2 .linha-ed{ display:flex; justify-content:space-between; align-items:center;
  margin:12px 24px 0; padding:7px 2px; border-top:2px solid var(--ink);
  border-bottom:2px solid var(--ink);
  font-family:var(--mono); font-size:.55rem; font-weight:600;
  letter-spacing:.24em; text-transform:uppercase; color:var(--wine); }
html[data-theme="dark"] .rv-capa2 .linha-ed{ color:var(--gold); border-color:var(--gold); }
.rv-capa2 .moldura{ flex:1; min-height:440px; margin:14px 24px 0; position:relative;
  border:3px solid var(--ink); background:#14100d; }
.rv-capa2 .moldura img{ position:absolute; inset:0; width:100%; height:100%;
  object-fit:cover; object-position:center 25%; }
.rv-capa2 .cred{ position:absolute; right:0; bottom:0; font-family:var(--mono); font-size:.5rem;
  letter-spacing:.14em; text-transform:uppercase; color:#efe8da;
  background:rgba(20,6,3,.72); padding:5px 9px; }
.rv-capa2 .manchete{ padding:16px 24px 0; flex:none; }
/* a manchete da capa é o h1 da edição (12/10/2026); sem herdar o h1 da capa do site */
.rv-capa2 .manchete h1, .rv-capa2 .manchete h2{ font-family:var(--didone); font-weight:400; color:var(--ink); text-transform:none; letter-spacing:normal;
  font-size:2.2rem; line-height:1.03; margin:0; display:-webkit-box;
  -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
.rv-capa2 .faixa{ display:flex; flex-direction:column; justify-content:center; gap:6px;
  margin:14px 24px 0; height:82px; overflow:hidden; padding:8px 2px 6px;
  border-top:1.5px solid var(--line);
  color:var(--ink); font-family:var(--mono); font-size:.56rem; font-weight:600;
  letter-spacing:.12em; text-transform:uppercase; }
.rv-capa2 .faixa .ch{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.rv-capa2 .faixa i{ font-style:normal; color:var(--wine); margin-right:8px; }
.rv-capa2 .rodape-capa{ display:flex; justify-content:space-between; align-items:center;
  margin:0 24px; padding:10px 2px 18px; border-top:2px solid var(--ink);
  color:var(--wine); font-family:var(--mono); font-size:.52rem; letter-spacing:.2em;
  text-transform:uppercase; }
.rv-barcode{ width:74px; height:26px; background:repeating-linear-gradient(90deg,
  var(--wine) 0 2px, transparent 2px 4px, var(--wine) 4px 5px, transparent 5px 8px,
  var(--wine) 8px 11px, transparent 11px 13px); }


/* ---------- SUMÁRIO ---------- */
.rv-sum{ background:var(--rv-papel); }
.rv-sum .cab{ padding:26px 22px 14px; border-bottom:3px solid var(--ink); position:relative; }
.rv-sum .cab h3{ font-family:var(--didone); font-weight:400; font-size:2.6rem; margin:0; line-height:1; }
.rv-sum .cab span{ font-family:var(--mono); font-size:.54rem; letter-spacing:.24em;
  text-transform:uppercase; color:var(--ink-soft); }
.rv-sum .arte{ position:absolute; right:16px; top:14px; width:84px; height:60px;
  border:2px solid var(--ink); opacity:.9; }
.rv-sum ol{ list-style:none; margin:0; padding:8px 0 60px; flex:1; overflow:hidden; }
.rv-sum li{ display:grid; grid-template-columns:60px 1fr; gap:12px; align-items:baseline;
  padding:6px 22px; border-bottom:1px solid var(--line); }
.rv-sum.cheia li{ padding:4px 22px; }
/* a linha do sumário é um atalho: precisa parecer clicável e mostrar o foco */
.rv-sum li[data-ir]{ cursor:pointer; }
.rv-sum li[data-ir]:hover{ background:rgba(206,178,106,.16); }
.rv-sum li[data-ir]:focus-visible{ outline:3px solid var(--gold); outline-offset:-3px; }
.rv-sum.cheia .pt{ font-size:.72rem; }
.rv-sum.cheia .pnum{ font-size:1.2rem; }
.rv-sum .pnum{ font-family:var(--didone); font-size:1.45rem; color:var(--wine); text-align:right; }
html[data-theme="dark"] .rv-sum .pnum{ color:var(--gold); }
.rv-sum .pt{ font-weight:800; text-transform:uppercase; font-size:.8rem; line-height:1.22; }
.rv-sum .ps{ display:block; font-family:var(--mono); font-size:.54rem; letter-spacing:.14em;
  text-transform:uppercase; color:var(--ink-soft); margin-top:3px; }

/* ---------- EDITORIAL ---------- */
.rv-edi{ }
.rv-edi .miolo{ padding:26px 30px 64px; flex:1; overflow:hidden; }
.rv-edi h3{ font-family:var(--didone); font-weight:400; font-size:2rem; line-height:1.05;
  margin:0 0 18px; }
.rv-edi .txt{ column-count:2; column-gap:26px; column-rule:1px solid var(--line);
  font-size:.8rem; line-height:1.75; text-align:justify; hyphens:auto; }
.rv-edi .txt p{ margin:0 0 12px; }
.rv-edi .txt p:first-child::first-letter{ font-family:var(--didone); font-size:3.1em;
  float:left; line-height:.8; padding:4px 8px 0 0; color:var(--wine); }
.rv-edi .miolo{ display:flex; flex-direction:column; }
.rv-edi .arte-edi{ margin-top:18px; width:100%; flex:1; min-height:120px;
  border:2px solid var(--ink); opacity:.9; }
.rv-edi .ass{ font-family:var(--mono); font-size:.6rem; letter-spacing:.18em;
  text-transform:uppercase; margin-top:16px; }

/* ---------- MATÉRIA (a íntegra, quebrada em páginas de tamanho padrão) ---------- */
.rv-mat .foto{ position:relative; aspect-ratio:16/9; flex-shrink:0; border-bottom:3px solid var(--ink); }
.rv-mat .foto img{ width:100%; height:100%; object-fit:cover; object-position:center 22%; }
.rv-mat .foto .cred{ position:absolute; right:0; bottom:0; font-family:var(--mono); font-size:.5rem;
  letter-spacing:.14em; text-transform:uppercase; color:#efe8da;
  background:rgba(20,6,3,.72); padding:5px 9px; z-index:2; }
.rv-mat .foto .cat{ position:absolute; left:0; top:0; background:var(--gold); color:var(--wine);
  font-family:var(--mono); font-size:.56rem; font-weight:700; letter-spacing:.22em;
  text-transform:uppercase; padding:7px 14px; border-right:2px solid var(--ink);
  border-bottom:2px solid var(--ink); }
.rv-mat .miolo{ padding:20px 26px 64px; flex:1; display:flex; flex-direction:column; overflow:hidden; }
.rv-mat .cont-tit{ font-family:var(--mono); font-size:.6rem; font-weight:700; letter-spacing:.18em;
  text-transform:uppercase; color:var(--wine); border-bottom:2px solid var(--gold);
  padding-bottom:8px; margin:0 0 14px; }
html[data-theme="dark"] .rv-mat .cont-tit{ color:var(--gold); }
.rv-mat.aperta .txt{ font-size:.82rem; line-height:1.7; }
.rv-mat.aperta2 .txt{ font-size:.8rem; line-height:1.64; }
.rv-mat .arte-fim{ display:none; }
.rv-mat.compl .arte-fim{ display:block; flex:1; min-height:110px; width:100%;
  border:2px solid var(--ink); opacity:.9; margin:16px 0 4px; }
.rv-mat .segue{ margin-top:auto; padding-top:12px; font-family:var(--mono); font-size:.56rem;
  letter-spacing:.16em; text-transform:uppercase; color:var(--ink-soft); }
.rv-mat h3{ font-family:var(--didone); font-weight:400; font-size:1.85rem;
  line-height:1.02; margin:0 0 10px; }
.rv-mat .linhafina{ font-size:.92rem; line-height:1.5; color:var(--ink);
  border-left:4px solid var(--gold); padding-left:12px; margin:0 0 14px; }
.rv-mat .olho{ font-style:italic; font-size:.88rem; line-height:1.65; color:var(--ink-soft);
  margin:0 0 14px; }
.rv-mat .txt{ font-size:.84rem; line-height:1.78; text-align:justify; hyphens:auto; }
.rv-mat .txt p{ margin:0 0 12px; }
.rv-mat:not(.cont) .txt > p:first-child::first-letter{ font-family:var(--didone); font-size:3em;
  float:left; line-height:.8; padding:3px 7px 0 0; color:var(--wine); }
.rv-mat .txt h2{ font-family:var(--didone); font-weight:400; font-size:1.4rem;
  margin:20px 0 8px; line-height:1.1; text-align:left; }
/* a Abril Fatface não tem negrito: strong dentro de título viraria falso-bold */
.rv-mat .txt h2 strong, .rv-mat .txt h2 b, .rv-mat h3 strong, .rv-mat h3 b{ font-weight:400; }
.rv-mat .txt figure{ margin:16px 0; }
.rv-mat .txt img{ max-width:100%; height:auto; display:block; border:2px solid var(--ink); }
.rv-mat .txt figcaption{ font-family:var(--mono); font-size:.54rem; letter-spacing:.14em;
  text-transform:uppercase; color:var(--ink-soft); margin-top:6px; }
.rv-mat .txt blockquote{ border-left:4px solid var(--gold); margin:14px 0;
  padding:4px 0 4px 14px; font-style:italic; font-size:.9rem; }
/* a meia página vendida: o pé da última página da matéria, sempre rotulada.
   Ela sangra até a borda do papel (os -26px anulam a margem da coluna de
   texto), então tem a MESMA LARGURA da página inteira e METADE da altura:
   714×448 contra 714×896. É o que o nome promete ao anunciante. */
.rv-mat .rv-meia{ margin:auto -26px 0; border-top:2px solid var(--ink);
  border-bottom:2px solid var(--ink); padding:10px 0 12px; }
.rv-mat .rv-meia em{ display:block; font-style:normal; font-family:var(--mono); font-size:.5rem;
  font-weight:700; letter-spacing:.22em; text-transform:uppercase; color:var(--ink-soft);
  margin-bottom:8px; padding:0 26px; }
.rv-mat .rv-meia img{ display:block; width:100%; height:448px; object-fit:contain; }
.rv-mat .rv-meia span{ display:block; font-size:.74rem; color:var(--ink-soft); margin-top:6px; padding:0 26px; }
.rv-mat .leia{ margin-top:auto; padding-top:12px; }
/* com publicidade no pé, o botão anda junto com ela: nada de vão no meio da página */
.rv-mat .rv-meia + .leia{ margin-top:0; }
.rv-mat .leia a{ display:inline-block; border:2px solid var(--wine); background:var(--wine);
  color:var(--gold); text-decoration:none; font-family:var(--mono); font-weight:600;
  font-size:.56rem; letter-spacing:.18em; text-transform:uppercase; padding:10px 16px; }
.rv-mat .leia a:hover{ background:var(--gold); color:var(--wine); }

/* ---------- NA TELA (programas da semana) ---------- */
.rv-tela{ background:var(--wine); color:var(--paper); }
.rv-tela .cab{ padding:24px 22px 12px; border-bottom:2px solid var(--gold); }
.rv-tela .cab em{ display:block; font-style:normal; font-family:var(--mono); font-size:.54rem;
  letter-spacing:.3em; text-transform:uppercase; color:var(--gold); }
.rv-tela .cab h3{ font-family:var(--didone); font-weight:400; color:var(--gold);
  font-size:2.4rem; margin:4px 0 0; line-height:1; }
.rv-tela .grade{ flex:1; overflow:hidden; display:grid; grid-template-columns:1fr 1fr;
  gap:12px; padding:16px 22px 60px; align-content:start; }
.rv-tela .ep{ border:2px solid var(--gold); text-decoration:none; color:var(--paper);
  background:rgba(0,0,0,.25); display:block; }
.rv-tela .ep img{ width:100%; aspect-ratio:16/9; object-fit:cover; display:block;
  border-bottom:2px solid var(--gold); }
.rv-tela .ep .pr{ font-family:var(--mono); font-size:.5rem; font-weight:700;
  letter-spacing:.18em; text-transform:uppercase; color:var(--gold); padding:8px 10px 2px; display:block; }
.rv-tela .ep .tt{ font-size:.68rem; font-weight:700; line-height:1.3; padding:0 10px 10px; display:block; }
.rv-tela .ep:hover{ background:rgba(206,178,106,.15); }
.rv-tela .canal-cta{ padding:0 22px 54px; }
.rv-tela .canal-cta a{ display:inline-block; border:2px solid var(--gold); color:var(--gold);
  text-decoration:none; font-family:var(--mono); font-size:.58rem; font-weight:700;
  letter-spacing:.2em; text-transform:uppercase; padding:11px 18px; }
.rv-tela .canal-cta a:hover{ background:var(--gold); color:var(--wine); }
.rv-tela .rv-folio{ background:var(--wine); color:var(--gold); border-top-color:var(--gold); }
.rv-tela .rv-folio b{ color:var(--gold); }
/* semana curta: até 3 episódios ganham cartão horizontal com a capa INTEIRA */
.rv-tela .ep .mt{ display:contents; }
.rv-tela .grade.poucos{ grid-template-columns:1fr; align-content:center; gap:16px; }
.rv-tela .grade.poucos .ep{ display:flex; align-items:stretch; }
.rv-tela .grade.poucos .ep img{ width:300px; height:auto; aspect-ratio:16/9; object-fit:cover;
  flex-shrink:0; border-right:2px solid var(--gold); }
.rv-tela .grade.poucos .ep .mt{ display:flex; flex-direction:column; justify-content:center;
  gap:7px; padding:12px 18px; }
.rv-tela .grade.poucos .ep .pr{ font-size:.56rem; padding:0; }
.rv-tela .grade.poucos .ep .tt{ font-size:.92rem; line-height:1.35; padding:0; }
/* thumb que não carrega mostra o pano da casa, não um ícone quebrado */
.rv-tela .ep img{ background:linear-gradient(135deg, #3a0b07 0 40%, #5a1610 40% 60%, #3a0b07 60%);
  color:transparent; }

/* ---------- PROGRAMA DE SALA (o playbill da estreia) ---------- */
.rv-prog{ background:var(--rv-papel); }
.rv-prog .borda{ flex:1; margin:18px; border:3px double var(--gold); outline:1px solid var(--gold);
  outline-offset:-9px; padding:26px 28px 60px; display:flex; flex-direction:column; overflow:hidden; }
.rv-prog em.rot{ font-style:normal; font-family:var(--mono); font-size:.54rem; letter-spacing:.3em;
  text-transform:uppercase; color:var(--wine); text-align:center; }
html[data-theme="dark"] .rv-prog em.rot{ color:var(--gold); }
.rv-prog h3{ font-family:var(--didone); font-weight:400; font-size:2rem; line-height:1.05;
  text-align:center; margin:10px 0 4px; }
.rv-prog .sub{ text-align:center; font-size:.85rem; color:var(--ink-soft); margin:0 0 6px; }
.rv-prog .sinopse{ text-align:center; font-style:italic; font-size:.86rem; line-height:1.6;
  color:var(--ink-soft); max-width:440px; margin:10px auto 4px; }
.rv-prog .colunas{ margin-bottom:auto; }
.rv-prog .colunas{ display:grid; grid-template-columns:1fr 1fr; gap:0 26px; margin-top:14px; }
.rv-prog h4{ font-family:var(--mono); font-size:.56rem; font-weight:700; letter-spacing:.2em;
  text-transform:uppercase; color:var(--wine); border-bottom:2px solid var(--gold);
  padding-bottom:5px; margin:10px 0 8px; }
html[data-theme="dark"] .rv-prog h4{ color:var(--gold); }
.rv-prog ul{ list-style:none; margin:0; padding:0; }
.rv-prog .elenco li{ padding:4px 0; font-size:.8rem; border-bottom:1px dotted rgba(78,15,9,.25); }
.rv-prog .elenco li i{ font-style:normal; color:var(--ink-soft); display:block; font-size:.68rem; }
.rv-prog .fichat li{ display:flex; justify-content:space-between; gap:10px; padding:4px 0;
  font-size:.74rem; border-bottom:1px dotted rgba(78,15,9,.25); }
.rv-prog .fichat em{ font-style:normal; color:var(--ink-soft); flex-shrink:0; }
.rv-prog .fichat span{ text-align:right; font-weight:600; }
.rv-prog .serv{ margin-top:auto; padding-top:14px; text-align:center; font-family:var(--mono);
  font-size:.6rem; letter-spacing:.08em; color:var(--ink-soft); }

/* ---------- CARTAS DA PLATEIA ---------- */
.rv-cartas .cab{ padding:24px 22px 12px; border-bottom:3px solid var(--ink); }
.rv-cartas .cab em{ display:block; font-style:normal; font-family:var(--mono); font-size:.54rem;
  letter-spacing:.26em; text-transform:uppercase; color:var(--wine); }
html[data-theme="dark"] .rv-cartas .cab em{ color:var(--gold); }
.rv-cartas .cab h3{ font-family:var(--didone); font-weight:400; font-size:2.3rem; margin:4px 0 0; line-height:1; }
.rv-cartas .lista{ flex:1; padding:16px 22px; display:flex; flex-direction:column; gap:14px; overflow:hidden; }
.rv-cartas .carta{ border-left:4px solid var(--gold); padding:8px 0 8px 16px; }
.rv-cartas .carta .tx{ font-size:.85rem; line-height:1.7; margin:0; }
.rv-cartas .carta .ass{ font-family:var(--mono); font-size:.56rem; font-weight:700; letter-spacing:.16em;
  text-transform:uppercase; color:var(--wine); margin:8px 0 0; }
html[data-theme="dark"] .rv-cartas .carta .ass{ color:var(--gold); }
.rv-cartas .carta .resp{ margin:8px 0 0; padding:8px 12px; background:rgba(206,178,106,.14);
  font-size:.78rem; line-height:1.6; }
.rv-cartas .carta .resp span{ display:block; font-family:var(--mono); font-size:.52rem;
  letter-spacing:.2em; text-transform:uppercase; color:var(--ink-soft); margin-top:4px; }
.rv-cartas .convite{ margin:0 22px 54px; padding-top:10px; border-top:2px solid var(--ink);
  font-family:var(--mono); font-size:.58rem; letter-spacing:.06em; color:var(--ink-soft); }

/* ---------- TRÊS PERGUNTAS (exclusiva da revista) ---------- */
.rv-3p .miolo{ flex:1; padding:20px 28px 60px; display:flex; flex-direction:column; overflow:hidden; }
.rv-3p em.rot{ font-style:normal; font-family:var(--mono); font-size:.56rem; letter-spacing:.3em;
  text-transform:uppercase; color:var(--wine); }
html[data-theme="dark"] .rv-3p em.rot{ color:var(--gold); }
.rv-3p h3{ font-family:var(--didone); font-weight:400; font-size:2.4rem; line-height:1; margin:6px 0 4px; }
.rv-3p .quem{ font-size:.85rem; color:var(--ink-soft); margin:0 0 14px; }
.rv-3p .par{ margin-bottom:14px; }
.rv-3p .pp{ font-family:var(--didone); font-size:1.15rem; line-height:1.25; margin:0 0 6px; color:var(--wine); }
html[data-theme="dark"] .rv-3p .pp{ color:var(--gold); }
.rv-3p .pp b{ font-weight:400; color:var(--gold); margin-right:4px; }
.rv-3p .rr{ font-size:.88rem; line-height:1.7; margin:0; border-left:3px solid var(--gold); padding-left:14px; }
.rv-3p .nota{ margin-top:auto; padding-top:12px; font-family:var(--mono); font-size:.54rem;
  letter-spacing:.1em; color:var(--ink-soft); }

/* ---------- O BILHETE DA SEMANA (abre a agenda) ---------- */
.rv-bsem{ display:flex; align-items:stretch; margin:14px 22px 4px; position:relative;
  border:2px dashed var(--wine); background:rgba(206,178,106,.1); }
.rv-bsem .bs-esq{ flex:1; padding:12px 16px; display:flex; flex-direction:column; gap:3px; }
.rv-bsem .bs-esq em{ font-style:normal; font-family:var(--mono); font-size:.5rem; letter-spacing:.26em;
  text-transform:uppercase; color:var(--wine); }
html[data-theme="dark"] .rv-bsem .bs-esq em{ color:var(--gold); }
.rv-bsem .bs-esq b{ font-family:var(--didone); font-weight:400; font-size:1.2rem; line-height:1.1; }
.rv-bsem .bs-esq span{ font-family:var(--mono); font-size:.58rem; color:var(--ink-soft); }
.rv-bsem .bs-esq i{ font-style:italic; font-size:.74rem; line-height:1.45; color:var(--ink-soft); margin-top:2px; }
.rv-bsem .bs-dir{ display:flex; flex-direction:column; align-items:center; justify-content:center; gap:2px;
  padding:10px 14px; border-left:2px dashed var(--wine); min-width:96px; text-align:center; }
.rv-bsem .bs-dir em{ font-style:normal; font-family:var(--mono); font-size:.48rem; letter-spacing:.2em;
  text-transform:uppercase; color:var(--ink-soft); }
.rv-bsem .bs-dir strong{ font-family:var(--mono); font-size:.6rem; letter-spacing:.14em;
  text-transform:uppercase; color:var(--wine); }
html[data-theme="dark"] .rv-bsem .bs-dir strong{ color:var(--gold); }

/* ---------- ANUNCIE (expediente) ---------- */
.rv-exp .anuncie{ margin-top:18px; border:2px solid var(--wine); padding:12px 14px; }
.rv-exp .anuncie em{ display:block; font-style:normal; font-family:var(--mono); font-size:.56rem;
  font-weight:700; letter-spacing:.24em; text-transform:uppercase; color:var(--wine); margin-bottom:5px; }
html[data-theme="dark"] .rv-exp .anuncie{ border-color:var(--gold); }
html[data-theme="dark"] .rv-exp .anuncie em{ color:var(--gold); }
.rv-exp .anuncie p{ margin:0; font-size:.72rem; line-height:1.55; }
.rv-exp .anuncie a{ color:var(--wine); font-weight:700; }
html[data-theme="dark"] .rv-exp .anuncie a{ color:var(--gold); }

/* ---------- AGENDA DA SEMANA ---------- */
.rv-agd .cab{ padding:24px 22px 12px; border-bottom:3px solid var(--ink); }
.rv-agd .cab em{ display:block; font-style:normal; font-family:var(--mono); font-size:.54rem;
  letter-spacing:.3em; text-transform:uppercase; color:var(--wine); }
html[data-theme="dark"] .rv-agd .cab em{ color:var(--gold); }
.rv-agd .cab h3{ font-family:var(--didone); font-weight:400; font-size:2.3rem; margin:4px 0 0; line-height:1; }
.rv-agd .cab h3 .cid{ display:block; color:var(--wine); font-size:1.5rem; margin-top:2px; }
html[data-theme="dark"] .rv-agd .cab h3 .cid{ color:var(--gold); }
.rv-agd .lista{ flex:1; overflow:hidden; padding:6px 0 60px; }
.rv-agd .ag-item{ display:grid; grid-template-columns:74px 1fr; gap:14px; align-items:center;
  padding:12px 22px; border-bottom:1px solid var(--line); text-decoration:none; color:var(--ink); }
.rv-agd .ag-item:hover{ background:var(--paper-2); }
.rv-agd .ag-dia{ font-family:var(--didone); font-size:1.35rem; color:var(--wine); text-align:right;
  border-right:3px solid var(--gold); padding-right:12px; }
html[data-theme="dark"] .rv-agd .ag-dia{ color:var(--gold); }
.rv-agd .ag-oq b{ display:block; font-size:.85rem; line-height:1.3; font-weight:800; }
.rv-agd .ag-item.cur{ align-items:start; }
.rv-agd .ag-item.cur .ag-dia{ font-size:.98rem; line-height:1.25; padding-top:2px; }
.rv-agd .ag-oq i{ display:block; font-style:normal; font-size:.76rem; line-height:1.5;
  color:var(--ink-soft); margin-top:3px; }
.rv-agd .ag-oq small{ display:block; font-family:var(--mono); font-size:.56rem; letter-spacing:.08em;
  text-transform:uppercase; color:var(--ink-soft); margin-top:3px; }
.rv-agd .ag-vazio{ padding:22px; font-size:.9rem; color:var(--ink-soft); }
.rv-agd .ag-cta{ padding:10px 22px 54px; }
.rv-agd .ag-cta a{ display:inline-block; border:2px solid var(--wine); color:var(--wine);
  text-decoration:none; font-family:var(--mono); font-size:.58rem; font-weight:700;
  letter-spacing:.2em; text-transform:uppercase; padding:11px 16px; }
.rv-agd .ag-cta a:hover{ background:var(--wine); color:var(--gold); }

/* ---------- ENTRE MESTRES (frase célebre) ---------- */
/* o ator sob o refletor cobre a página como marca d'água; a frase, legível, por cima */
.rv-mestre .fundo{ position:absolute; inset:0; width:100%; height:100%; opacity:.2;
  z-index:0; pointer-events:none; }
.rv-mestre .rv-kicker, .rv-mestre .miolo, .rv-mestre .rv-folio{ position:relative; z-index:1; }
.rv-mestre .miolo{ flex:1; display:flex; flex-direction:column; align-items:center;
  justify-content:center; text-align:center; padding:6% 9% 64px; }
.rv-mestre .aspa{ font-family:var(--didone); font-size:6.5rem; line-height:.55; color:var(--gold); }
.rv-mestre .fr{ font-family:var(--didone); font-weight:400; font-size:clamp(1.5rem,4.6vw,2.4rem);
  line-height:1.16; margin-top:8px; }
.rv-mestre .au{ font-family:var(--mono); font-size:.64rem; font-weight:700; letter-spacing:.24em;
  text-transform:uppercase; color:var(--wine); margin-top:26px; }
html[data-theme="dark"] .rv-mestre .au{ color:var(--gold); }
.rv-mestre .bio{ font-size:.8rem; color:var(--ink-soft); margin-top:6px; }

/* ---------- CITAÇÃO ---------- */
.rv-cit{ background:var(--wine); color:var(--gold); align-items:center; justify-content:center;
  text-align:center; padding:8% 9%; }
.rv-cit .aspa{ font-family:var(--didone); font-size:7rem; line-height:.6; opacity:.5; }
.rv-cit .fr{ font-family:var(--didone); font-size:2.2rem; line-height:1.14; }
.rv-cit .au{ font-family:var(--mono); font-size:.58rem; letter-spacing:.22em;
  text-transform:uppercase; margin-top:26px; color:var(--paper); }
.rv-cit .arte{ width:120px; height:80px; border:2px solid var(--gold); margin-top:30px; opacity:.85; }

/* ---------- CARTAZ / PATROCÍNIO ---------- */
.rv-cartaz{ }
.rv-cartaz img{ flex:1; width:100%; object-fit:contain; background:var(--paper-2); min-height:0; }
.rv-cartaz .rv-leg{ padding:12px 22px 42px; border-top:2px solid var(--ink);
  font-family:var(--mono); font-size:.6rem; letter-spacing:.14em; text-transform:uppercase; }
.rv-pat{ outline:8px double var(--gold); outline-offset:-16px; }
/* o bilhete do leitor: cupom destacável dentro do anúncio */
.rv-bilhete{ display:flex; align-items:stretch; margin:0 18px 12px; position:relative;
  border:2px dashed var(--wine); background:var(--paper); }
.rv-bilhete::before{ content:'✂'; position:absolute; top:-13px; left:16px; color:var(--wine);
  background:var(--paper); padding:0 5px; font-size:.85rem; }
.rv-bilhete .rb-esq{ flex:1; padding:14px 16px; display:flex; flex-direction:column; gap:3px; }
.rv-bilhete .rb-esq b{ font-family:var(--didone); font-weight:400; font-size:1.15rem; line-height:1.1; }
.rv-bilhete .rb-esq span{ font-size:.72rem; color:var(--ink-soft); line-height:1.45; }
.rv-bilhete .rb-esq i{ font-style:normal; font-family:var(--mono); font-size:.54rem;
  letter-spacing:.14em; text-transform:uppercase; color:var(--ink-soft); margin-top:3px; }
.rv-bilhete .rb-dir{ display:flex; flex-direction:column; align-items:center; justify-content:center;
  gap:2px; padding:12px 18px; border:0; border-left:2px dashed var(--wine); background:rgba(206,178,106,.16);
  min-width:132px; text-align:center; color:inherit; cursor:pointer; }
.rv-bilhete .rb-dir:hover{ background:rgba(206,178,106,.3); }
.rv-bilhete .rb-dir em{ font-style:normal; font-family:var(--mono); font-size:.5rem;
  letter-spacing:.26em; text-transform:uppercase; color:var(--wine); }
html[data-theme="dark"] .rv-bilhete .rb-dir em{ color:var(--gold); }
.rv-bilhete .rb-dir strong{ font-family:var(--mono); font-weight:700; font-size:1.05rem;
  letter-spacing:.08em; }

/* ---------- EXPEDIENTE ---------- */
.rv-exp .miolo{ padding:26px 30px 64px; flex:1; overflow:hidden; }
.rv-exp img{ width:120px; margin-bottom:18px; }
.rv-exp img.only-dark{ display:none; }
:root[data-theme="dark"] .rv-exp img.only-light{ display:none; }
:root[data-theme="dark"] .rv-exp img.only-dark{ display:inline-block; }
.rv-exp h4{ font-family:var(--mono); font-size:.56rem; letter-spacing:.24em;
  text-transform:uppercase; color:var(--ink-soft); margin:18px 0 6px; border-bottom:1px solid var(--line);
  padding-bottom:4px; }
.rv-exp ul{ list-style:none; margin:0; padding:0; line-height:2; font-size:.82rem; }
.rv-exp p{ font-size:.72rem; line-height:1.8; color:var(--ink-soft); }

/* ---------- PÁGINA LIVRE / EXCLUSIVA ---------- */
.rv-livre .miolo{ padding:24px 28px 64px; flex:1; overflow:hidden; }
.rv-livre h3{ font-family:var(--didone); font-weight:400; font-size:1.9rem; line-height:1.05; margin:0 0 12px; }
.rv-livre .txt{ column-count:2; column-gap:24px; column-rule:1px solid var(--line);
  font-size:.78rem; line-height:1.72; text-align:justify; hyphens:auto; }
.rv-livre .txt p{ margin:0 0 11px; }

/* ---------- RECORTES DA SEMANA ---------- */
.rv-rec .cab{ padding:24px 22px 12px; border-bottom:3px solid var(--ink); }
.rv-rec .cab em{ display:block; font-style:normal; font-family:var(--mono); font-size:.54rem;
  letter-spacing:.3em; text-transform:uppercase; color:var(--wine); }
html[data-theme="dark"] .rv-rec .cab em{ color:var(--gold); }
.rv-rec .cab h3{ font-family:var(--didone); font-weight:400; font-size:2.3rem; margin:4px 0 0; line-height:1; }
.rv-rec .mural{ flex:1; overflow:hidden; padding:22px 26px 64px; display:flex; flex-direction:column;
  gap:18px; justify-content:center; }
.rv-rec .rec{ position:relative; background:#f6f0e2; border:1px solid #d8cdb4; padding:18px 20px 14px;
  box-shadow:2px 3px 10px rgba(35,8,5,.14); max-width:92%; }
html[data-theme="dark"] .rv-rec .rec{ background:#241e16; border-color:#3a3226; }
.rv-rec .rec:nth-child(odd){ transform:rotate(-1.2deg); align-self:flex-start; }
.rv-rec .rec:nth-child(even){ transform:rotate(1deg); align-self:flex-end; }
.rv-rec .rec::before{ content:''; position:absolute; top:-9px; left:50%; transform:translateX(-50%) rotate(-2deg);
  width:74px; height:18px; background:rgba(206,178,106,.4); border:1px solid rgba(158,132,72,.35); }
.rv-rec .rec .fr{ font-family:var(--didone); font-size:1.02rem; line-height:1.34; }
.rv-rec .rec .fr::before{ content:'“'; color:var(--wine); }
.rv-rec .rec .fr::after{ content:'”'; color:var(--wine); }
html[data-theme="dark"] .rv-rec .rec .fr::before, html[data-theme="dark"] .rv-rec .rec .fr::after{ color:var(--gold); }
.rv-rec .rec .qm{ margin-top:8px; font-family:var(--mono); font-size:.55rem; font-weight:700;
  letter-spacing:.14em; text-transform:uppercase; color:var(--wine); }
html[data-theme="dark"] .rv-rec .rec .qm{ color:var(--gold); }
.rv-rec .rec .qm i{ font-style:normal; font-weight:400; color:var(--ink-soft); display:block; margin-top:2px; }
.rv-rec .rec a{ color:inherit; text-decoration:none; }

/* ---------- CONTRACAPA ---------- */
.rv-back{ background:var(--wine); color:var(--paper); }
.rv-back .miolo{ flex:1; display:flex; flex-direction:column; padding:30px 30px 20px; }
.rv-back em.rot{ font-style:normal; font-family:var(--mono); font-size:.56rem; letter-spacing:.3em;
  text-transform:uppercase; color:var(--gold); }
.rv-back h3{ font-family:var(--didone); font-weight:400; color:var(--gold); font-size:2.2rem;
  line-height:1.02; margin:6px 0 18px; }
.rv-back ul.prox{ list-style:none; margin:0; padding:0; }
.rv-back ul.prox li{ padding:10px 0; border-bottom:1px solid rgba(206,178,106,.35);
  font-size:.9rem; line-height:1.4; }
.rv-back ul.prox li::before{ content:'✦ '; color:var(--gold); }
/* a citação é o centro da contracapa: didone grande entre filetes dourados */
.rv-back .desp{ margin-top:auto; margin-bottom:auto; text-align:center; padding:28px 10px; }
.rv-back .desp::before, .rv-back .desp::after{ content:''; display:block; width:120px; height:2px;
  background:var(--gold); margin:0 auto; }
.rv-back .desp::before{ margin-bottom:22px; }
.rv-back .desp::after{ margin-top:22px; }
.rv-back .desp .fr{ font-family:var(--didone); font-size:2.5rem; line-height:1.14; color:var(--paper); }
.rv-back .desp .au{ font-family:var(--mono); font-size:.56rem; letter-spacing:.22em; text-transform:uppercase;
  color:var(--gold); margin-top:16px; }
.rv-back .rodape{ display:flex; justify-content:space-between; align-items:center; margin-top:22px;
  padding-top:14px; border-top:2px solid var(--gold); font-family:var(--mono); font-size:.52rem;
  letter-spacing:.2em; text-transform:uppercase; color:var(--gold); }
.rv-back .rodape img{ height:34px; }

/* as quinas de virar página: voltar na ponta esquerda, avançar na direita */
.rv-quina{ position:absolute; bottom:6px; z-index:12; width:44px; height:44px;
  border:0; background:none; color:var(--ink-soft); cursor:pointer;
  font-size:.8rem; line-height:1; display:flex; align-items:center; justify-content:center;
  transition:color .15s, transform .12s; }
/* devolve às setas o tamanho que a escala da folha tirou delas: 44px de dedo
   continuam 44px na tela, em qualquer celular */
.rv-quina{ transform:scale(calc(1 / var(--rv-f, 1))); }
.rv-quina.esq{ transform-origin:left bottom; }
.rv-quina.dir{ transform-origin:right bottom; }
.rv-quina:hover{ color:var(--wine); }
.rv-quina:focus-visible{ outline:3px solid var(--gold); }
.rv-quina.esq{ left:10px; }
.rv-quina.dir{ right:10px; }
.rv-quina[hidden]{ display:none; }
/* A tarja de cookies é presa no fim da tela e passa por cima de tudo. Ela
   cobria exatamente estas duas setas: o leitor de primeira viagem abria a
   revista e não conseguia virar a página. Enquanto a tarja está no ar, as
   setas (e a barra de navegação da revista) sobem a altura dela. */
html.tem-aviso .rv-quina{ bottom:calc(6px + var(--aviso-alt, 0px)); }
html.tem-aviso .rv-nav{ bottom:calc(14px + var(--aviso-alt, 0px)); }
html[data-theme="dark"] .rv-quina{ color:var(--gold); }
@media print{ .rv-quina{ display:none !important; } }

/* ---------- A CORTINA (janela do assinante) ---------- */
.rv-cortina{ position:fixed; inset:0; z-index:210; display:flex; align-items:center;
  justify-content:center; padding:18px;
  background:
    radial-gradient(140% 90% at 50% -20%, rgba(0,0,0,.35), transparent 60%),
    repeating-linear-gradient(90deg, #4E0F09 0 46px, #3a0b06 46px 92px);
  animation:ctFundo .3s ease; }
@keyframes ctFundo{ from{ opacity:0; } }
.rv-cortina[hidden]{ display:none; }
.ct-caixa{ width:min(540px, 100%); background:var(--paper); border:3px solid var(--ink);
  box-shadow:0 26px 80px rgba(0,0,0,.55); padding:34px 36px 26px; display:flex;
  flex-direction:column; gap:12px; animation:ctSobe .34s ease; }
@keyframes ctSobe{ from{ opacity:0; transform:translateY(16px); } }
@media (prefers-reduced-motion:reduce){ .rv-cortina, .ct-caixa{ animation:none; } }
.ct-rot{ font-family:var(--mono); font-size:.6rem; letter-spacing:.24em; text-transform:uppercase;
  color:var(--wine); }
.ct-caixa h3{ font-family:var(--didone); font-weight:400; font-size:clamp(1.4rem,4vw,1.9rem);
  line-height:1.08; margin:0; }
.ct-caixa p{ margin:0; font-size:.9rem; line-height:1.55; color:var(--ink-soft); }
.ct-ja label{ display:block; font-family:var(--mono); font-size:.58rem; letter-spacing:.16em;
  text-transform:uppercase; color:var(--ink-soft); margin-bottom:6px; }
.ct-linha{ display:flex; gap:8px; }
.ct-linha input{ flex:1; border:2px solid var(--ink); background:var(--paper); color:var(--ink);
  font-family:var(--sans); font-size:.9rem; padding:11px 12px; min-width:0; }
.ct-linha input:focus{ outline:2px solid var(--gold); outline-offset:-2px; }
.ct-linha button{ border:2px solid var(--ink); background:var(--ink); color:var(--gold);
  font-family:var(--mono); font-weight:700; font-size:.64rem; letter-spacing:.14em;
  text-transform:uppercase; padding:11px 18px; cursor:pointer; }
.ct-linha button:hover{ background:var(--wine); border-color:var(--wine); }
.ct-erro{ font-family:var(--mono); font-size:.6rem; color:var(--wine); min-height:1em; }
.ct-ou{ display:flex; align-items:center; gap:10px; color:var(--ink-soft);
  font-family:var(--mono); font-size:.56rem; letter-spacing:.2em; text-transform:uppercase; }
.ct-ou::before, .ct-ou::after{ content:''; flex:1; border-top:1px solid var(--line); }
.ct-assinar{ border:2px solid var(--wine); background:var(--wine); color:var(--gold); cursor:pointer;
  font-family:var(--mono); font-weight:700; font-size:.7rem; letter-spacing:.16em;
  text-transform:uppercase; padding:15px; transition:transform .15s; }
.ct-assinar:hover{ transform:translateY(-2px); background:var(--ink); border-color:var(--ink); }
.ct-voltar{ border:0; background:none; color:var(--ink-soft); cursor:pointer; align-self:center;
  font-family:var(--mono); font-size:.6rem; letter-spacing:.12em; text-transform:uppercase; padding:4px; }
.ct-voltar:hover{ color:var(--wine); }

/* ---------- NAVEGAÇÃO ---------- */
/* na capa o painel não pode cobrir as chamadas. Antes ele ficava apagado
   (25%) e voltava inteiro ao passar o mouse; no celular isso já tinha caído
   em 12/10/2026, porque os botões pareciam desativados */
/* (12/10/2026, conferência) no computador o painel apagado (25%) flutuava sobre
   a segunda linha da manchete da capa, e os três controles ficavam abaixo de
   2:1 de contraste. Na capa ele deixa de flutuar: fica inteiro, no seu lugar
   abaixo da revista, e não cobre nada; da página 2 em diante volta a
   acompanhar a tela */
@media (hover:hover){
  html.rv-na-capa .rv-nav{ position:static; }
}
.rv-nav{ position:sticky; bottom:14px; display:flex; justify-content:center; gap:8px;
  transition:opacity .25s;
  width:max-content; max-width:100%; margin:18px auto 0; padding:8px;
  background:var(--paper); border:2px solid var(--ink); box-shadow:0 6px 22px rgba(0,0,0,.22); }
.rv-nav button{ border:2px solid var(--ink); background:var(--paper); color:var(--ink); cursor:pointer;
  font-family:var(--mono); font-weight:600; font-size:.64rem; letter-spacing:.12em;
  text-transform:uppercase; padding:12px 16px; }
.rv-nav button:hover{ background:var(--ink); color:var(--gold); }
.rv-nav .ct{ border:2px solid var(--ink); background:var(--gold); color:var(--wine);
  font-family:var(--mono); font-weight:600; font-size:.64rem; letter-spacing:.12em; padding:12px 14px; }
@media (max-width:560px){
  .rv-edi .txt, .rv-livre .txt{ column-count:1; }
}
@media print{
  /* no papel, as mesmas páginas da tela: 720x972, uma por folha */
  .rv-book{ display:block !important; perspective:none !important; transform:none !important; }
  .rv-palco{ height:auto !important; }
  .rv-stage{ max-width:100% !important; margin:0 !important; padding:0 !important; }
  .rv-pg{ display:flex !important; flex-direction:column !important; page-break-after:always;
    break-inside:avoid; width:720px !important; height:972px !important; margin:0 auto;
    transform:none !important; animation:none !important; position:relative; }
  body.rv-em-janela .rv-pg{ display:none !important; }
  body.rv-em-janela .rv-pg.rv-amostra{ display:flex !important; }
  .rv-pg::before{ display:none; }
  .rv-nav, nav.main, .ticker, footer, .warn, .rv-lombo, .rv-fita, .rv-canto,
  #rv-sala-sair, .rv-toast, .rv-cortina, .cv-overlay, .cv-band, #lgpd{ display:none !important; }
}
</style>'''

def _rv_folio(ed, num, escuro=False):
    return (f'<div class="rv-folio"><span>FOYER · A REVISTA · Nº {_rvesc(ed.get("numero"))}</span>'
            f'<b>{num}</b><span>{_rvesc(ed.get("dataEdicao", ""))}</span></div>')

_RV_ARTES = ['ph-1', 'ph-2', 'ph-3', 'ph-4', 'ph-5', 'ph-6']

def _rv_quebra_corpo(corpo):
    """Divide o corpo em páginas de tamanho padrão. Modelo de ALTURA (px numa
    página de 740px de largura): texto ~95 caracteres por linha de 27px;
    foto no corpo ~430px; vídeo ~450px. O leitor faz o ajuste fino no
    navegador (puxa blocos da página seguinte quando sobra espaço)."""
    partes = _re.split(r'(?<=</p>)|(?<=</h2>)|(?<=</h3>)|(?<=</figure>)|(?<=</blockquote>)', corpo)
    blocos = [p for p in partes if p.strip()]
    def altura(b):
        if '<figure' in b or '<img' in b:
            return 440
        if '<iframe' in b or 'art-video' in b or 'art-spotify' in b:
            return 460
        txt = _re.sub(r'<[^>]+>', '', b)
        linhas = max(1, -(-len(txt) // 95))
        alt = linhas * 27 + 14
        if '<h2' in b or '<h3' in b:
            alt += 46
        if '<blockquote' in b:
            alt += 20
        return alt
    ALT_PRIMEIRA, ALT_CONT = 270, 700
    def eh_titulo(b):
        return bool(_re.match(r'\s*<h[23][\s>]', b))
    # a ficha de Serviço é indivisível: do intertítulo ao fim, tudo na mesma página
    unidade_servico = None
    for i, b in enumerate(blocos):
        if eh_titulo(b) and 'servi' in _re.sub(r'<[^>]+>', '', b).lower():
            resto = blocos[i:]
            if sum(altura(x) for x in resto) <= ALT_CONT:
                # marca os blocos para o leitor não os separar na repaginação fina
                unidade_servico = [_re.sub(r'^(\s*<\w+)', r'\1 data-junto="1"', x) for x in resto]
                blocos = blocos[:i]
            break
    # intertítulo nunca fecha página sozinho: carrega o bloco seguinte consigo
    unidades = []
    i = 0
    while i < len(blocos):
        if eh_titulo(blocos[i]) and i + 1 < len(blocos):
            unidades.append([blocos[i], blocos[i + 1]])
            i += 2
        else:
            unidades.append([blocos[i]])
            i += 1
    if unidade_servico:
        unidades.append(unidade_servico)
    paginas, atual, carga, lim = [], [], 0, ALT_PRIMEIRA
    for u in unidades:
        au = sum(altura(b) for b in u)
        if atual and carga + au > lim:
            paginas.append(''.join(atual))
            atual, carga, lim = [], 0, ALT_CONT
        atual.extend(u)
        carga += au
    if atual:
        paginas.append(''.join(atual))
    return paginas or ['']

def _rv_corpo(slug, img):
    """Corpo completo da matéria (mesmo texto do site), sem repetir a foto de capa."""
    path = os.path.join(ROOT, 'import/corpo', (slug or '') + '.html')
    if not os.path.exists(path):
        return ''
    corpo = open(path).read()
    if img:
        pat = _re.compile(r'<figure class="art-img"><img src="' + _re.escape(img) +
                          r'"[^>]*>(?:<figcaption>.*?</figcaption>)?</figure>\s*', _re.S)
        corpo = pat.sub('', corpo, count=1)
    return corpo

# frases REAIS e verificadas de mestres das artes e da filosofia (rotativas por edição)
_RV_MESTRES = [
    ('O mundo inteiro é um palco, e todos os homens e mulheres não passam de atores.',
     'William Shakespeare', 'Em "Como Gostais", cerca de 1599'),
    ('A vida imita a arte muito mais do que a arte imita a vida.',
     'Oscar Wilde', 'No ensaio "A Decadência da Mentira", 1889'),
    ('Temos a arte para não morrer da verdade.',
     'Friedrich Nietzsche', 'Filósofo alemão, em fragmento de 1888'),
    ('O teatro não é o país da realidade: é o país do verdadeiro.',
     'Victor Hugo', 'Escritor francês, autor de "Os Miseráveis"'),
    ('O dever da comédia é corrigir os homens, divertindo-os.',
     'Molière', 'Dramaturgo francês, no prefácio de "Tartufo", 1664'),
    ('Ame a arte em você, e não você na arte.',
     'Constantin Stanislavski', 'Diretor russo, pai da atuação moderna'),
    ('O sonho é que leva a gente para frente.',
     'Ariano Suassuna', 'Dramaturgo de "O Auto da Compadecida"'),
    ('Toda unanimidade é burra.',
     'Nelson Rodrigues', 'Dramaturgo de "Vestido de Noiva"'),
]

_MES_PT = {'jan': 1, 'fev': 2, 'feb': 2, 'mar': 3, 'abr': 4, 'apr': 4, 'mai': 5, 'may': 5,
           'jun': 6, 'jul': 7, 'ago': 8, 'aug': 8, 'set': 9, 'sep': 9, 'out': 10, 'oct': 10,
           'nov': 11, 'dez': 12, 'dec': 12}

def _rv_iso_edicao(ed):
    """Data de fechamento da edição em ISO. Uma edição fechada é um objeto
    parado no tempo: nada publicado depois dela pode entrar, nem em rebuild."""
    txt = str(ed.get('dataEdicao', '')).strip()
    m = _re.match(r'(\d{1,2})\s+([A-Za-zç]{3})\w*\.?\s+(\d{4})', txt)
    if m and m.group(2).lower()[:3] in _MES_PT:
        return f'{int(m.group(3)):04d}-{_MES_PT[m.group(2).lower()[:3]]:02d}-{int(m.group(1)):02d}'
    return None

def _rv_agenda_itens(ref=None):
    """Agenda dinâmica da revista: eventos reais em cartaz de hoje a quinta que vem
    (ou da data de fechamento da edição, quando ela existe)."""
    _ini = ref or datetime.now(timezone.utc).date()
    _fim = _ini + __import__('datetime').timedelta(days=7)
    itens = []
    for m in MATERIAS:
        ev = m.get('evento') or {}
        if not ev.get('inicio'):
            continue
        e_ini, e_fim = ev['inicio'], ev.get('fim') or ev['inicio']
        if e_fim < _ini.isoformat() or e_ini > _fim.isoformat():
            continue
        itens.append((e_ini, e_fim, m))
    itens.sort(key=lambda x: (x[0], x[1]))
    return itens[:9]

def _rv_data_curta(iso):
    try:
        _y, _m, _d = iso.split('-')
        return f'{_d}/{_m}'
    except Exception:
        return iso

def _rv_rotulo_sumario(pg):
    t = pg.get('tipo')
    if t == 'editorial': return (pg.get('titulo') or 'Carta ao leitor', 'Editorial')
    if t == 'materia': return (pg.get('titulo', ''), 'A semana · ' + (pg.get('cat') or 'FOYER'))
    if t == 'exclusiva': return (pg.get('titulo', ''), 'Exclusivo da revista')
    if t == 'programas': return ('Na tela: os programas da semana', 'YouTube do FOYER')
    if t == 'agenda':
        cid = pg.get('cidade')
        return ((f'A semana em cartaz: {cid}' if cid else 'A semana em cartaz'), 'Agenda')
    if t == 'frase-celebre': return ('Entre mestres: a arte pela palavra', 'Exclusivo')
    if t == 'citacao': return ('A frase da semana', 'Entre aspas')
    if t == 'cartaz': return (pg.get('legenda') or 'Cartaz', 'Divulgação')
    if t == 'patrocinio': return (pg.get('legenda') or 'Página patrocinada', 'Publicidade')
    if t == 'expediente': return ('Expediente', 'Quem faz o FOYER')
    if t == 'recortes': return ('Recortes: o que disseram na semana', 'Entre aspas')
    if t == 'programa-sala': return (pg.get('titulo') or 'Programa de sala', 'Programa de sala')
    if t == 'cartas': return ('Cartas da plateia', 'O correio da revista')
    if t == 'tres-perguntas': return (f'Três perguntas para {pg.get("entrevistado", "")}'.strip(), 'Exclusivo da revista')
    if t == 'contracapa': return ('A cortina desce', 'Contracapa')
    return (pg.get('titulo', 'Página'), pg.get('rotulo', ''))

def _rv_pagina(pg, ed, num):
    t = pg.get('tipo', 'livre')
    fol = _rv_folio(ed, num)
    if t == 'editorial':
        arte_edi = _RV_ARTES[(int(ed.get('numero', 1)) + 2) % len(_RV_ARTES)]
        return (f'<section class="rv-pg rv-edi"><div class="rv-kicker"><span class="tagz">Editorial</span>'
                f'<span>Carta ao leitor</span></div><div class="miolo">'
                f'<h3>{_rvesc(pg.get("titulo"))}</h3>'
                f'<div class="txt">{md_lite(pg.get("texto", ""))}</div>'
                f'<p class="ass">{_rvesc(pg.get("assinatura") or "A direção do FOYER")}</p>'
                f'<svg class="arte-edi" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice">'
                f'<use href="#{arte_edi}"/></svg>'
                f'</div>{fol}</section>')
    if t == 'materia':
        # o crédito da foto de abertura: o expediente promete, a página cumpre
        cred_foto = _cred_limpo(pg.get('imgCredito'))
        if not cred_foto and pg.get('slug'):
            _mm = next((m for m in MATERIAS if m.get('slug') == pg.get('slug')), None)
            if _mm and (_mm.get('credito') or '').strip():
                cred_foto = _cred_curto(_mm)
        img = (f'<div class="foto"><img src="{_rvesc(wiximg(pg.get("img", ""), 1200, 700))}" alt="" '
               f'onerror="this.style.display=\'none\'"><span class="cat">{_rvesc(pg.get("cat") or "FOYER")}</span>'
               + (f'<span class="cred">{_rvesc(_tarja_cred(cred_foto))}</span>' if cred_foto else '')
               + '</div>') if pg.get('img') else ''
        leia = (f'<div class="leia"><a href="post-{_rvesc(pg.get("slug"))}.html">Abrir esta matéria no site →</a></div>'
                ) if pg.get('slug') else ''
        # a matéria INTEIRA mora na revista, quebrada em páginas de tamanho padrão
        corpo = _rv_corpo(pg.get('slug'), pg.get('img'))
        # sem eco na abertura: o h2 inicial do post é o subtítulo do site, e a
        # revista já tem título e linha fina próprios; ele sai sempre
        _m0 = _re.match(r'\s*<h2[^>]*>.*?</h2>\s*', corpo, _re.S)
        if _m0:
            corpo = corpo[_m0.end():]
        olho = ''
        if pg.get('texto'):
            if corpo:
                olho = f'<div class="olho">{md_lite(pg["texto"])}</div>'
            else:
                corpo = md_lite(pg['texto'])
        fatias = _rv_quebra_corpo(corpo)
        # a MEIA PÁGINA vendida: quando existe, o anúncio ocupa o pé da última
        # página da matéria (o lugar da arte da casa), sempre rotulado
        _am = pg.get('anuncioMeia') or {}
        if _am.get('img'):
            _aml = (_am.get('link') or '').strip()
            _akm = _pub_chave('meia-pagina', _am)
            _ami = ((f'<a style="display:contents" href="{_rvesc(_aml)}" target="_blank" '
                     f'rel="noopener sponsored" data-pub="{_rvesc(_akm)}">' if _aml else '')
                    + f'<img src="{_rvesc(_am["img"])}" alt="{_rvesc(_am.get("legenda", ""))}">'
                    + ('</a>' if _aml else ''))
            fim_arte = (f'<div class="rv-meia" data-pub-chave="{_rvesc(_akm)}"><em>Publicidade</em>' + _ami
                        + (f'<span>{_rvesc(_am["legenda"])}</span>' if _am.get('legenda') else '')
                        + '</div>')
        else:
            fim_arte = f'<svg class="arte-fim" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#{_RV_ARTES[(int(ed.get("numero", 1)) + 1) % len(_RV_ARTES)]}"/></svg>'
        titulo_curto = pg.get('titulo', '')
        if len(titulo_curto) > 54:
            titulo_curto = titulo_curto[:54].rsplit(' ', 1)[0].rstrip(',.;:') + '…'
        saida = [(f'<section class="rv-pg rv-mat">{img}<div class="miolo">'
                  f'<h3>{_rvesc(pg.get("titulo"))}</h3>'
                  f'<p class="linhafina">{_rvesc(pg.get("chamada", ""))}</p>'
                  + olho
                  + (f'<div class="txt">{fatias[0]}</div>' if fatias[0] else '')
                  + ((fim_arte + leia) if len(fatias) == 1 else '<span class="segue">continua na próxima página →</span>')
                  + f'</div>{fol}</section>')]
        for k, fatia in enumerate(fatias[1:], 2):
            ultima = (k == len(fatias))
            saida.append(
                f'<section class="rv-pg rv-mat cont"><div class="rv-kicker">'
                f'<span class="tagz">{_rvesc(pg.get("cat") or "FOYER")}</span>'
                f'<span>continuação</span></div><div class="miolo">'
                f'<p class="cont-tit">{_rvesc(titulo_curto)}</p>'
                f'<div class="txt">{fatia}</div>'
                + ((fim_arte + leia) if ultima else '<span class="segue">continua na próxima página →</span>')
                + f'</div>{fol}</section>')
        return saida
    if t == 'exclusiva':
        return (f'<section class="rv-pg rv-livre"><div class="rv-kicker">'
                f'<span class="tagz">Exclusivo da revista</span><span>Só aqui</span></div>'
                f'<div class="miolo"><h3>{_rvesc(pg.get("titulo"))}</h3>'
                f'<div class="txt">{md_lite(pg.get("texto", ""))}</div></div>{fol}</section>')
    if t == 'programas':
        # a página congela na data de fechamento da edição: nada publicado
        # depois dela entra, mesmo que o site seja reconstruído meses depois
        _ref = _rv_iso_edicao(ed) or datetime.now(timezone.utc).strftime('%Y-%m-%d')
        _lim = (datetime.strptime(_ref, '%Y-%m-%d') - __import__('datetime').timedelta(days=14)).strftime('%Y-%m-%d')
        # o episódio mais novo de CADA programa dentro da quinzena (garante o Programa do Foyer),
        # completando com os demais lançamentos recentes até 6
        _semana, _vistos = [], set()
        for _p in _yt_progs:
            _vs = sorted([v for v in _p.get('videos', []) if v.get('quando', '') <= _ref],
                         key=lambda v: v.get('quando', ''), reverse=True)
            if _vs and _vs[0].get('quando', '') >= _lim:
                _semana.append((_vs[0]['quando'], _p['nome'], _vs[0]))
                _vistos.add(_vs[0].get('id'))
        _semana.sort(key=lambda x: (x[0], x[1]), reverse=True)
        for q, n, v in _yt_videos(_yt_progs, 60):
            if len(_semana) >= 6:
                break
            if v.get('id') not in _vistos and _lim <= q <= _ref:
                _semana.append((q, n, v))
                _vistos.add(v.get('id'))
        _semana = (sorted(_semana, key=lambda x: (x[0], x[1]), reverse=True)[:6]
                   or [(q, n, v) for q, n, v in _yt_videos(_yt_progs, 60) if q <= _ref][:6])
        def _ep_tit(nome_prog, tit):
            # o rótulo já diz o programa: o título não precisa repeti-lo
            t = tit.strip()
            if t.lower().startswith(nome_prog.lower()):
                t = t[len(nome_prog):].lstrip(' -–—:·|').strip() or tit.strip()
            return t[:90]
        cels = ''.join(
            f'<a class="ep" href="{_rvesc(v["url"])}" target="_blank" rel="noopener">'
            + _yt_img(v.get('id', ''), '', larg='(max-width:620px) 46vw, 300px', dims=False) +
            f'<span class="mt"><span class="pr">{_rvesc(n.split(" — ")[0])}</span>'
            f'<span class="tt">{_rvesc(_ep_tit(n.split(" — ")[0], v["titulo"]))}</span></span></a>'
            for q, n, v in _semana)
        _gr = 'grade poucos' if len(_semana) <= 3 else 'grade'
        return (f'<section class="rv-pg rv-tela"><div class="cab"><em>O canal, esta semana</em>'
                f'<h3>Na tela</h3></div><div class="{_gr}">{cels}</div>'
                '<div class="canal-cta"><a href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">'
                'Assista a tudo no canal do FOYER →</a></div>'
                f'{_rv_folio(ed, num)}</section>')
    if t == 'agenda':
        # conteúdo EXCLUSIVO da revista: itens apurados pela equipe (sexta a quinta).
        # Sem itens apurados, cai na lista automática de eventos das matérias.
        _DIAS_PT = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
        if pg.get('itens'):
            linhas = ''
            for it in pg['itens'][:8]:
                try:
                    _dt_i = datetime.strptime(it.get('dia', ''), '%Y-%m-%d')
                    dia_rot = f'{_DIAS_PT[_dt_i.weekday()]} {_dt_i.day:02d}/{_dt_i.month:02d}'
                except Exception:
                    dia_rot = it.get('dia', '')
                onde = ' · '.join(x for x in [it.get('local'), it.get('cidade')] if x)
                link = it.get('link') or ''
                abre = (f'<a class="ag-item cur" href="{_rvesc(link)}"'
                        + (' target="_blank" rel="noopener"' if link.startswith('http') else '') + '>'
                        ) if link else '<div class="ag-item cur">'
                fecha = '</a>' if link else '</div>'
                linhas += (abre
                           + f'<span class="ag-dia">{_rvesc(dia_rot)}</span>'
                           f'<span class="ag-oq"><b>{_rvesc(it.get("titulo", ""))}</b>'
                           + (f'<i>{_rvesc(it.get("texto", ""))}</i>' if it.get('texto') else '')
                           + (f'<small>{_rvesc(onde)}</small>' if onde else '')
                           + '</span>' + fecha)
            cid = pg.get('cidade', '')
            tit_ag = f'A semana em cartaz<span class="cid">{_rvesc(cid)}</span>' if cid else 'A semana em cartaz'
            # o bilhete da semana: a escolha única da redação abre a agenda como um ingresso
            bi = pg.get('bilhete') or {}
            bilhete = ''
            if bi.get('titulo'):
                bilhete = ('<div class="rv-bsem"><div class="bs-esq">'
                           f'<em>O bilhete da semana</em><b>{_rvesc(bi["titulo"])}</b>'
                           + (f'<span>{_rvesc(bi["sessao"])}</span>' if bi.get('sessao') else '')
                           + (f'<i>“{_rvesc(bi["frase"])}” · {_rvesc(bi.get("assinatura") or "A redação")}</i>' if bi.get('frase') else '')
                           + '</div><div class="bs-dir"><em>a escolha</em><strong>da redação</strong></div></div>')
            return (f'<section class="rv-pg rv-agd"><div class="cab"><em>Sete dias pela frente</em>'
                    f'<h3>{tit_ag}</h3></div>'
                    + bilhete +
                    f'<div class="lista">{linhas}</div>'
                    f'<div class="ag-cta"><a href="agenda.html">Tudo que está em cartaz agora →</a></div>'
                    f'{fol}</section>')
        _ref_ag = _rv_iso_edicao(ed)
        itens = _rv_agenda_itens(datetime.strptime(_ref_ag, '%Y-%m-%d').date() if _ref_ag else None)
        linhas = ''
        for e_ini, e_fim, m in itens:
            hoje = _ref_ag or datetime.now(timezone.utc).date().isoformat()
            if e_ini <= hoje and e_fim > hoje:
                quando = f'em cartaz até {_rv_data_curta(e_fim)}'
            elif e_ini == e_fim:
                quando = f'dia {_rv_data_curta(e_ini)}'
            else:
                quando = f'de {_rv_data_curta(e_ini)} a {_rv_data_curta(e_fim)}'
            ev = m.get('evento') or {}
            onde = ' · '.join(x for x in [ev.get('local'), ev.get('cidade')] if x)
            tit = m['title']
            if len(tit) > 72:
                tit = tit[:72].rsplit(' ', 1)[0].rstrip(',.;:') + '…'
            linhas += (f'<a class="ag-item" href="post-{_rvesc(m["slug"])}.html">'
                       f'<span class="ag-dia">{_rvesc(_rv_data_curta(e_ini))}</span>'
                       f'<span class="ag-oq"><b>{_rvesc(tit)}</b>'
                       f'<small>{_rvesc(quando)}{(" · " + _rvesc(onde)) if onde else ""}</small></span></a>')
        if not linhas:
            linhas = '<p class="ag-vazio">A agenda da semana está em formação. Confira as estreias no site.</p>'
        return (f'<section class="rv-pg rv-agd"><div class="cab"><em>Sete dias pela frente</em>'
                f'<h3>A semana em cartaz</h3></div>'
                f'<div class="lista">{linhas}</div>'
                f'<div class="ag-cta"><a href="agenda.html">Tudo que está em cartaz agora →</a></div>'
                f'{_rv_folio(ed, num)}</section>')
    if t == 'frase-celebre':
        _fi = (int(ed.get('numero', 1)) - 1) % len(_RV_MESTRES)
        frase = pg.get('frase') or _RV_MESTRES[_fi][0]
        autor = pg.get('autor') or _RV_MESTRES[_fi][1]
        sobre = pg.get('sobre') or _RV_MESTRES[_fi][2]
        return (f'<section class="rv-pg rv-mestre">'
                f'<svg class="fundo" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><use href="#ph-1"/></svg>'
                f'<div class="rv-kicker">'
                f'<span class="tagz">Entre mestres</span><span>A arte pela palavra</span></div>'
                f'<div class="miolo"><div class="aspa">“</div>'
                f'<div class="fr">{_rvesc(frase)}</div>'
                f'<div class="au">{_rvesc(autor)}</div>'
                f'<div class="bio">{_rvesc(sobre)}</div>'
                f'</div>{_rv_folio(ed, num)}</section>')
    if t in ('cartaz', 'patrocinio'):
        rot = 'Publicidade' if t == 'patrocinio' else 'Divulgação'
        leg = _rvesc(pg.get('legenda', ''))
        link = (pg.get('link') or '').strip()
        # o bilhete do leitor é EXCLUSIVO da página paga (rotulada Publicidade);
        # o cartaz é cortesia da casa e sai limpo, sem cupom
        cupom = ''
        if t == 'patrocinio' and pg.get('cupom'):
            # o código viaja no clique: o anunciante vê de onde o leitor veio
            if link:
                link += ('&' if '?' in link else '?') + 'utm_source=foyer&cupom=' + _uq.quote(str(pg['cupom']))
            cupom = ('<div class="rv-bilhete"><div class="rb-esq">'
                     f'<b>{_rvesc(pg.get("beneficio") or "Vantagem do leitor do FOYER")}</b>'
                     + (f'<span>{_rvesc(pg["comoUsar"])}</span>' if pg.get('comoUsar') else
                        '<span>diga o código na bilheteria ou use na compra on-line</span>')
                     + (f'<i>vale até {_rvesc(pg["validade"])}</i>' if pg.get('validade') else '')
                     + '</div><button type="button" class="rb-dir" data-copia-cupom="'
                     f'{_rvesc(pg["cupom"])}" title="Tocar para copiar o código"><em>código</em>'
                     f'<strong>{_rvesc(pg["cupom"])}</strong></button></div>')
        elif pg.get('cupom'):
            print(f'  AVISO revista: cupom em página "cartaz" foi ignorado — o bilhete do leitor é exclusivo da página de Publicidade (patrocinio)')
        img = f'<img src="{_rvesc(pg.get("img", ""))}" alt="{leg}">'
        _kp = _pub_chave('pagina-inteira', pg) if t == 'patrocinio' else ''
        if link:
            _mk = f' data-pub="{_rvesc(_kp)}"' if _kp else ''
            img = (f'<a style="display:contents" href="{_rvesc(link)}" target="_blank" '
                   f'rel="noopener sponsored"{_mk}>{img}</a>')
        klass = 'rv-pg rv-cartaz rv-pat' if t == 'patrocinio' else 'rv-pg rv-cartaz'
        _mkp = f' data-pub-chave="{_rvesc(_kp)}"' if _kp else ''
        return f'<section class="{klass}"{_mkp}>{img}{cupom}<div class="rv-leg">{rot}{" — " + leg if leg else ""}</div>{fol}</section>'
    if t == 'citacao':
        # num pode chegar como o marcador '__NUMPG__' (o número real só entra
        # depois): a arte roda pela frase, que é estável, nunca pelo marcador
        _semente = num if isinstance(num, int) else len(str(pg.get('frase', '')))
        arte = _RV_ARTES[_semente % len(_RV_ARTES)]
        return (f'<section class="rv-pg rv-cit"><div class="aspa">“</div>'
                f'<div class="fr">{_rvesc(pg.get("frase"))}</div>'
                f'<div class="au">{_rvesc(pg.get("autor", ""))}</div>'
                f'<svg class="arte" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#{arte}"/></svg>'
                f'</section>')
    if t == 'expediente':
        try:
            _eq = _json.load(open(os.path.join(ROOT, 'import/equipe.json'))).get('usuarios', [])
        except Exception:
            _eq = []
        nomes = ''.join(f'<li><b>{_rvesc(u["nome"])}</b> · {"Direção e edição" if u.get("papel") == "chefe" else "Redação"}</li>' for u in _eq)
        return (f'<section class="rv-pg rv-exp"><div class="rv-kicker"><span class="tagz">Expediente</span>'
                f'<span>Nº {_rvesc(ed.get("numero"))}</span></div><div class="miolo">'
                f'<img src="assets/logo/foyer-stacked-wine-sm.png" alt="FOYER" class="only-light">'
                f'<img src="assets/logo/foyer-stacked-gold-sm.png" alt="FOYER" class="only-dark">'
                f'<h4>Quem faz</h4><ul>{nomes}</ul>'
                f'<h4>Fotografias</h4><p>Imagens de divulgação das produções, sempre com crédito.</p>'
                f'<h4>Cartas da plateia</h4><p>Escreva para programafoyer@gmail.com. As melhores cartas saem na revista, com nome e cidade.</p>'
                f'<h4>Fale conosco</h4><p>foyer.digital · programafoyer@gmail.com · YouTube @Foyer.digital</p>'
                '<div class="anuncie"><em>Anuncie no FOYER</em>'
                '<p>No site todos os dias ou na revista: página inteira, meia página, cortina de entrada, entreato e cartaz. '
                'Contrate em 5 passos: <a href="anuncie.html">foyer.digital/anuncie</a> · programafoyer@gmail.com</p></div>'
                f'</div>{fol}</section>')
    if t == 'programa-sala':
        # o programa clássico da estreia: moldura dourada, quem é quem, ficha em colunas
        elenco = ''.join(
            f'<li><b>{_rvesc(it.get("quem", ""))}</b>'
            + (f'<i>{_rvesc(it["papel"])}</i>' if it.get('papel') else '') + '</li>'
            for it in (pg.get('quemEQuem') or [])[:16] if it.get('quem'))
        ficha = ''.join(
            f'<li><em>{_rvesc(it.get("funcao", ""))}</em><span>{_rvesc(it.get("nome", ""))}</span></li>'
            for it in (pg.get('ficha') or [])[:14] if it.get('nome'))
        colunas = (
            (f'<div class="pr-col"><h4>Quem está em cena</h4><ul class="elenco">{elenco}</ul></div>' if elenco else '')
            + (f'<div class="pr-col"><h4>Ficha técnica</h4><ul class="fichat">{ficha}</ul></div>' if ficha else ''))
        return (f'<section class="rv-pg rv-prog"><div class="borda">'
                f'<em class="rot">Programa de sala · A estreia da semana</em>'
                f'<h3>{_rvesc(pg.get("titulo", ""))}</h3>'
                + (f'<p class="sub">{_rvesc(pg["subtitulo"])}</p>' if pg.get('subtitulo') else '')
                + (f'<p class="sinopse">{_rvesc(pg["sinopse"])}</p>' if pg.get('sinopse') else '')
                + (f'<div class="colunas">{colunas}</div>' if colunas else '')
                + (f'<p class="serv">{_rvesc(pg["servico"])}</p>' if pg.get('servico') else '')
                + f'</div>{fol}</section>')
    if t == 'cartas':
        # o correio da plateia: cartas reais chegadas ao e-mail da casa
        cs = ''
        for c in (pg.get('itens') or [])[:3]:
            if not (c.get('texto') and c.get('nome')):
                continue
            cs += ('<div class="carta"><p class="tx">' + _rvesc(c['texto']) + '</p>'
                   f'<p class="ass">{_rvesc(c["nome"])}'
                   + (f' · {_rvesc(c["cidade"])}' if c.get('cidade') else '') + '</p>'
                   + (f'<p class="resp"><em>{_rvesc(c["resposta"])}</em><span>A direção</span></p>' if c.get('resposta') else '')
                   + '</div>')
        return (f'<section class="rv-pg rv-cartas"><div class="cab"><em>O correio da revista</em>'
                f'<h3>Cartas da plateia</h3></div><div class="lista">{cs}</div>'
                '<p class="convite">Escreva para a revista: programafoyer@gmail.com · as melhores cartas saem aqui, com nome e cidade</p>'
                f'{fol}</section>')
    if t == 'tres-perguntas':
        # minientrevista exclusiva: as respostas nunca sobem ao site
        qs = ''
        for k, it in enumerate((pg.get('itens') or [])[:3], 1):
            if not (it.get('pergunta') and it.get('resposta')):
                continue
            qs += (f'<div class="par"><p class="pp"><b>{k}.</b> {_rvesc(it["pergunta"])}</p>'
                   f'<p class="rr">{_rvesc(it["resposta"])}</p></div>')
        return (f'<section class="rv-pg rv-3p"><div class="rv-kicker">'
                f'<span class="tagz">Exclusivo da revista</span><span>Só aqui</span></div>'
                f'<div class="miolo"><em class="rot">Três perguntas para</em>'
                f'<h3>{_rvesc(pg.get("entrevistado", ""))}</h3>'
                + (f'<p class="quem">{_rvesc(pg["contexto"])}</p>' if pg.get('contexto') else '')
                + qs
                + (f'<p class="nota">{_rvesc(pg["nota"])}</p>' if pg.get('nota') else '')
                + f'</div>{fol}</section>')
    if t == 'recortes':
        recs = ''
        for it in (pg.get('itens') or [])[:4]:
            quem = _rvesc(it.get('quem', ''))
            onde = _rvesc(it.get('onde', ''))
            fr = f'<div class="fr">{_rvesc(it.get("frase", ""))}</div>'
            meta = (f'<div class="qm">{quem}' + (f'<i>{onde}</i>' if onde else '') + '</div>')
            dentro = fr + meta
            if it.get('slug'):
                dentro = f'<a href="post-{_rvesc(it["slug"])}.html">{dentro}</a>'
            recs += f'<div class="rec">{dentro}</div>'
        return (f'<section class="rv-pg rv-rec"><div class="cab"><em>Entre aspas, com a origem</em>'
                f'<h3>Recortes da semana</h3></div>'
                f'<div class="mural">{recs}</div>{fol}</section>')
    if t == 'contracapa':
        # a contracapa é a despedida: a cortina desce e a citação é o centro da página
        frase, autor = pg.get('frase'), pg.get('autor', '')
        if not frase:
            _fr = _RV_MESTRES[(int(ed.get('numero', 1)) + 3) % len(_RV_MESTRES)]
            frase, autor = _fr[0], _fr[1]
        desped = (f'<div class="desp"><div class="fr">“{_rvesc(frase)}”</div>'
                  + (f'<div class="au">{_rvesc(autor)}</div>' if autor else '')
                  + '</div>')
        return (f'<section class="rv-pg rv-back"><div class="miolo">'
                f'<em class="rot">Fechamos esta edição. A cortina desce.</em>'
                + desped +
                f'<div class="rodape"><img src="assets/logo/foyer-horizontal-gold.png" alt="FOYER">'
                f'<span>foyer.digital · assinante lê na quinta</span><span class="rv-barcode"></span></div>'
                f'</div></section>')
    return (f'<section class="rv-pg rv-livre"><div class="rv-kicker">'
            f'<span class="tagz">{_rvesc(pg.get("rotulo") or "FOYER")}</span><span></span></div>'
            f'<div class="miolo"><h3>{_rvesc(pg.get("titulo", ""))}</h3>'
            f'<div class="txt">{md_lite(pg.get("texto", ""))}</div></div>{fol}</section>')

def edicao_page(ed):
    capa = ed.get('capa', {})
    paginas = list(ed.get('paginas', []))
    # CAPA (página 1)
    _chs = [c for c in (capa.get('chamadas') or []) if c.strip()]
    if len(_chs) > 3:
        print(f'  AVISO revista Nº {ed.get("numero")}: a capa imprime só 3 chamadas — '
              f'{len(_chs) - 3} descartada(s): ' + '; '.join(f'"{c}"' for c in _chs[3:]))
    calls = ''.join(f'<span class="ch"><i>✦</i>{_rvesc(c)}</span>' for c in _chs[:3])
    pg_capa = (
        '<section class="rv-pg rv-capa2 on">'
        '<div class="nameplate"><img src="assets/logo/foyer-horizontal-wine.png" alt="FOYER"></div>'
        f'<div class="linha-ed"><span>A revista da semana</span><span>Nº {_rvesc(ed.get("numero"))} · {_rvesc(ed.get("dataEdicao", ""))}</span></div>'
        '<div class="moldura">'
        + (f'<img src="{_rvesc(wiximg(capa.get("img", ""), 800, 1000))}" alt="" loading="lazy">' if capa.get('img') else '')
        # o crédito já costuma vir com 'Foto:' escrito: saía 'Foto: Foto:' (auditoria de 10/10/2026)
        + (f'<span class="cred">{_rvesc(_tarja_cred(_cred_limpo(capa["credito"]), ": "))}</span>' if _cred_limpo(capa.get('credito')) else '')
        + '</div>'
        f'<div class="manchete"><h1>{_rvesc(capa.get("manchete") or ed.get("titulo", ""))}</h1></div>'
        + (f'<div class="faixa">{calls}</div>' if calls else '')
        + '<div class="rodape-capa"><span>foyer.digital · edição gratuita</span><span class="rv-barcode"></span></div>'
        '</section>')
    # toda edição fecha com contracapa; se a Coxia não montou uma, entra a da casa
    if not any(p.get('tipo') == 'contracapa' for p in paginas):
        paginas.append({'tipo': 'contracapa'})
    # miolos primeiro: uma página lógica pode virar várias páginas físicas
    # (matéria longa continua na página seguinte, como revista impressa)
    blocos_por_pg, numeros_sum, prox = [], [], 3
    for pg in paginas:
        out = _rv_pagina(dict(pg), ed, '__NUMPG__')
        blocos = out if isinstance(out, list) else [out]
        numeros_sum.append(prox)
        blocos_por_pg.append(blocos)
        prox += len(blocos)
    # SUMÁRIO (página 2) com os números reais
    linhas_sum = ''
    for i, pg in enumerate(paginas):
        titulo, secao = _rv_rotulo_sumario(pg)
        if len(titulo) > 76:
            titulo = titulo[:76].rsplit(' ', 1)[0].rstrip(',.;:') + '…'
        linhas_sum += (f'<li><span class="pnum">{numeros_sum[i]}</span><span><span class="pt">{_rvesc(titulo)}</span>'
                       f'<span class="ps">{_rvesc(secao)}</span></span></li>')
    arte_sum = _RV_ARTES[int(ed.get('numero', 1)) % len(_RV_ARTES)]
    pg_sum = (
        f'<section class="rv-pg rv-sum{" cheia" if len(paginas) > 10 else ""}">'
        '<div class="cab"><span>O que vem por aí</span><h3>Nesta edição</h3>'
        f'<svg class="arte" viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#{arte_sum}"/></svg></div>'
        f'<ol>{linhas_sum}</ol>' + _rv_folio(ed, 2) + '</section>')
    pgs = [pg_capa, pg_sum]
    n = 3
    for bi, blocos in enumerate(blocos_por_pg):
        for k, b in enumerate(blocos):
            if k == 0:      # marca o começo da página lógica: o sumário se corrige no navegador
                b = b.replace('<section class="rv-pg', f'<section data-sum="{bi}" class="rv-pg', 1)
            pgs.append(b.replace('__NUMPG__', str(n)))
            n += 1
    corpo = '\n'.join(pgs)
    total = len(pgs)
    # a janela do assinante: a edição sai quinta para a lista e abre para
    # todos um dia depois. Antes disso, capa, sumário e carta ficam de
    # amostra e a cortina pede o e-mail.
    _iso_ed = _rv_iso_edicao(ed)
    _libera = ''
    if _iso_ed:
        _libera = (datetime.strptime(_iso_ed, '%Y-%m-%d')
                   + __import__('datetime').timedelta(days=1)).strftime('%Y-%m-%d')
    return (_RV_CSS + f'''
<main id="conteudo" class="rv-stage" data-libera="{_libera}">
  <div class="rv-palco" id="rv-palco">
  <div class="rv-book" id="rv-book">
    <div class="rv-lombo esq" id="rv-lombo-esq" aria-hidden="true"></div>
{corpo}
    <div class="rv-lombo dir" id="rv-lombo-dir" aria-hidden="true"></div>
    <button type="button" class="rv-quina esq" id="rv-ant" aria-label="Página anterior">◀</button>
    <button type="button" class="rv-quina dir" id="rv-prox" aria-label="Próxima página">▶</button>
  </div>
  </div>
  <div class="rv-cortina" id="rv-cortina" role="dialog" aria-modal="true" aria-label="Edição para assinantes" hidden>
    <div class="ct-caixa">
      <span class="ct-rot">🎪 Cortina fechada até sexta</span>
      <h3>Esta edição é dos assinantes até amanhã.</h3>
      <p>Capa, sumário e carta são de casa aberta. O resto abre para todo mundo na sexta.
         Assinante lê tudo <b>hoje</b>, de graça.</p>
      <div class="ct-ja">
        <label for="ct-email">Já estou na lista:</label>
        <div class="ct-linha"><input type="email" id="ct-email" placeholder="seu@email.com">
        <button type="button" id="ct-entrar">Entrar</button></div>
        <span class="ct-erro" id="ct-erro" aria-live="polite"></span>
      </div>
      <div class="ct-ou"><span>ou</span></div>
      <button type="button" class="ct-assinar" data-conversa>🎟 Assinar em um minuto e ler agora</button>
      <button type="button" class="ct-voltar" id="ct-voltar">← voltar para a amostra</button>
    </div>
  </div>
  <div class="rv-nav">
    <span class="ct" id="rv-ct">1 / {total}</span>
    <button type="button" id="rv-sala" title="Só a revista, com a luz apagada">◐ Sala de leitura</button>
    <button type="button" onclick="window.print()" title="Imprimir ou salvar em PDF">⤓ PDF</button>
  </div>
  <button type="button" id="rv-sala-sair">✕ Acender a luz</button>
</main>
<script>
(function(){{
  var pgs = document.querySelectorAll('.rv-pg'), i = 0;
  // diagramação fina: equilibra as páginas de matéria no tamanho real da tela
  function diagrama(){{
    function equilibrar(){{
      var mats = document.querySelectorAll('.rv-pg.rv-mat');
      for(var k = 0; k < mats.length - 1; k++){{
        var a = mats[k], b = mats[k + 1];
        if(!b.classList.contains('cont')) continue;
        var ta = a.querySelector('.txt'), tb = b.querySelector('.txt');
        if(!ta || !tb) continue;
        var ma = a.querySelector('.miolo');
        var eraA = a.classList.contains('on'), eraB = b.classList.contains('on');
        a.classList.add('on'); b.classList.add('on');
        var guarda = 0;
        while(tb.firstElementChild && guarda++ < 40){{
          var bloco = tb.firstElementChild;
          if(bloco.hasAttribute('data-junto')){{
            // a ficha de Serviço só muda de página inteira
            var ficha = [];
            while(tb.firstElementChild && tb.firstElementChild.hasAttribute('data-junto')){{
              ficha.push(tb.firstElementChild); ta.appendChild(tb.firstElementChild);
            }}
            if(ma.scrollHeight > ma.clientHeight + 2){{
              for(var fj = ficha.length - 1; fj >= 0; fj--) tb.insertBefore(ficha[fj], tb.firstChild);
            }}
            break;
          }}
          ta.appendChild(bloco);
          if(ma.scrollHeight > ma.clientHeight + 2){{ tb.insertBefore(bloco, tb.firstChild); break; }}
        }}
        guarda = 0;
        while(ma.scrollHeight > ma.clientHeight + 2 && ta.lastElementChild && guarda++ < 40){{
          var volta = ta.lastElementChild;
          tb.insertBefore(volta, tb.firstChild);
          // se o bloco devolvido pertence à ficha, ela volta inteira
          if(volta.hasAttribute('data-junto')){{
            while(ta.lastElementChild && ta.lastElementChild.hasAttribute('data-junto')){{
              tb.insertBefore(ta.lastElementChild, tb.firstChild);
            }}
          }}
        }}
        // intertítulo nunca fecha a página: desce com o texto que anuncia
        if(ta.lastElementChild && /^H[23]$/.test(ta.lastElementChild.tagName)){{
          tb.insertBefore(ta.lastElementChild, tb.firstChild);
        }}
        if(!eraA) a.classList.remove('on');
        if(!eraB) b.classList.remove('on');
      }}
    }}
    equilibrar();
    // remove continuações esvaziadas, herdando botão e ornamento para a página anterior
    document.querySelectorAll('.rv-pg.rv-mat').forEach(function(pg){{
      var t = pg.querySelector('.txt');
      if(pg.classList.contains('cont') && t && !t.firstElementChild){{
        var ant = pg.previousElementSibling;
        if(ant && ant.classList.contains('rv-mat')){{
          var ma2 = ant.querySelector('.miolo');
          var sg = ant.querySelector('.segue');
          if(sg) sg.remove();
          var lv = pg.querySelector('.leia');
          var af = pg.querySelector('.arte-fim');
          // a publicidade vendida nunca morre com a página vazia: ela desce junto
          var mp = pg.querySelector('.rv-meia');
          if(ma2 && mp && !ant.querySelector('.rv-meia')) ma2.appendChild(mp);
          if(ma2 && af && !ant.querySelector('.arte-fim')) ma2.appendChild(af);
          if(ma2 && lv) ma2.appendChild(lv);
        }}
        pg.remove();
      }}
    }});
    equilibrar();
    // liga o ornamento de fim de matéria quando sobra espaço na última página
    // (o vão real é a distância entre o fim do texto e o botão, que gruda no pé)
    document.querySelectorAll('.rv-pg.rv-mat').forEach(function(pg){{
      var lv = pg.querySelector('.leia'), tx = pg.querySelector('.txt');
      if(!lv || !tx) return;
      var era2 = pg.classList.contains('on');
      pg.classList.add('on');
      var vao = lv.offsetTop - (tx.offsetTop + tx.offsetHeight);
      if(vao > 150) pg.classList.add('compl');
      if(!era2) pg.classList.remove('on');
    }});
    // última instância: entrelinha mais justa na página que ainda estoura
    document.querySelectorAll('.rv-pg.rv-mat').forEach(function(pg){{
      var era3 = pg.classList.contains('on');
      pg.classList.add('on');
      var m3 = pg.querySelector('.miolo');
      if(m3 && m3.scrollHeight > m3.clientHeight + 2){{
        pg.classList.add('aperta');
        if(m3.scrollHeight > m3.clientHeight + 2) pg.classList.add('aperta2');
      }}
      if(!era3) pg.classList.remove('on');
    }});
    pgs = document.querySelectorAll('.rv-pg');
    pgs.forEach(function(pg2, k2){{ var bb = pg2.querySelector('.rv-folio b'); if(bb) bb.textContent = k2 + 1; }});
    document.getElementById('rv-ct').textContent = (i + 1) + ' / ' + pgs.length;
    document.documentElement.classList.toggle('rv-na-capa', i === 0);
  }}
  try{{ diagrama(); }}catch(e){{}}

  /* ============ o livro: dupla, virada, pilha, fita, sala ============ */
  var NUM_ED = {_json.dumps(str(ed.get('numero', '')))};
  var mqDuplo = window.matchMedia('(min-width:860px)');
  var mexeMenos = window.matchMedia('(prefers-reduced-motion: reduce)');
  var duplas = [];      // cada item: [idx] ou [idxEsq, idxDir]
  var d = 0;            // dupla atual
  var virando = false;
  var modoLargura = false;   // toque duplo: ler na largura da tela
  var fita = document.createElement('div'); fita.className = 'rv-fita';

  function ehSolo(p){{ return p.classList.contains('rv-capa2') || p.classList.contains('rv-back'); }}
  // o encaixador: em revista, todo conteúdo cabe na página. Mede cada miolo
  // e aperta o corpo (zoom tipográfico) até a página fechar sem sobra.
  function encaixa(){{
    document.querySelectorAll('.rv-pg').forEach(function(pg2){{
      var alvo = pg2.querySelector(':scope > .miolo, :scope > ol, :scope > .lista, :scope > .grade, :scope > .mural');
      if(!alvo) return;
      var era = pg2.classList.contains('on');
      pg2.classList.add('on');
      alvo.style.zoom = '';
      var z = 1, guarda = 0;
      while(alvo.scrollHeight > alvo.clientHeight + 2 && z > 0.66 && guarda++ < 14){{
        z -= 0.03;
        alvo.style.zoom = z;
      }}
      if(!era) pg2.classList.remove('on');
    }});
  }}

  // o sumário aponta a página certa mesmo depois da repaginação fina no navegador
  function renumeraSumario(){{
    var todas = document.querySelectorAll('.rv-pg');
    document.querySelectorAll('.rv-sum ol li').forEach(function(li, k){{
      var alvo = document.querySelector('[data-sum="' + k + '"]');
      if(!alvo) return;
      var pos = Array.prototype.indexOf.call(todas, alvo);
      var el = li.querySelector('.pnum');
      if(el && pos >= 0) el.textContent = pos + 1;
      // O sumário dizia "página 18" e não levava a lugar nenhum: numa revista
      // de 33 páginas isso são 16 viradas até a matéria que ele prometeu.
      // Agora cada linha é um atalho, e também pelo teclado.
      if(pos >= 0){{
        li.setAttribute('data-ir', String(pos));
        li.setAttribute('role', 'link');
        li.setAttribute('tabindex', '0');
        li.title = 'Ir para a página ' + (pos + 1);
      }}
    }});
  }}
  (function(){{
    function irPara(li){{
      var pos = parseInt(li.getAttribute('data-ir'), 10);
      if(isNaN(pos)) return;
      vaiDupla(duplaDe(pos), 1);
    }}
    document.addEventListener('click', function(e){{
      var li = e.target.closest && e.target.closest('.rv-sum ol li[data-ir]');
      if(li){{ e.preventDefault(); irPara(li); }}
    }});
    document.addEventListener('keydown', function(e){{
      if(e.key !== 'Enter' && e.key !== ' ') return;
      var li = e.target.closest && e.target.closest('.rv-sum ol li[data-ir]');
      if(li){{ e.preventDefault(); irPara(li); }}
    }});
  }})();
  function montaDuplas(){{
    pgs = document.querySelectorAll('.rv-pg');
    duplas = [];
    if(!mqDuplo.matches || !document.body.classList.contains('rv-duplo-ok')){{
      pgs.forEach(function(_, k){{ duplas.push([k]); }});
      return;
    }}
    var k = 0;
    while(k < pgs.length){{
      if(ehSolo(pgs[k])){{ duplas.push([k]); k += 1; continue; }}
      if(k + 1 < pgs.length && !ehSolo(pgs[k + 1])){{ duplas.push([k, k + 1]); k += 2; }}
      else {{ duplas.push([k]); k += 1; }}
    }}
  }}
  function duplaDe(idxPg){{
    for(var s = 0; s < duplas.length; s++) if(duplas[s].indexOf(idxPg) >= 0) return s;
    return 0;
  }}
  function escala(){{
    var livro = document.getElementById('rv-book');
    var palco = document.getElementById('rv-palco');
    var par = duplas[d] || [0];
    var larguraLivro = 726 * par.length;           // 720 + bordas
    var alturaLivro = 978;
    var sala = document.body.classList.contains('rv-sala');
    var w = palco.clientWidth || document.documentElement.clientWidth - 28;
    // O aviso de cookies entra na conta da ALTURA. Antes, só a barra de
    // controles subia por cima dele, e a barra passava a cobrir o pé da
    // folha: na primeira visita, que é justamente quando o aviso aparece, as
    // três chamadas da capa ficavam escondidas.
    var aviso = 0;
    if(document.documentElement.classList.contains('tem-aviso')){{
      aviso = parseInt(getComputedStyle(document.documentElement)
                .getPropertyValue('--aviso-alt'), 10) || 0;
    }}
    var h = window.innerHeight - (sala ? 96 : 200) - aviso;
    var f = Math.min(1, w / larguraLivro, Math.max(0.3, h / alturaLivro));
    // zoom de leitura (toque duplo): amplia o corpo e deixa arrastar a página
    if(modoLargura) f = Math.min(1, (w / larguraLivro) * 1.75);
    // origem no canto: o deslocamento centraliza a revista já na escala final,
    // sem sobrar metade fora da tela no celular
    var desloca = Math.max(0, (w - larguraLivro * f) / 2);
    livro.style.transform = 'translateX(' + desloca + 'px) scale(' + f + ')';
    // As setas de virar página moram DENTRO da folha, então encolhem junto
    // com ela: no celular, os 44px viravam 22 na tela e o dedo errava (e
    // errar ali liga o zoom de leitura sem querer). Guardamos a escala para
    // o CSS devolver o tamanho às setas, e só a elas.
    document.documentElement.style.setProperty('--rv-f', String(f));
    palco.style.height = Math.ceil(alturaLivro * f) + 'px';
    palco.style.overflowX = modoLargura ? 'auto' : '';
  }}
  function pinta(){{
    var par = duplas[d] || [0];
    pgs.forEach(function(p, k){{
      p.classList.remove('on', 'pg-l', 'pg-r');
      var pos = par.indexOf(k);
      if(pos >= 0){{
        p.classList.add('on');
        if(par.length === 2) p.classList.add(pos === 0 ? 'pg-l' : 'pg-r');
      }}
    }});
    // contador: páginas humanas
    var ini = par[0] + 1, fim = par[par.length - 1] + 1;
    document.getElementById('rv-ct').textContent =
      (ini === fim ? ini : ini + '–' + fim) + ' / ' + pgs.length;
    document.documentElement.classList.toggle('rv-na-capa', par[0] === 0);
    // a espessura da revista dos dois lados
    var lidas = par[0], faltam = pgs.length - (par[par.length - 1] + 1);
    var le = document.getElementById('rv-lombo-esq'), ld = document.getElementById('rv-lombo-dir');
    var prim = pgs[par[0]], ult = pgs[par[par.length - 1]];
    var wEsq = Math.min(2 + lidas * 1.4, 16), wDir = Math.min(2 + faltam * 1.4, 16);
    le.style.width = wEsq + 'px';
    ld.style.width = wDir + 'px';
    le.style.left = (prim.offsetLeft - wEsq) + 'px';
    ld.style.left = (ult.offsetLeft + ult.offsetWidth) + 'px';
    le.style.display = lidas > 0 ? 'block' : 'none';
    ld.style.display = faltam > 0 ? 'block' : 'none';
    // a fita marca a página em que o leitor está
    if(d > 0 && !ult.classList.contains('rv-back')){{ ult.appendChild(fita); }}
    else if(fita.parentNode){{ fita.parentNode.removeChild(fita); }}
    try{{ localStorage.setItem('rv-fita-' + NUM_ED, String(par[0])); }}catch(e){{}}
    var qe = document.getElementById('rv-ant'), qd = document.getElementById('rv-prox');
    if(qe) qe.hidden = (d === 0);
    if(qd) qd.hidden = (d === duplas.length - 1);
    escala();
  }}
  /* ---- a janela do assinante: hoje é dia de assinante ler primeiro? ---- */
  var SB = {{ url: 'https://jcaqjlrzmrtzjyfbljxh.supabase.co',
             key: 'sb_publishable_IeMSoNvrWisQxJg9uP-V1w_jmVMQ0YB' }};
  function temCadeira(){{ try{{ return localStorage.getItem('foyer-cadeira') === '1'; }}catch(e){{ return false; }} }}
  function daCadeira(){{ try{{ localStorage.setItem('foyer-cadeira', '1'); }}catch(e){{}}
    document.body.classList.remove('rv-em-janela'); }}
  try{{ if(new URLSearchParams(location.search).get('cadeira') === '1') daCadeira(); }}catch(e){{}}
  function hojeISO(){{
    var d2 = new Date();
    var p2 = function(n){{ return (n < 10 ? '0' : '') + n; }};
    return d2.getFullYear() + '-' + p2(d2.getMonth() + 1) + '-' + p2(d2.getDate());
  }}
  function emJanela(){{
    var lib = document.querySelector('.rv-stage').dataset.libera || '';
    return !!lib && hojeISO() < lib && !temCadeira();
  }}
  function limiteAmostra(){{
    // a amostra vai até a carta ao leitor (capa e sumário inclusos)
    var todas = document.querySelectorAll('.rv-pg');
    var lim = Math.min(2, todas.length - 1);
    todas.forEach(function(p2, k2){{ if(p2.classList.contains('rv-edi')) lim = Math.max(lim, k2); }});
    return lim;
  }}
  function cortina(){{ return document.getElementById('rv-cortina'); }}
  function abreCortina(){{
    var c2 = cortina();
    if(!c2) return;
    c2.hidden = false;
    var em = document.getElementById('ct-email');
    if(em) setTimeout(function(){{ em.focus(); }}, 80);
  }}
  function fechaCortina(){{ var c2 = cortina(); if(c2) c2.hidden = true; }}
  (function ligaCortina(){{
    var c2 = cortina();
    if(!c2) return;
    if(emJanela()){{
      document.body.classList.add('rv-em-janela');
      var lim0 = limiteAmostra();
      document.querySelectorAll('.rv-pg').forEach(function(p3, k3){{
        if(k3 <= lim0) p3.classList.add('rv-amostra');
      }});
      window.addEventListener('foyer-assinou', function(){{ document.body.classList.remove('rv-em-janela'); }});
    }}
    document.getElementById('ct-voltar').addEventListener('click', fechaCortina);
    var entrar = document.getElementById('ct-entrar'), em = document.getElementById('ct-email');
    var erro = document.getElementById('ct-erro');
    function verifica(){{
      var v = (em.value || '').trim();
      if(!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(v)){{ erro.textContent = 'Confere esse e-mail?'; return; }}
      entrar.disabled = true; entrar.textContent = '…';
      fetch(SB.url + '/rest/v1/rpc/foyer_ja_assina', {{
        method: 'POST',
        headers: {{ 'apikey': SB.key, 'Authorization': 'Bearer ' + SB.key, 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ p_email: v }})
      }}).then(function(r){{ return r.json(); }}).then(function(sim){{
        entrar.disabled = false; entrar.textContent = 'Entrar';
        if(sim === true){{ daCadeira(); fechaCortina(); proxima(); }}
        else {{ erro.textContent = 'Não achei esse e-mail na lista. Assina em um minuto aqui embaixo?'; }}
      }}).catch(function(){{
        entrar.disabled = false; entrar.textContent = 'Entrar';
        erro.textContent = 'Não deu para conferir agora. Tenta de novo?';
      }});
    }}
    entrar.addEventListener('click', verifica);
    em.addEventListener('keydown', function(e){{ if(e.key === 'Enter') verifica(); }});
    // assinou pela conversa: a cadeira é dada na hora e a cortina sobe
    window.addEventListener('foyer-assinou', function(){{ daCadeira(); fechaCortina(); }});
  }})();

  function vaiDupla(s, sentido){{
    if(virando) return;
    s = Math.max(0, Math.min(duplas.length - 1, s));
    if(emJanela()){{
      var lim = limiteAmostra();
      var par2 = duplas[s] || [0];
      if(par2[0] > lim){{ abreCortina(); return; }}
    }}
    if(s === d){{ pinta(); return; }}
    var anima = sentido && !mexeMenos.matches;
    if(!anima){{ d = s; pinta(); window.scrollTo({{ top: 0, behavior: 'smooth' }}); return; }}
    virando = true;
    // rede de segurança: nada pode deixar o leitor travado
    setTimeout(function(){{ virando = false; }}, 620);
    var parVelha = duplas[d];
    var sai = pgs[parVelha[sentido > 0 ? parVelha.length - 1 : 0]];
    sai.classList.add(sentido > 0 ? 'vira-sai-dir' : 'vira-sai-esq');
    setTimeout(function(){{
      sai.classList.remove('vira-sai-dir', 'vira-sai-esq');
      try{{
        // as duplas podem ter sido remontadas no meio da virada (resize)
        d = Math.max(0, Math.min(duplas.length - 1, s));
        pinta();
        var parNova = duplas[d] || [0];
        var entra = pgs[parNova[sentido > 0 ? 0 : parNova.length - 1]];
        if(entra){{
          entra.classList.add(sentido > 0 ? 'vira-entra-esq' : 'vira-entra-dir');
          setTimeout(function(){{
            entra.classList.remove('vira-entra-esq', 'vira-entra-dir');
          }}, 270);
        }}
        window.scrollTo({{ top: 0, behavior: 'smooth' }});
      }}catch(e){{}}
      setTimeout(function(){{ virando = false; }}, 270);
    }}, 230);
  }}
  function proxima(){{ vaiDupla(d + 1, 1); }}
  function anterior(){{ vaiDupla(d - 1, -1); }}

  // o convite no canto da página
  pgs.forEach(function(p){{
    if(p.classList.contains('rv-back')) return;
    var c = document.createElement('button');
    c.className = 'rv-canto'; c.type = 'button';
    c.setAttribute('aria-label', 'Virar a página');
    c.addEventListener('click', proxima);
    p.appendChild(c);
  }});

  document.getElementById('rv-ant').addEventListener('click', anterior);
  document.getElementById('rv-prox').addEventListener('click', proxima);
  // o código do cupom copia com um toque
  document.querySelectorAll('[data-copia-cupom]').forEach(function(bt){{
    bt.addEventListener('click', function(){{
      var cod = bt.getAttribute('data-copia-cupom');
      var em = bt.querySelector('em'), antes = em ? em.textContent : '';
      function avisa(){{ if(em){{ em.textContent = 'copiado!'; setTimeout(function(){{ em.textContent = antes; }}, 1600); }} }}
      if(navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(cod).then(avisa, avisa);
      else avisa();
    }});
  }});
  document.addEventListener('keydown', function(e){{
    if(e.target.closest && e.target.closest('input, [contenteditable]')) return;
    if(e.key === 'ArrowRight') proxima();
    if(e.key === 'ArrowLeft') anterior();
    if(e.key === 'Escape' && document.body.classList.contains('rv-sala')) salaSai();
  }});
  // toque duplo na página: alterna o modo "largura da tela" (corpo maior, rolagem vertical)
  var tqTrava = 0;
  function alternaLargura(){{
    // no toque, o navegador ainda sintetiza um dblclick: um gesto, uma alternância
    var agoraT = Date.now();
    if(agoraT - tqTrava < 500) return;
    tqTrava = agoraT;
    var palco = document.getElementById('rv-palco');
    var par = duplas[d] || [0];
    var w = palco.clientWidth || document.documentElement.clientWidth - 28;
    var cheia = Math.min(1, w / (726 * par.length));
    var h = window.innerHeight - (document.body.classList.contains('rv-sala') ? 96 : 200);
    var justa = Math.min(cheia, Math.max(0.3, h / 978));
    var ampliada = Math.min(1, cheia * 1.75);
    if(!modoLargura && ampliada - justa < 0.05) return;   // não faria diferença nesta tela
    modoLargura = !modoLargura;
    escala();
    var t = document.createElement('div');
    t.className = 'rv-toast';
    t.textContent = modoLargura ? 'Zoom de leitura: arraste a página · toque duas vezes para voltar'
                                : 'Página inteira de volta';
    document.body.appendChild(t);
    setTimeout(function(){{ t.remove(); }}, 2600);
  }}
  var x0 = null, y0 = null, tqUlt = 0;
  document.addEventListener('touchstart', function(e){{
    x0 = e.touches[0].clientX; y0 = e.touches[0].clientY;
  }}, {{passive:true}});
  document.addEventListener('touchend', function(e){{
    if(x0 == null) return;
    var dx = e.changedTouches[0].clientX - x0;
    var dy = e.changedTouches[0].clientY - y0;
    if(Math.abs(dx) > 60){{ if(!modoLargura) (dx < 0 ? proxima : anterior)(); tqUlt = 0; }}
    else if(Math.abs(dx) < 24 && Math.abs(dy) < 24 && e.target.closest && e.target.closest('.rv-pg')){{
      var agora = Date.now();
      if(agora - tqUlt < 340){{ alternaLargura(); tqUlt = 0; }}
      else tqUlt = agora;
    }}
    x0 = null; y0 = null;
  }}, {{passive:true}});
  document.addEventListener('dblclick', function(e){{
    if(e.target.closest && e.target.closest('.rv-pg') && !e.target.closest('a, button')) alternaLargura();
  }});

  // sala de leitura
  function salaEntra(){{ document.body.classList.add('rv-sala'); window.scrollTo({{ top: 0 }}); pinta(); }}
  function salaSai(){{ document.body.classList.remove('rv-sala'); pinta(); }}
  document.getElementById('rv-sala').addEventListener('click', function(){{
    document.body.classList.contains('rv-sala') ? salaSai() : salaEntra();
  }});
  document.getElementById('rv-sala-sair').addEventListener('click', salaSai);

  // arranque: mede, monta as duplas e volta para onde a fita ficou
  function arranca(){{
    document.body.classList.add('rv-duplo-ok');
    document.body.classList.toggle('rv-duplo', mqDuplo.matches);
    montaDuplas();
    encaixa();
    renumeraSumario();
    var guardada = 0;
    try{{ guardada = parseInt(localStorage.getItem('rv-fita-' + NUM_ED) || '0', 10) || 0; }}catch(e){{}}
    if(emJanela() && guardada > limiteAmostra()) guardada = 0;   // a fita respeita a cortina
    if(guardada > 0 && guardada < pgs.length){{
      d = duplaDe(guardada);
      var t = document.createElement('div');
      t.className = 'rv-toast';
      t.textContent = 'A fita marcou onde você parou: página ' + (guardada + 1);
      document.body.appendChild(t);
      setTimeout(function(){{ t.remove(); }}, 4400);
    }}
    pinta();
  }}
  function reflui(){{
    // cancela virada pendente: as duplas vão mudar debaixo dela
    virando = false;
    pgs.forEach(function(p){{ p.classList.remove('vira-sai-dir', 'vira-sai-esq', 'vira-entra-dir', 'vira-entra-esq'); }});
    document.body.classList.toggle('rv-duplo', mqDuplo.matches);
    var ancora = (duplas[d] || [0])[0];
    montaDuplas();
    encaixa();
    renumeraSumario();
    d = duplaDe(ancora);
    pinta();
  }}
  if(mqDuplo.addEventListener) mqDuplo.addEventListener('change', reflui);
  window.addEventListener('resize', function(){{ requestAnimationFrame(pinta); }});
  if(document.fonts && document.fonts.ready) document.fonts.ready.then(function(){{ try{{ diagrama(); reflui(); }}catch(e){{}} }});
  window.addEventListener('load', function(){{ try{{ diagrama(); reflui(); }}catch(e){{}} }});
  arranca();
}})();
</script>''')

_ESTANTE_CSS = '''<style>
/* a estante: as edições em pé, como numa prateleira de casa */
.estante{ position:relative; padding:26px 18px 0; }
.est-prateleira{ display:flex; align-items:flex-end; gap:26px; flex-wrap:wrap;
  padding:0 12px 0; min-height:340px; }
.est-rev{ position:relative; display:block; text-decoration:none; color:var(--ink);
  width:214px; transition:transform .22s ease; transform-origin:bottom center; }
.est-rev:hover{ transform:translateY(-14px) rotate(-1deg); }
.est-rev:focus-visible{ outline:3px solid var(--gold); outline-offset:4px; }
.est-capa{ position:relative; display:block; border:3px solid var(--ink); background:var(--wine);
  aspect-ratio:3/4.05; overflow:hidden;
  box-shadow:6px 0 0 -2px #d8cdb4, 9px 0 0 -3px var(--ink), 8px 10px 24px rgba(35,8,5,.3); }
.est-capa img{ width:100%; height:100%; object-fit:cover; display:block; }
.est-capa .veu{ position:absolute; inset:0;
  background:linear-gradient(180deg, rgba(35,8,5,.55), transparent 34%, transparent 62%, rgba(35,8,5,.8)); }
.est-capa .lg{ position:absolute; top:8px; left:10px; right:10px; }
.est-capa .lg img{ width:100%; height:auto; object-fit:contain; filter:drop-shadow(0 1px 6px rgba(0,0,0,.6)); }
.est-selo{ position:absolute; top:10px; right:-8px; z-index:3; background:var(--gold); color:#16100D;
  font-family:var(--mono); font-size:.52rem; font-weight:700; letter-spacing:.12em;
  text-transform:uppercase; padding:6px 10px; box-shadow:2px 3px 0 rgba(0,0,0,.35);
  transform:rotate(3deg); }
.est-capa .mch{ position:absolute; left:12px; right:12px; bottom:10px; color:#fff;
  font-family:var(--didone); font-size:1.05rem; line-height:1.06;
  text-shadow:0 2px 10px rgba(0,0,0,.7); }
.est-rot{ display:block; margin-top:10px; font-family:var(--mono); font-size:.56rem; letter-spacing:.16em;
  text-transform:uppercase; color:var(--ink-soft); text-align:center; }
.est-rot b{ color:var(--ink); }
/* a próxima edição: ainda na gráfica */
.est-fantasma{ width:214px; }
.est-fantasma .est-capa{ background:var(--paper-2); border-style:dashed; box-shadow:none;
  display:flex; align-items:center; justify-content:center; text-align:center; }
.est-fantasma .est-capa span{ font-family:var(--mono); font-size:.6rem; letter-spacing:.18em;
  text-transform:uppercase; color:var(--ink-soft); padding:0 18px; line-height:2; }
/* a madeira da prateleira */
.est-tabua{ height:16px; border:3px solid var(--ink); background:var(--wine);
  box-shadow:0 8px 0 -4px rgba(35,8,5,.35); margin-top:-3px; }
@media (max-width:640px){ .est-prateleira{ justify-content:center; } }
</style>'''

def revista_listagem():
    prox = (max(int(e.get('numero', 0)) for e in EDICOES) + 1) if EDICOES else 1
    revs = ''
    for e in ED_PUB:
        capa = e.get('capa', {})
        img = (f'<img src="{_rvesc(wiximg(capa.get("img", ""), 800, 1000))}" alt="" loading="lazy" '
               'onerror="this.style.display=\'none\'">') if capa.get('img') else ''
        _iso_e = _rv_iso_edicao(e)
        _lib_e = ((datetime.strptime(_iso_e, '%Y-%m-%d')
                   + __import__('datetime').timedelta(days=1)).strftime('%Y-%m-%d')
                  if _iso_e else '')
        revs += f'''
      <a class="est-rev" data-libera="{_lib_e}" href="revista-ed-{e.get("numero")}.html" aria-label="Ler a edição {e.get("numero")}">
        <span class="est-capa">{img}<span class="veu"></span>
          <span class="lg"><img src="assets/logo/foyer-horizontal-gold.png" alt="FOYER"></span>
          <span class="mch">{_rvesc(capa.get("manchete") or e.get("titulo", ""))}</span>
        </span>
        <span class="est-rot"><b>Nº {e.get("numero")}</b> · {_rvesc(e.get("dataEdicao", ""))}</span>
      </a>'''
    fantasma = f'''
      <span class="est-rev est-fantasma" aria-hidden="true">
        <span class="est-capa"><span>Nº {prox}<br>em fechamento<br>na redação</span></span>
        <span class="est-rot">assinantes leem quinta</span>
      </span>'''
    selo_js = ('<script>(function(){var d=new Date(),p=function(n){return (n<10?"0":"")+n};'
               'var hoje=d.getFullYear()+"-"+p(d.getMonth()+1)+"-"+p(d.getDate());'
               'document.querySelectorAll(".est-rev[data-libera]").forEach(function(a){'
               'if(a.dataset.libera&&hoje<a.dataset.libera){'
               'var s=document.createElement("span");s.className="est-selo";'
               's.textContent="🎟 assinantes leem hoje";a.querySelector(".est-capa").appendChild(s);}});})();</script>')
    return (_ESTANTE_CSS +
            f'<div class="estante"><div class="est-prateleira">{revs}{fantasma}</div>'
            '<div class="est-tabua"></div></div>' + selo_js)

revista_body = band('Newsletter semanal', 'A Revista do Foyer',
                    'Toda sexta, uma edição fechada — como uma revista impressa, para ler na tela ou baixar') + f'''
<main id="conteudo" class="wrap">
  <div class="rev-hero" id="assinar">
    <div class="rev-copy">
      <h2>Uma revista de verdade, toda quinta para assinantes</h2>
      <p>A semana do teatro brasileiro editada com começo, meio e fim: reportagem de capa, o melhor da semana do site, conteúdo exclusivo, cartazes e agenda — diagramada como uma revista impressa.</p>
      <div class="feats">
        <span>Edição fechada semanal — sem rolagem infinita</span>
        <span>Leia no site como revista ou baixe o PDF</span>
        <span>Grátis no seu e-mail, toda quinta às 7h — um dia antes de todo mundo</span>
      </div>
    </div>
    <div class="signup-card" id="signup-conversa">
      <h3>Assinante lê na quinta, às 7h</h3>
      <p class="sg-chamada">Uma edição fechada, com começo, meio e fim, na sua caixa de entrada. De graça.</p>
      <button type="button" class="sg-abrir" data-conversa>🎟 Quero a minha</button>
      <span class="fine">Sem spam, cancele quando quiser. Nunca vendemos seus dados. <a href="privacidade.html">Privacidade</a></span>
    </div>
  </div>

  <div class="sec-head">
    <h2>Edições</h2>
    <span class="note">Fechadas na Coxia, uma por semana</span>
  </div>
  {revista_listagem()}
</main>
'''
# A revista não recebe anúncio de rede. Ela é o que o leitor ganha por ter
# deixado o e-mail, e é o espaço que a casa vende a preço de capa ao
# anunciante direto — anúncio automático de terceiro ali enfraquece os dois.
# (ordem do Pedro, 02/08/2026)

# ---------------------------------------------------------------- ENCICLOPÉDIA (pessoas do acervo)
try:
    ENC = _json.load(open(os.path.join(ROOT, 'import/enciclopedia.json')))
except Exception:
    ENC = {'pessoas': {}, 'porMateria': {}, 'porVideo': {}}
PESSOAS = ENC.get('pessoas', {})
# a moderação vale também aqui (12/10/2026): se o enciclopedia.py falhar no
# deploy e o mapeamento salvo for antigo, o verbete excluído na Coxia não volta
for _x in _excluidos_enc():
    PESSOAS.pop(_x, None)
_NOME2SLUG = {pp.get('nome', ''): sp for sp, pp in PESSOAS.items() if pp.get('nome')}
POR_MATERIA = ENC.get('porMateria', {})
POR_VIDEO = ENC.get('porVideo', {})
# Só os CONVIDADOS de cada episódio, título primeiro e sem apresentador
# (auditoria de 10/10/2026): POR_VIDEO tem também quem a descrição só
# menciona, e o card do programa dizia "Com Ayrton Senna" e "Com Shakespeare".
# Mapeamento antigo, sem a chave: quem tem papel 'convidado' no episódio.
if 'convidadosPorVideo' in ENC:
    CONV_POR_VIDEO = ENC['convidadosPorVideo']
else:
    CONV_POR_VIDEO = {}
    for _vid, _sps in POR_VIDEO.items():
        CONV_POR_VIDEO[_vid] = [_s for _s in _sps if any(
            _a.get('papel') == 'convidado' and _vid in (_a.get('url') or '')
            for _a in (ENC.get('pessoas', {}).get(_s) or {}).get('aparicoes', []))]

_WIKI_PAL = {'actriz': 'atriz', 'actor': 'ator', 'realizador': 'diretor', 'realizadora': 'diretora',
             'argumentista': 'roteirista', 'guionista': 'roteirista',
             'dobrador': 'dublador', 'dobradora': 'dubladora'}

def _desc_wiki(d):
    """A descrição curta da Wikipédia, arrumada para o subtítulo do verbete
    (vistoria de 06/10/2026): grafia do Brasil (actriz -> atriz), maiúscula só
    na primeira letra (preserva 'Letícia Novaes', 'EAD'), descarta o que não
    descreve função ('nome artístico de…', 'pseudônimo…') e, quando a Wikipédia
    lista cinco ou seis profissões, fica com a primeira e a última com o
    gentílico ('Ator e radialista brasileiro')."""
    d = _re.sub(r'\s+', ' ', (d or '')).strip()
    if not d:
        return ''
    if _re.match(r'^(nome art[íi]stico|pseud[ôo]nimo|fundador|fundadora|é um|é uma|um dos|uma das)\b', d, _re.I):
        return ''
    # adjetivo de elogio não é ofício ("célebre dramaturgo"), 12/10/2026
    d = _re.sub(r'^(?:c[ée]lebre|famos[oa]|renomad[oa]|premiad[oa]|consagrad[oa]|aclamad[oa])\s+', '', d, flags=_re.I)
    if not d:
        return ''
    d = _re.sub(r'\b(actriz|actor|realizadora?|argumentista|guionista|dobradora?)\b',
                lambda m: _WIKI_PAL.get(m.group(1).lower(), m.group(1)), d, flags=_re.I)
    # a lista se parte nas vírgulas e só no primeiro ' e ' depois da última
    # vírgula: o resto é a última função inteira (auditoria de 10/10/2026: o
    # 'cronista de costumes e de futebol' de Nelson Rodrigues virava 'de futebol')
    partes = _re.split(r',\s*', d)
    partes = partes[:-1] + _re.split(r'\s+e\s+', partes[-1], maxsplit=1)
    if len(partes) > 3:
        # as DUAS PRIMEIRAS profissões, que a Wikipédia põe em ordem de
        # importância, mais o gentílico do fim (auditoria de 12/10/2026: a
        # primeira e a última davam "Cantor e político" para Gilberto Gil e
        # "Cantor e diplomata" para Vinicius de Moraes)
        _gent = _re.search(r'\s((?:norte|sul|luso|ítalo|ibero|afro|franco|anglo)-)?([a-zà-ú]+(?:o|a|ês|esa|ense|ano|ana|eiro|eira|ino|ina|eu|eia|aco|aca))$',
                           partes[-1].strip())
        d = f'{partes[0]} e {partes[1]}' + (f' {_gent.group(0).strip()}' if _gent and len(partes[-1].split()) > 1 else '')
    return d[0].upper() + d[1:]

# ---- o verbete ganha corpo (05/10/2026, pedido do Pedro: "a Wikipédia das
# pessoas do teatro"). Cada pessoa junta, nesta ordem de força:
#   1. o que foi escrito à mão na Coxia (import/enciclopedia-regras.json, "pessoas")
#   2. a equipe do FOYER (import/equipe.json) e os colunistas (import/opiniao.json)
#   3. a Wikipédia em português (import/enciclopedia-wiki.json, tools/enciclopedia_wiki.py)
#   4. o que o próprio acervo diz (função deduzida do texto, datas, aparições)
try:
    _WIKI = _json.load(open(os.path.join(ROOT, 'import/enciclopedia-wiki.json')))
except Exception:
    _WIKI = {}
try:
    _REGRAS_ENC = _json.load(open(os.path.join(ROOT, 'import/enciclopedia-regras.json')))
except Exception:
    _REGRAS_ENC = {}
try:
    _EQ_ENC = _json.load(open(os.path.join(ROOT, 'import/equipe.json'))).get('usuarios', [])
except Exception:
    _EQ_ENC = []

def _slug_enc(n):
    import unicodedata as _u2
    n = _u2.normalize('NFKD', n or '').encode('ascii', 'ignore').decode()
    return _re.sub(r'[^a-zA-Z0-9]+', '-', n).strip('-').lower()[:70]

_EQ_POR_SLUG = {_slug_enc(u.get('nome', '')): u for u in _EQ_ENC if u.get('nome')}
_COL_POR_SLUG = {_slug_enc(c.get('nome', '')): c for c in _OPINIAO.get('colunistas', []) if c.get('nome')}
_MAT_POR_SLUG = {m['slug']: m for m in MATERIAS}

def _funcao_bonita(fs):
    """['Direção', 'Diretor', 'Figurino'] -> 'Direção · Figurino' (sem repetir a mesma ideia)."""
    base = {'Diretor': 'Direção', 'Diretora': 'Direção', 'Encenador': 'Direção', 'Encenadora': 'Direção',
            'Dramaturgo': 'Dramaturgia', 'Dramaturga': 'Dramaturgia', 'Autor': 'Dramaturgia', 'Autora': 'Dramaturgia',
            'Ator': 'Ator', 'Atriz': 'Atriz', 'Atuação': 'Atuação', 'Produtor': 'Produção', 'Produtora': 'Produção',
            'Coreógrafo': 'Coreografia', 'Coreógrafa': 'Coreografia', 'Cenógrafo': 'Cenografia', 'Cenógrafa': 'Cenografia',
            'Iluminador': 'Iluminação', 'Iluminadora': 'Iluminação', 'Compositor': 'Música', 'Compositora': 'Música',
            'Cantor': 'Cantor', 'Cantora': 'Cantora', 'Músico': 'Música', 'Musicista': 'Música',
            'Apresentador': 'Apresentação', 'Apresentadora': 'Apresentação'}
    out = []
    for f in fs or []:
        b = base.get(f, f)
        if b == 'Atuação' and any(x in out for x in ('Ator', 'Atriz')):
            continue
        if b in ('Ator', 'Atriz') and 'Atuação' in out:
            out[out.index('Atuação')] = b
            continue
        if b not in out:
            out.append(b)
    return ' · '.join(out[:3])

_CO = {}   # slug -> Counter de quem aparece junto (relacionados)
import collections as _coll
# "Aparece junto com" é quem divide a matéria ou o episódio como assunto
# (auditoria de 12/10/2026): a editora que assina entrava em 2.437 dos 3.180
# verbetes. Fica de fora quem assina a matéria, a equipe do FOYER e quem
# apresenta o programa; o crédito de foto já não entra em porMateria.
_CO_FORA = set(_EQ_POR_SLUG) | {_slug_enc(n) for _v in (_REGRAS_ENC.get('apresentadores') or {}).values()
                                for n in _re.split(r'\s*[,;]\s*|\s+e\s+', _v or '') if n.strip()}
def _autores_da(slug_mat):
    _m = _MAT_POR_SLUG.get(slug_mat) or {}
    return {_slug_enc(_n) for _n in _re.split(r'\s+e\s+', str(_m.get('author') or '')) if _n.strip()}
_CO_LISTAS = ([[s for s in _l if s not in _CO_FORA and s not in _autores_da(_k)] for _k, _l in POR_MATERIA.items()]
              + [[s for s in _l if s not in _CO_FORA] for _l in POR_VIDEO.values()])
for _lista in _CO_LISTAS:
    for _a in _lista:
        _c = _CO.setdefault(_a, _coll.Counter())
        for _b in _lista:
            if _b != _a:
                _c[_b] += 1

for _sp, _p in PESSOAS.items():
    _aj = (_REGRAS_ENC.get('pessoas') or {}).get(_sp) or {}
    _eq = _EQ_POR_SLUG.get(_sp) or {}
    _col = _COL_POR_SLUG.get(_sp) or {}
    _w = _WIKI.get(_sp) if (_WIKI.get(_sp) or {}).get('url') else {}
    _p['nome'] = _aj.get('nome') or _p['nome']
    _p['funcao'] = (_aj.get('funcao') or _eq.get('cargo') or _col.get('funcao')
                    or _desc_wiki(_w.get('descricao')) or _funcao_bonita(_p.get('funcoes')))
    if _aj.get('bio'):
        _p['bio'], _p['bioFonte'] = _aj['bio'], ''
    elif _eq.get('bio'):
        _p['bio'], _p['bioFonte'] = _eq['bio'], ''
    elif _w.get('resumo'):
        _p['bio'], _p['bioFonte'] = _w['resumo'], _w['url']
    else:
        _p['bio'], _p['bioFonte'] = '', ''
    if _aj.get('foto'):
        _p['foto'], _p['fotoCredito'], _p['fotoLink'] = _aj['foto'], _aj.get('fotoCredito', ''), ''
    elif _eq.get('foto') or _col.get('foto'):
        _p['foto'], _p['fotoCredito'], _p['fotoLink'] = (_eq.get('foto') or _col.get('foto')), 'Arquivo FOYER', ''
    elif _w.get('foto') and _w.get('fotoLicenca') and '/wikipedia/commons/' in _w['foto']:
        # só foto do Commons com licença livre conferida (tools/enciclopedia_wiki.py
        # --licencas). Sem autor e licença guardados, a foto não é usada:
        # auditoria de 12/10/2026, 24 verbetes usavam foto de uso restrito
        _p['foto'], _p['fotoCredito'], _p['fotoLink'] = _w['foto'], 'Wikimedia Commons', _w.get('fotoPagina', '')
        _p['fotoAutor'], _p['fotoLicenca'], _p['fotoLicencaUrl'] = (
            _w.get('fotoAutor', ''), _w.get('fotoLicenca', ''), _w.get('fotoLicencaUrl', ''))
    else:
        _p['foto'], _p['fotoCredito'], _p['fotoLink'] = '', '', ''
    _p['redes'] = {k: v for k, v in (_aj.get('redes') or {}).items() if v}
    _p['wikiUrl'] = _w.get('url', '')
    # é gente com prova: ajuste na Coxia, equipe, colunista, página da
    # Wikipédia aceita como pessoa, ou o texto lhe dá ofício (enciclopedia.py)
    _p['confirmada'] = bool(_aj.get('funcao') or _aj.get('bio') or _eq or _col or _w.get('url') or _p.get('gente'))
    _p['relacionados'] = [s for s, _n in _CO.get(_sp, _coll.Counter()).most_common(12) if s in PESSOAS][:8]
    _datas = sorted(a.get('data', '') for a in _p['aparicoes'] if a.get('data'))
    _p['desde'] = _datas[0][:4] if _datas else ''
    _p['primeira'] = _datas[0] if _datas else ''
    _p['ultima'] = _datas[-1] if _datas else ''

# 'mencionado': o nome está só na descrição do episódio, sem ser convidado
# 'foto': assina a foto da matéria (12/10/2026), não é citado(a) no texto
_PAPEL_ROT = {'autor': 'Assina', 'citado': 'Citado(a)', 'convidado': 'Convidado(a)', 'apresenta': 'Apresenta', 'tema': 'Tema',
              'mencionado': 'Citado(a) no episódio', 'foto': 'Foto na matéria'}

def _papeis_resumo(aps):
    ps = {a['papel'] for a in aps}
    out = []
    if 'autor' in ps: out.append('assina no FOYER')
    if 'apresenta' in ps: out.append('apresenta programa')
    if 'convidado' in ps or 'mencionado' in ps: out.append('nos programas')
    if 'citado' in ps or 'tema' in ps: out.append('nas matérias')
    if 'foto' in ps: out.append('fotos no FOYER')
    return ' · '.join(out) or 'no acervo'

def _n_cit(pp):
    """Aparições que contam para o ranking: o crédito de foto fica de fora
    (auditoria de 12/10/2026: fotógrafos lideravam 'Os mais citados')."""
    return sum(1 for a in pp.get('aparicoes', []) if a.get('papel') != 'foto')

def _ap_txt(pp):
    """'1 aparição', '12 aparições' ou, para quem só assina foto, '3 fotos'
    (auditoria de 12/10/2026: saía '1 aparições')."""
    n = _n_cit(pp)
    if not n:
        f = len(pp.get('aparicoes', []))
        return f'{f} foto' + ('s' if f != 1 else '')
    return f'{n} aparição' if n == 1 else f'{n} aparições'

def _num_br(n):
    return f'{n:,}'.replace(',', '.')

def _enc_data(iso):
    try:
        _y, _m, _d = iso.split('-')
        return f'{_d}.{_m}.{_y[2:]}'
    except Exception:
        return ''

def _enc_data_longa(iso):
    try:
        _y, _m, _d = iso.split('-')
        return f'{int(_d)} de {_MESES_PT[int(_m)-1]} de {_y}'
    except Exception:
        return ''

def _vid_id(url):
    _m = _re.search(r'[?&]v=([\w-]{6,})', url or '')
    return _m.group(1) if _m else ''

def _foto_wm(url, w):
    """Foto da Wikimedia na largura pedida (120, 250 ou 500: tamanhos oficiais).
    O arquivo original (upload.wikimedia.org) é limitado por IP e devolvia 429;
    a miniatura em thumb.wikimedia.org não. Vistoria de 06/10/2026."""
    if not url or 'wikimedia.org/wikipedia/' not in url:
        return url
    u = url.split('?')[0]
    m = _re.match(r'https?://(?:upload|thumb)\.wikimedia\.org/wikipedia/([a-z]+)/thumb/([0-9a-f])/([0-9a-f]{2})/([^/]+)/\d+px-(.+)$', u)
    if m:
        proj, a, ab, arq, resto = m.groups()
        return f'https://thumb.wikimedia.org/wikipedia/{proj}/thumb/{a}/{ab}/{arq}/{w}px-{resto}'
    m = _re.match(r'https?://upload\.wikimedia\.org/wikipedia/([a-z]+)/([0-9a-f])/([0-9a-f]{2})/([^/]+)$', u)
    if m:
        proj, a, ab, arq = m.groups()
        fim = arq + ('.png' if arq.lower().endswith('.svg') else '')
        return f'https://thumb.wikimedia.org/wikipedia/{proj}/thumb/{a}/{ab}/{arq}/{w}px-{fim}'
    return url

# ---- cópia local das fotos da Wikimedia (auditoria de 12/10/2026). O hotlink
# de thumb.wikimedia.org trazia JPEG pesado, dependia de outro servidor e a
# prévia de link do Facebook recebia 403 (a Wikimedia barra o robô da Meta).
# Na montagem, cada foto (já com licença livre conferida) é baixada uma vez,
# em 500 px, e vira assets/thumbs/pessoas/<arquivo>-500.jpg (prévia de link e
# tela retina), -250.webp e -120.webp. A pasta assets/thumbs fica fora do git
# e é guardada entre publicações pelo cache do GitHub Actions, como as outras
# miniaturas. Até POR_RODADA downloads por montagem, com User-Agent e pausa:
# o que faltar segue no hotlink e é baixado nas próximas.
_PESSOA_FOTO_DIR = 'assets/thumbs/pessoas'
_PESSOA_FOTO_POR_RODADA = int(os.environ.get('FOYER_FOTOS_POR_RODADA', '150'))
_PESSOA_FOTO_CACHE = {}
_PESSOA_FOTO_BAIXADAS = [0, 0]   # baixadas nesta montagem, falhas

def _foto_local(url):
    """{120: 'assets/...webp', 250: ..., 500: '...jpg'} da foto da Wikimedia,
    ou None se não deu para ter a cópia local (fica o hotlink)."""
    if not url or 'wikimedia.org/wikipedia/' not in url or not _PIL_OK:
        return None
    if url in _PESSOA_FOTO_CACHE:
        return _PESSOA_FOTO_CACHE[url]
    import hashlib as _hl, urllib.request, urllib.parse, urllib.error
    src500 = _foto_wm(url, 500)
    nome = _re.sub(r'[^A-Za-z0-9]+', '-', urllib.parse.unquote(src500.rsplit('/', 1)[-1]).rsplit('.', 1)[0])[:60].strip('-')
    base = f'{_PESSOA_FOTO_DIR}/{nome}-{_hl.sha1(src500.encode()).hexdigest()[:8]}'
    out = {120: base + '-120.webp', 250: base + '-250.webp', 500: base + '-500.jpg'}
    if all(os.path.exists(os.path.join(ROOT, f)) for f in out.values()):
        _PESSOA_FOTO_CACHE[url] = out
        return out
    if _PESSOA_FOTO_BAIXADAS[0] >= _PESSOA_FOTO_POR_RODADA or _PESSOA_FOTO_BAIXADAS[1] >= 20:
        _PESSOA_FOTO_CACHE[url] = None
        return None
    try:
        import io as _io, time as _time
        req = urllib.request.Request(src500, headers={'User-Agent': 'FOYER-enciclopedia/1.0 (https://foyer.digital; contato@foyer.digital)'})
        with urllib.request.urlopen(req, timeout=25) as r:
            dados = r.read()
        im = _PILImage.open(_io.BytesIO(dados))
        im = im.convert('RGB')
        os.makedirs(os.path.join(ROOT, _PESSOA_FOTO_DIR), exist_ok=True)
        if im.width > 500:
            im = im.resize((500, max(1, round(im.height * 500 / im.width))), _PILImage.LANCZOS)
        im.save(os.path.join(ROOT, out[500]), 'JPEG', quality=82, optimize=True, progressive=True)
        for w in (250, 120):
            iw = im.resize((w, max(1, round(im.height * w / im.width))), _PILImage.LANCZOS) if im.width > w else im
            iw.save(os.path.join(ROOT, out[w]), 'WEBP', quality=76, method=4)
        _PESSOA_FOTO_BAIXADAS[0] += 1
        _time.sleep(1)   # um pedido por segundo: a Wikimedia responde 429 a rajadas
        _PESSOA_FOTO_CACHE[url] = out
        return out
    except urllib.error.HTTPError as _e:
        # 429 é "devagar": para de baixar nesta montagem e segue no hotlink
        _PESSOA_FOTO_BAIXADAS[1] += 20 if _e.code == 429 else 1
        _PESSOA_FOTO_CACHE[url] = None
        return None
    except Exception:
        _PESSOA_FOTO_BAIXADAS[1] += 1
        _PESSOA_FOTO_CACHE[url] = None
        return None

def _foto_og(p):
    """Imagem da prévia de link e do JSON-LD: a cópia local (500 px, JPEG) ou,
    sem ela, a miniatura da Wikimedia; foto da casa vai como está."""
    f = p.get('foto') or ''
    if not f:
        return None
    if f.startswith('http'):
        loc = _foto_local(f)
        return loc[500] if loc else _foto_wm(f, 500)
    return _og_src(f)

def _foto_verbete(p, tam='grande'):
    if p.get('foto'):
        if p['foto'].startswith('http'):
            # avatar de 44 px pede 120; cartão e cabeçalho do verbete, 250 (500 em tela retina)
            w1, w2 = (120, 250) if tam == 'mini' else (250, 500)
            loc = _foto_local(p['foto'])
            if loc:
                src, src2 = loc[w1], loc[w2]
            else:
                src, src2 = _foto_wm(p['foto'], w1), _foto_wm(p['foto'], w2)
            _ss = f' srcset="{_html.escape(src, quote=True)} 1x, {_html.escape(src2, quote=True)} 2x"' if src2 != src else ''
        else:
            src, _ss = wiximg(p['foto'], 480, 480), ''
        # foto que sumiu da origem (arquivo apagado do Wikimedia Commons, como o
        # de Myra Ruiz) vira a inicial do nome, sem ícone de imagem quebrada
        _err = ("this.onerror=null;var s=this.parentNode,i=document.createElement('i');"
                "i.textContent=(this.alt||'F').charAt(0);s.classList.add('ini');s.innerHTML='';s.appendChild(i)")
        # a foto do cabeçalho do verbete está na primeira tela: carrega já, com
        # prioridade (auditoria de 12/10/2026: era lazy e atrasava o LCP)
        _carga = 'loading="eager" fetchpriority="high"' if tam == 'grande' else 'loading="lazy"'
        _dim = ' width="200" height="200"' if tam == 'grande' else (' width="44" height="44"' if tam == 'mini' else '')
        return (f'<span class="vb-foto {tam}"><img src="{_html.escape(src, quote=True)}"{_ss} alt="{safe(p["nome"])}"{_dim} {_carga} '
                f'onerror="{_html.escape(_err, quote=True)}"></span>')
    return f'<span class="vb-foto {tam} ini"><i>{safe((p["nome"] or "F")[:1])}</i></span>'

def _em_cartaz_de(p):
    """Matérias desta pessoa com evento ainda em cartaz."""
    hoje = datetime.now(timezone.utc).date().isoformat()
    out = []
    for a in p['aparicoes']:
        if a['tipo'] != 'materia':
            continue
        m = _MAT_POR_SLUG.get(a['url'].replace('post-', '', 1).replace('.html', ''))
        ev = (m or {}).get('evento') or {}
        if ev.get('inicio') and (ev.get('fim') or ev['inicio']) >= hoje:
            out.append((m, ev))
    return out[:3]

# A ABERTURA DO VERBETE COM A VOZ DO FOYER (auditoria de SEO de 21/11/2026).
# Quase todo verbete abria com a frase da Wikipédia, e 1.400 páginas com o
# mesmo texto de outro site pesam na avaliação do site inteiro. Agora a
# primeira coisa do verbete, a descrição da página e a do dado estruturado são
# o que só o FOYER sabe: em quantas matérias a pessoa aparece, de quando a
# quando, a mais recente, em que programa esteve. Tudo contado do acervo; o
# resumo da Wikipédia continua abaixo, com a atribuição.
_MESES_ABRE = ('janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
               'agosto', 'setembro', 'outubro', 'novembro', 'dezembro')

def _mes_ano(d):
    try:
        return f'{_MESES_ABRE[int(d[5:7]) - 1]} de {d[:4]}'
    except Exception:
        return d[:4]

def _abertura_foyer(p):
    aps = p.get('aparicoes') or []
    nome = p['nome']
    mats = {}
    for a in aps:
        if a['tipo'] == 'materia' and a.get('papel') != 'foto':
            mats.setdefault(a['url'], a)
    mats = sorted(mats.values(), key=lambda a: a.get('data', ''))
    assina = sum(1 for a in mats if a.get('papel') == 'autor')
    tema = sum(1 for a in mats if a.get('papel') == 'tema')
    frases = []
    _n = lambda x: f'{x:,}'.replace(',', '.')
    if assina and assina * 2 >= len(mats):
        # quem escreve na casa: conta o que assina, não as menções
        frases.append(f'{nome} assina {_n(assina)} texto{"s" if assina != 1 else ""} no FOYER')
    elif mats:
        anos = sorted({a['data'][:4] for a in mats if a.get('data')})
        quando = (f', entre {anos[0]} e {anos[-1]}' if len(anos) > 1 else (f', em {anos[0]}' if anos else ''))
        f = f'{nome} aparece em {_n(len(mats))} matéria{"s" if len(mats) != 1 else ""} do FOYER{quando}'
        if tema:
            f += (f', e é o assunto principal de {tema} delas' if len(mats) > 1 and tema > 1
                  else (', e é o assunto principal de uma delas' if len(mats) > 1 else ', como assunto principal'))
        frases.append(f)
        ult = mats[-1]
        if len(mats) > 1 and ult.get('titulo'):
            frases.append(f'A mais recente, de {_mes_ano(ult.get("data", ""))}, é “{ult["titulo"].strip()}”')
    progs = {}
    for a in aps:
        if a['tipo'] != 'materia' and a.get('papel') in ('convidado', 'apresenta'):
            prog = a['titulo'].partition(': ')[0].strip()
            if prog:
                progs.setdefault((a['papel'], prog), set()).add((a.get('data') or '')[:4])
    apres = [k[1] for k in progs if k[0] == 'apresenta']
    conv = [(k[1], sorted(x for x in v if x)) for k, v in progs.items() if k[0] == 'convidado' and k[1] not in apres]
    if apres:
        frases.append('Apresenta ' + ' e '.join(apres[:2]) + ' no canal do FOYER')
    if conv:
        partes = [prog + (f' ({", ".join(anos)})' if anos else '') for prog, anos in conv[:3]]
        frases.append('Esteve no ' + ', no '.join(partes[:-1]) + (' e no ' if len(partes) > 1 else '') + partes[-1])
    # em cartaz só como tema ou citado; quem assina a matéria não está no palco
    _hj = datetime.now(timezone.utc).date().isoformat()
    for a in aps:
        if a['tipo'] == 'materia' and a.get('papel') in ('tema', 'citado'):
            _ev = (_MAT_POR_SLUG.get(a['url'].replace('post-', '', 1).replace('.html', '')) or {}).get('evento') or {}
            if _ev.get('inicio') and (_ev.get('fim') or _ev['inicio']) >= _hj:
                frases.append('Está em cartaz agora, segundo as nossas matérias')
                break
    return '. '.join(frases) + '.' if frases else ''

def pessoa_page(sp, p):
    aps = p['aparicoes']
    mats = [a for a in aps if a['tipo'] == 'materia']
    eps = [a for a in aps if a['tipo'] != 'materia']
    n_mat, n_ep = len(mats), len(eps)
    funcao = p.get('funcao') or _papeis_resumo(aps)
    # ---- cabeçalho: foto, nome, função, bio, redes
    bio = ''
    if p.get('bio'):
        # o resumo é texto da Wikipédia, que é CC BY-SA 4.0: a atribuição diz
        # de onde veio e sob que licença (auditoria de 12/10/2026)
        fonte = (f' <span class="vb-fonte">Texto: <a href="{_html.escape(p["bioFonte"], quote=True)}" target="_blank" rel="noopener">Wikipédia</a>, '
                 f'<a href="https://creativecommons.org/licenses/by-sa/4.0/deed.pt-br" target="_blank" rel="noopener license">CC BY-SA 4.0</a></span>'
                 if p.get('bioFonte') else '')
        bio = f'<p class="vb-bio">{safe(p["bio"])}{fonte}</p>'
        _abre = _abertura_foyer(p)
        if _abre:
            bio = f'<p class="vb-abre">{safe(_abre)}</p>\n        ' + bio
    else:
        partes = []
        if n_mat: partes.append(f'{n_mat} matéria{"s" if n_mat != 1 else ""}')
        if n_ep: partes.append(f'{n_ep} episódio{"s" if n_ep != 1 else ""} dos programas')
        bio = (f'<p class="vb-bio auto">{safe(p["nome"])} está no acervo do FOYER desde {p.get("desde") or "sempre"}, '
               f'em {" e ".join(partes) if partes else "nossas páginas"}. Este verbete é montado automaticamente a partir '
               f'do que publicamos; se você é {safe(p["nome"])} ou trabalha com essa pessoa, '
               f'<a href="mailto:contato@foyer.digital?subject=Enciclopédia%20FOYER%3A%20{_html.escape(p["nome"], quote=True)}">mande foto e uma bio curta</a>.</p>')
    redes = ''
    _ROT = {'instagram': 'Instagram', 'site': 'Site', 'youtube': 'YouTube', 'tiktok': 'TikTok', 'x': 'X', 'facebook': 'Facebook', 'spotify': 'Spotify', 'linkedin': 'LinkedIn'}
    links = [(_ROT.get(k, k.capitalize()), v) for k, v in (p.get('redes') or {}).items()]
    if p.get('wikiUrl'):
        links.append(('Wikipédia', p['wikiUrl']))
    if links:
        redes = '<div class="vb-redes">' + ''.join(
            f'<a href="{_html.escape(v, quote=True)}" target="_blank" rel="noopener">{safe(k)} ↗</a>' for k, v in links) + '</div>'
    cred = ''
    if p.get('foto') and p.get('fotoLicenca'):
        # crédito completo da foto do Commons (auditoria de 12/10/2026): autor,
        # fonte e licença com link, como pedem as licenças CC BY e CC BY-SA
        _lic = safe(p['fotoLicenca'])
        if p.get('fotoLicencaUrl'):
            _lic = f'<a href="{_html.escape(p["fotoLicencaUrl"], quote=True)}" target="_blank" rel="noopener license">{_lic}</a>'
        _fonte = (f'<a href="{_html.escape(p["fotoLink"], quote=True)}" target="_blank" rel="noopener">Wikimedia Commons</a>'
                  if p.get('fotoLink') else 'Wikimedia Commons')
        cred = (f'<small class="vb-cred">Foto: {(safe(p["fotoAutor"]) + " / ") if p.get("fotoAutor") else ""}'
                f'{_fonte} ({_lic})</small>')
    elif p.get('foto') and p.get('fotoCredito'):
        cred = (f'<small class="vb-cred">Foto: <a href="{_html.escape(p["fotoLink"], quote=True)}" target="_blank" rel="noopener">{safe(p["fotoCredito"])}</a></small>'
                if p.get('fotoLink') else f'<small class="vb-cred">Foto: {safe(p["fotoCredito"])}</small>')
    # ---- em cartaz agora
    cartaz = ''
    ec = _em_cartaz_de(p)
    if ec:
        itens = ''
        for m, ev in ec:
            onde = ' · '.join(x for x in (ev.get('local'), ev.get('cidade')) if x)
            quando = _enc_data(ev.get('inicio', '')) + (' a ' + _enc_data(ev['fim']) if ev.get('fim') else '')
            itens += (f'<a class="vb-cartaz-item" href="post-{m["slug"]}.html"><b>{_e(m["title"])}</b>'
                      f'<span>{safe(onde)}{" · " if onde and quando else ""}{quando}</span></a>')
        cartaz = f'<section class="vb-sec vb-cartaz"><div class="sec-head"><h2>Em cartaz</h2><span class="note">agora, segundo nossas matérias</span></div><div class="vb-cartaz-lista">{itens}</div></section>'
    # ---- programas (cards com a capa do episódio)
    progs = ''
    if eps:
        cards = ''
        for a in eps[:24]:
            vid = _vid_id(a['url'])
            thumb = f'<img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" alt="" loading="lazy">' if vid else ''
            prog, _, ep = a['titulo'].partition(': ')
            cards += (f'<a class="vb-ep" href="{_rvesc(a["url"])}" target="_blank" rel="noopener">'
                      f'<span class="vb-ep-th">{thumb}</span>'
                      f'<span class="vb-ep-tx"><small>{_rvesc(prog)} · {_PAPEL_ROT.get(a["papel"], "")}{(" · " + _enc_data(a["data"])) if a.get("data") else ""}</small>'
                      f'<b>{_rvesc(ep or a["titulo"])}</b></span></a>')
        progs = (f'<section class="vb-sec"><div class="sec-head"><h2>Nos programas</h2><span class="note">{n_ep} episódio{"s" if n_ep != 1 else ""} do canal do FOYER</span></div>'
                 f'<div class="vb-eps">{cards}</div></section>')
    # ---- matérias (linhas com miniatura)
    rows = ''
    for a in mats[:100]:
        m = _MAT_POR_SLUG.get(a['url'].replace('post-', '', 1).replace('.html', ''))
        th = ''
        if m and m.get('img'):
            th = f'<span class="vb-th"><img src="{wiximg(m["img"], 240, 135)}" alt="" loading="lazy"></span>'
        elif m and _eh_opiniao(m):
            th = '<span class="vb-th tipo"><i>' + _tipo_rotulo(m) + '</i></span>'
        else:
            th = '<span class="vb-th vazio"></span>'
        rot = _PAPEL_ROT.get(a['papel'], '')
        cat = (_tipo_rotulo(m) if _eh_opiniao(m) else m.get('cat', '')) if m else ''
        rows += (f'<a class="vb-row" href="{_rvesc(a["url"])}">{th}'
                 f'<span class="vb-row-tx"><small>{_enc_data(a.get("data", ""))} · {safe(cat)}{(" · " + rot) if rot else ""}</small>'
                 f'<b>{_rvesc(a["titulo"])}</b></span></a>\n')
    materias = ''
    if rows:
        materias = (f'<section class="vb-sec"><div class="sec-head"><h2>Nas matérias</h2><span class="note">{n_mat} texto{"s" if n_mat != 1 else ""} do FOYER</span></div>'
                    f'<div class="vb-rows">{rows}</div>'
                    + (f'<p class="vb-mais">Mostrando as 100 mais recentes de {n_mat}. <a href="busca.html?q={_html.escape(p["nome"], quote=True)}">Ver todas na busca →</a></p>' if n_mat > 100 else '')
                    + '</section>')
    # ---- relacionados
    rel = ''
    if p.get('relacionados'):
        chips = ''
        for s2 in p['relacionados']:
            q = PESSOAS.get(s2)
            if not q:
                continue
            chips += (f'<a class="vb-rel" href="pessoa-{s2}.html">{_foto_verbete(q, "mini")}'
                      f'<span><b>{safe(q["nome"])}</b><small>{safe(q.get("funcao") or _papeis_resumo(q["aparicoes"]))}</small></span></a>')
        rel = f'<section class="vb-sec"><div class="sec-head"><h2>Aparece junto com</h2><span class="note">quem divide matérias e episódios com {safe(p["nome"])}</span></div><div class="vb-rels">{chips}</div></section>'
    desde = f'No FOYER desde {p["desde"]}' if p.get('desde') else 'No acervo do FOYER'
    return f'''<main id="conteudo" class="wrap">
  <article class="vb">
    <header class="vb-head">
      <div class="vb-foto-col">{_foto_verbete(p)}{cred}</div>
      <div class="vb-id">
        <div class="tags"><span class="tag wine">Enciclopédia do FOYER</span><span class="tag">{_papeis_resumo(aps)}</span></div>
        <h1>{safe(p['nome'])}</h1>
        <p class="vb-funcao">{safe(funcao)}</p>
        {bio}
        {redes}
        <div class="vb-stats">
          <span><b>{n_mat}</b> matéria{"s" if n_mat != 1 else ""}</span>
          <span><b>{n_ep}</b> {"episódios" if n_ep != 1 else "episódio"}</span>
          <span>{desde}</span>
          {('<span>Última aparição em ' + _enc_data_longa(p['ultima']) + '</span>') if p.get('ultima') else ''}
        </div>
        <div class="share-row" role="group" aria-label="Compartilhar este verbete">
          <button class="sbtn" data-share="whats" data-title="{safe(p['nome'])} na Enciclopédia do FOYER">WhatsApp</button>
          <button class="sbtn" data-share="copy" data-title="{safe(p['nome'])}">Copiar link</button>
        </div>
      </div>
    </header>
    {cartaz}
    {progs}
    {materias}
    {rel}
    <div class="filters" style="padding:24px 0 40px">
      <a href="enciclopedia.html">← Enciclopédia</a>
      <a href="busca.html">Buscar no acervo</a>
    </div>
  </article>
  <div class="ad-slot" data-ad-slot="1701"></div>
</main>
'''

def _ld_pessoa(sp, p):
    # Sem prova de que é pessoa, a página segue no ar mas sem dado estruturado
    # de Person: "Star Wars" e "Kinky Boots" iam ao Google como gente
    # (auditoria de 10/10/2026). Perder o JSON-LD não tira a página do índice.
    if not p.get('confirmada'):
        return ''
    d = {'@context': 'https://schema.org', '@type': 'Person', 'name': p['nome'],
         'url': f'{BASE}/pessoa-{sp}.html'}
    if p.get('funcao'): d['jobTitle'] = p['funcao']
    _abre = _abertura_foyer(p)
    if _abre or p.get('bio'): d['description'] = (_abre or p['bio'])[:300]
    if p.get('foto'):
        _im = _foto_og(p)
        d['image'] = _im if _im.startswith('http') else f'{BASE}/{_im}'
    same = [v for v in (p.get('redes') or {}).values()] + ([p['wikiUrl']] if p.get('wikiUrl') else [])
    # quem assina no FOYER tem página de autor: o verbete aponta para ela
    # (14/10/2026), e a página de autor aponta para o verbete (_ld_autor)
    _spa = (globals().get('_AUTOR_SLUG') or {}).get(p['nome'])
    if _spa:
        same.append(f'{BASE}/autor-{_spa}.html')
    if same: d['sameAs'] = same
    # '<' vira \u003c: uma bio da Wikipédia com '</script>' fechava o bloco
    # e injetava HTML na página (auditoria de 12/10/2026, achado 84)
    return '<script type="application/ld+json">' + _json.dumps(d, ensure_ascii=False).replace('<', '\\u003c') + '</script>'

# ---------------------------------------------------------------- PÁGINAS DE AUTOR (assinaturas do FOYER)
# Quem assina responde pelo texto: cada assinatura tem página própria, com o que
# cobre e tudo o que já publicou. Serve ao leitor e à autoridade do site.
AUTORES = {
    'pedro-amaral': {
        'nome': 'Pedro Amaral',
        'cargo': 'Editor-chefe',
        'cobre': 'Mercado e economia criativa, bilheteria e financiamento da cultura, cinema e streaming',
        'bio': ('Editor-chefe do FOYER. Escreve sobre o dinheiro que move a cultura: quanto custa montar '
                'um espetáculo, de onde vem o financiamento, como anda a bilheteria e o que o mercado de '
                'cinema e streaming faz com o que nasce no palco.'),
    },
    'isabel-branquinha': {
        'nome': 'Isabel Branquinha',
        'cargo': 'Editora',
        'cobre': 'Estreias e temporadas de teatro, a cena das artes em São Paulo',
        'bio': ('Editora do FOYER. Acompanha as estreias e temporadas do teatro brasileiro e a agenda das '
                'artes em São Paulo, com atenção à ficha técnica, à trajetória das montagens e ao serviço '
                'completo para quem vai assistir.'),
    },
    'redacao-foyer': {
        'nome': 'Redação Foyer',
        'cargo': 'Assinatura coletiva',
        'cobre': 'Bastidores, explicadores, memória, curiosidades, listas e guias, patrimônio e notícia internacional',
        'bio': ('Assinatura coletiva da redação do FOYER. Reúne o trabalho de apuração da casa em bastidores, '
                'explicadores sobre como o teatro funciona por dentro, memória das artes brasileiras e a '
                'cobertura internacional. Todo texto passa por checagem independente antes de ir ao ar.'),
    },
}
def _autores_da_equipe():
    """O perfil de quem assina vem da Coxia (aba Equipe): foto, cargo, o que
    cobre e bio ficam em import/equipe.json e mandam na página do autor.
    Quem entra novo na equipe ganha página própria sem ninguém mexer no código."""
    try:
        _eq = _json.load(open(os.path.join(ROOT, 'import/equipe.json'))).get('usuarios', [])
    except Exception:
        return
    _papel_cargo = {'chefe': 'Chefe da casa', 'editor': 'Redator(a)', 'autor': 'Escritor(a)'}
    for u in _eq:
        nome = (u.get('nome') or '').strip()
        if not nome:
            continue
        import unicodedata as _u
        sp = _re.sub(r'[^a-z0-9]+', '-',
                     _u.normalize('NFKD', nome).encode('ascii', 'ignore').decode().lower()).strip('-')
        a = AUTORES.setdefault(sp, {'nome': nome, 'cargo': _papel_cargo.get(u.get('papel'), 'Escritor(a)'),
                                    'cobre': '', 'bio': ''})
        a['nome'] = nome
        for campo in ('cargo', 'cobre', 'bio', 'foto'):
            v = (u.get(campo) or '').strip()
            if v:
                a[campo] = v
_autores_da_equipe()

def _autores_colaboradores():
    """Página de autor para TODA assinatura do acervo (12/10/2026, auditoria).
    Pedro Cantelli (80 textos), Gerson Steves (34), Bruno Cavalcanti e outros
    colaboradores levavam a um verbete automático da enciclopédia que pedia à
    própria pessoa uma foto e uma bio; duas assinaturas levavam a verbete com
    noindex. Agora cada um tem autor-<nome>.html com o que assinou. Cargo e bio
    só vêm de fonte da casa (import/opiniao.json para colunistas); sem isso, a
    página diz apenas "Colaborador(a)" e mostra o período em que assinou."""
    import unicodedata as _u
    _col = {c.get('nome', '').strip(): c for c in _OPINIAO.get('colunistas', []) if c.get('nome')}
    _vistos = {a['nome'] for a in AUTORES.values()}
    for _m in MATERIAS:
        for nome in [x.strip() for x in str(_m.get('author') or '').split(' e ')]:
            if not nome or nome in _vistos or nome.lower() in ('redação', 'redacao'):
                continue
            _vistos.add(nome)
            sp = _re.sub(r'[^a-z0-9]+', '-',
                         _u.normalize('NFKD', nome).encode('ascii', 'ignore').decode().lower()).strip('-')
            if not sp or sp in AUTORES:
                continue
            c = _col.get(nome) or {}
            AUTORES[sp] = {'nome': nome, 'cargo': (c.get('funcao') or '').strip() or 'Colaborador(a)',
                           'cobre': '', 'bio': (c.get('bio') or '').strip(), 'foto': (c.get('foto') or '').strip(),
                           'colaborador': True}
_autores_colaboradores()
_AUTOR_SLUG = {a['nome']: sp for sp, a in AUTORES.items()}
# o byline linka para a página de quem assina — inclusive de quem entrou hoje na equipe
_AUTOR_PAGINA.update({a['nome']: 'autor-' + sp + '.html' for sp, a in AUTORES.items()})

def autor_page(sp, a, mats):
    rows = ''
    for p in mats[:120]:
        rows += f'''    <a class="agd-row" href="post-{p['slug']}.html">
      <span class="agd-date"><b style="font-size:.9rem">{p.get('short','')}</b><small>{p.get('iso','')[:4]}</small></span>
      <span class="agd-what"><h3 style="font-size:.95rem">{_rvesc(p['title'])}</h3></span>
      <span class="tag agd-tag">{_rvesc(p.get('cat',''))}</span>
    </a>\n'''
    if not rows:
        rows = '    <p class="vazio" style="padding:18px 0">Ainda sem matérias publicadas nesta assinatura.</p>\n'
    total = len(mats)
    anos = sorted(p.get('iso', '')[:4] for p in mats if p.get('iso'))
    desde = anos[0] if anos else ''
    # colaborador sem bio da casa: o período em que assinou, que é fato do
    # acervo, no lugar de uma apresentação inventada (12/10/2026)
    _periodo = ''
    if a.get('colaborador') and anos:
        _periodo = (f'Assinou textos no FOYER em {anos[0]}.' if anos[0] == anos[-1]
                    else f'Assinou textos no FOYER entre {anos[0]} e {anos[-1]}.')
    # o verbete da pessoa na Enciclopédia, quando existe e está no ar
    _sp_enc = (globals().get('_NOME2SLUG') or {}).get(a['nome'])
    _verbete = (f'<a href="pessoa-{_sp_enc}.html">{_rvesc(a["nome"])} na Enciclopédia</a>'
                if _sp_enc and _sp_enc in (globals().get('PESSOAS') or {}) else '')
    mais = (f'<div class="filters" style="padding:6px 0 0"><a href="busca.html">Ver todas as {total} no acervo →</a></div>'
            if total > 120 else '')
    # a foto é opcional e NUNCA é distorcida: moldura quadrada, imagem cortada no centro
    _foto = (a.get('foto') or '').strip()
    _retrato = (f'<div class="au-foto"><img src="{_rvesc(_foto)}" alt="{safe(a["nome"])}" '
                f'width="200" height="200" loading="lazy"></div>') if _foto else ''
    # A bio aceita PARÁGRAFOS (linhas em branco separam). O primeiro sai em
    # corpo de abertura, como um lide, e os seguintes em corpo de texto: assim
    # uma bio longa vira leitura, e não um bloco maciço em fonte grande.
    # (31/07/2026: antes era um parágrafo único e o campo pedia duas frases.)
    _bio_bruta = (a.get('bio') or '').strip()
    _bio_pars = [x.strip() for x in _re.split(r'\n\s*\n', _bio_bruta) if x.strip()]
    _bio = ''
    if _bio_pars:
        _bio = f'<p class="dek" style="margin-top:14px">{_rvesc(_bio_pars[0])}</p>'
        for _p in _bio_pars[1:]:
            _bio += f'<p class="au-bio-p">{_rvesc(_p)}</p>'
    _cobre = (a.get('cobre') or '').strip()
    return f'''<main id="conteudo" class="wrap">
  <style>
    .au-topo{{ display:flex; gap:22px; align-items:flex-start; }}
    .au-foto{{ flex:0 0 152px; width:152px; height:152px; border:3px solid var(--ink);
      background:var(--paper-2); overflow:hidden; }}
    .au-foto img{{ width:100%; height:100%; object-fit:cover; object-position:center 25%; display:block; }}
    .au-bio-p{{ font-size:.95rem; line-height:1.6; color:var(--ink-soft); margin:0 0 12px; }}
    @media (max-width:620px){{ .au-topo{{ flex-direction:column; gap:14px; }}
      .au-foto{{ flex:0 0 116px; width:116px; height:116px; }} }}
  </style>
  <div class="art" style="max-width:900px; margin:0 auto">
    <div class="art-head" style="padding-top:30px">
      <div class="tags"><span class="tag wine">Quem assina no FOYER</span><span class="tag">{_rvesc(a['cargo'])}</span></div>
      <div class="au-topo">{_retrato}<div style="min-width:0">
      <h1>{_rvesc(a['nome'])}</h1>
      <div class="art-byline">
        <span><b>{total}</b> matéria(s) publicada(s)</span>
        {f'<span>No FOYER desde {desde}</span>' if desde else ''}
      </div>
      {_bio}
      {f'<p class="dek" style="margin-top:14px">{_rvesc(_periodo)}</p>' if (_periodo and not _bio) else ''}
      {f'<p class="meta-l" style="display:block;margin-top:10px"><b>Cobre:</b> {_rvesc(_cobre)}</p>' if _cobre else ''}
      </div></div>
      <div class="share-row" role="group" aria-label="Compartilhar esta página">
        <button class="sbtn" data-share="copy" data-title="{safe(a['nome'])} no FOYER">Copiar link</button>
      </div>
    </div>
    <div class="agd" style="margin-top:26px">
{rows}    </div>
    {mais}
    <div class="ad-slot" data-ad-slot="2101"></div>
    <div class="filters" style="padding:24px 0 40px">
      {_verbete}
      <a href="principios.html">Princípios editoriais</a>
      <a href="sobre.html">Quem somos</a>
      <a href="busca.html">Buscar no acervo</a>
    </div>
  </div>
</main>
'''

def _ld_autor(sp, a):
    """ProfilePage + Person (ou Organization, para a assinatura coletiva)
    nas páginas de autor (12/10/2026). Só com o que a casa informa."""
    url = f'{BASE}/autor-{sp}.html'
    org = {'@type': 'NewsMediaOrganization', 'name': 'FOYER', 'url': f'{BASE}/'}
    if 'reda' in a['nome'].lower():
        quem = dict(org, name=a['nome'])
    else:
        quem = {'@type': 'Person', 'name': a['nome'], 'url': url, 'worksFor': org}
        if a.get('cargo') and a['cargo'] != 'Colaborador(a)':
            quem['jobTitle'] = a['cargo']
        _bio = _re.split(r'\n\s*\n', (a.get('bio') or '').strip())[0].strip()
        if _bio:
            quem['description'] = _bio[:300]
        _f = (a.get('foto') or '').strip()
        if _f:
            quem['image'] = _f if _f.startswith('http') else f'{BASE}/{_f}'
        # 14/10/2026: a mesma pessoa no verbete da Enciclopédia (quando ele
        # existe) e as redes gravadas na casa; o Google junta as duas páginas
        # numa só entidade. Sem rede registrada, sameAs leva só o verbete.
        _sp_enc = (globals().get('_NOME2SLUG') or {}).get(a['nome'])
        _same = ([f'{BASE}/pessoa-{_sp_enc}.html'] if _sp_enc and _sp_enc in (globals().get('PESSOAS') or {}) else []) + _redes_casa(a['nome'])
        if _same:
            quem['sameAs'] = _same
    d = {'@context': 'https://schema.org', '@type': 'ProfilePage', 'url': url,
         'name': f"{a['nome']} no FOYER", 'mainEntity': quem}
    return '<script type="application/ld+json">' + _json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + '</script>'

def _yt_pessoas(v):
    sps = CONV_POR_VIDEO.get(v.get('id', ''), [])
    if not sps:
        return ''
    links = ' · '.join(f'<a href="pessoa-{sp}.html" style="color:inherit">{_rvesc(PESSOAS[sp]["nome"])}</a>'
                       for sp in sps[:3] if sp in PESSOAS)
    return f'<span class="meta-l" style="display:block;margin-top:6px">Com {links}</span>' if links else ''

# ---------------------------------------------------------------- YOUTUBE (programas, crítica e entrevistas reais)
try:
    YT = _json.load(open(os.path.join(ROOT, 'import/youtube.json')))
except Exception:
    YT = {'programas': []}

def _yt_data(iso):
    try:
        _y, _m, _d = iso.split('-')
        return f'{_d}.{_m}.{_y[2:]}'
    except Exception:
        return iso

# a data de cada vídeo no canal, para o VideoObject das matérias (12/10/2026)
_YT_DATA = {v.get('id'): v.get('quando', '') for _pg in YT.get('programas', []) for v in _pg.get('videos', []) if v.get('id')}

# Preconnect para as miniaturas do YouTube nas páginas que abrem com vídeos
# (Crítica, Entrevistas, Programas e capa): a primeira miniatura é o maior
# elemento da tela no celular (12/10/2026).
YT_PRECONNECT = '<link rel="preconnect" href="https://i.ytimg.com">\n'

def _yt_img(vid, alt, cedo=False, larg='(max-width:620px) 60vw, 440px', dims=True):
    """Miniatura do YouTube no tamanho exibido (12/10/2026). Era a hq720
    (1280x720, até 230 KB) para um cartão de 440x245: Programas baixava
    2,4 MB só de miniatura. Agora vão as versões em WebP: mqdefault (320x180,
    ~7 a 13 KB), hqdefault (480x360, ~15 KB; a que o celular usa) e
    sddefault (640x480, ~25 a 40 KB, para tela grande de alta densidade). As
    faixas pretas das duas últimas ficam fora do recorte 16:9 do cartão. Se o
    WebP faltar, o onerror cai na mqdefault em JPG, que todo vídeo tem."""
    i = _rvesc(vid)
    carga = 'loading="eager" fetchpriority="high"' if cedo else 'loading="lazy"'
    _dim = ' width="320" height="180"' if dims else ''
    return (f'<img src="https://i.ytimg.com/vi_webp/{i}/mqdefault.webp" '
            f'srcset="https://i.ytimg.com/vi_webp/{i}/mqdefault.webp 320w, https://i.ytimg.com/vi_webp/{i}/hqdefault.webp 480w, https://i.ytimg.com/vi_webp/{i}/sddefault.webp 640w" '
            f'sizes="{larg}"{_dim} alt="{_rvesc(alt)}" {carga} '
            f'onerror="this.onerror=null;this.removeAttribute(\'srcset\');this.src=\'https://i.ytimg.com/vi/{i}/mqdefault.jpg\'">')

def yt_cell(v, rotulo, cedo=False):
    """Cartão de episódio. cedo=True: o primeiro da página, que costuma ser
    o maior elemento da tela; baixa já, sem esperar a rolagem (12/10/2026).
    Quando o episódio tem matéria no site, o cartão leva para ela, e o
    YouTube fica como link secundário (antes todo o tráfego ia para fora)."""
    _mat = _MAT_DO_VIDEO.get(v.get('id', ''))
    if _mat:
        _abre = f'<a class="ph" href="post-{_mat}.html" aria-label="Ver a matéria: {_rvesc(v["titulo"])}">'
        _tit = f'<h3><a href="post-{_mat}.html">{_rvesc(v["titulo"])}</a></h3>'
        _yt = f' · <a href="{_rvesc(v["url"])}" target="_blank" rel="noopener">no YouTube ↗</a>'
    else:
        _abre = f'<a class="ph" href="{_rvesc(v["url"])}" target="_blank" rel="noopener" aria-label="Assistir no YouTube: {_rvesc(v["titulo"])} (abre em nova aba)">'
        _tit = f'<h3>{_rvesc(v["titulo"])}</h3>'
        _yt = ''
    return f'''    <article class="ep-cell">
      {_abre}
        {_yt_img(v.get('id', ''), v['titulo'], cedo)}
        <span class="play">▶</span>
      </a>
      <div class="ep-body">
        <span class="meta-l">{_rvesc(rotulo)}</span>
        {_tit}
        {_yt_pessoas(v)}
        <div class="meta-row">
          <span class="meta-l">{_yt_data(v.get('quando',''))}{_yt}</span>
          <button class="share-min" data-share="native" data-title="{safe(v['titulo'])}"{f' data-url="{BASE}/post-{_mat}.html"' if _mat else f' data-url="{_rvesc(v["url"])}"'}>Compartilhar ↗</button>
        </div>
      </div>
    </article>'''

_yt_progs = YT.get('programas', [])
def _yt_por_papel(papel):
    return [p for p in _yt_progs if p.get('papel') == papel]

def _yt_videos(progs, n):
    vids = []
    for p in progs:
        for v in p.get('videos', []):
            vids.append((v.get('quando', ''), p['nome'], v))
    vids.sort(key=lambda x: x[0], reverse=True)
    return vids[:n]

if _yt_progs:
    # ---------- PROGRAMAS ----------
    _PDESC = {
        'Programa do Foyer': ('Talk — 6 temporadas', 'O talk do FOYER: conversas com elencos, criadores e os bastidores do teatro musical.'),
        'Críticas Teatrais': ('Crítica em vídeo', 'A redação assiste, pensa e assina — em vídeo.'),
        'Teatro a Sangue Frio': ('Série', 'O teatro contado com o sangue frio de quem viveu a cena.'),
        'Astro em Cena': ('Papo — Astrologia', 'Astrologia e artes em conversas cheias de insights.'),
        'Trivia Musical Game Show': ('Game show', 'Artistas duelam no universo dos musicais. Quem sabe mais?'),
        'Session Musical': ('Música em estúdio', 'O teatro musical brasileiro canta ao vivo no estúdio do FOYER.'),
        'Coxixo de Coxia': ('Coxia — Humor', 'O papo solto de quem vive o teatro por trás da cortina.'),
        'Corda Bamba': ('Série', 'Novos episódios no canal do FOYER.'),
        'Por Bruno Cavalcanti': ('Crítica', 'A crítica assinada por Bruno Cavalcanti, em vídeo.'),
    }
    _cards, _vistos_nomes = '', set()
    for p in _yt_progs:
        _nome = p['nome'].split(' — ')[0]
        if _nome in _vistos_nomes:
            continue
        _vistos_nomes.add(_nome)
        _rot, _desc = _PDESC.get(_nome, ('Programa', 'Novos episódios no canal do FOYER.'))
        _cards += f'''      <a class="show" href="{_rvesc(p['urlPlaylist'])}" target="_blank" rel="noopener">
        <span class="ep">{_rvesc(_rot)}</span><span class="tri">▶</span>
        <h3>{_rvesc(_nome)}</h3>
        <p>{_rvesc(_desc)}</p>
      </a>\n'''
    _ult = '\n'.join(yt_cell(v, nome.split(' — ')[0], cedo=(_k == 0)) for _k, (_, nome, v) in enumerate(_yt_videos(_yt_progs, 12)))
    # Quem já passou por cada programa (vistoria de 06/10/2026): 132 verbetes
    # só apareciam em episódios e não recebiam link de página nenhuma. Aqui
    # cada programa lista todos os convidados com verbete, em ordem alfabética,
    # numa dobra fechada (temporadas do mesmo programa somadas). Só convidado
    # de verdade: nem o apresentador nem quem a descrição apenas menciona
    # (Tim Maia, Rita Lee e Shakespeare apareciam aqui; auditoria de 10/10/2026).
    _conv_prog = {}
    for _p in _yt_progs:
        _nm = _p['nome'].split(' — ')[0]
        for _v in _p.get('videos', []):
            for _sp in CONV_POR_VIDEO.get(_v.get('id', ''), []):
                if _sp in PESSOAS:
                    _conv_prog.setdefault(_nm, set()).add(_sp)
    _quem_passou = ''
    for _nm in list(dict.fromkeys(_p['nome'].split(' — ')[0] for _p in _yt_progs)):
        _sps = sorted(_conv_prog.get(_nm, ()), key=lambda x: _slug_enc(PESSOAS[x]['nome']) if '_slug_enc' in globals() else PESSOAS[x]['nome'])
        if not _sps:
            continue
        _links = ' · '.join(f'<a href="pessoa-{_sp}.html">{_rvesc(PESSOAS[_sp]["nome"])}</a>' for _sp in _sps)
        _quem_passou += (f'  <details class="prog-quem"><summary>{_rvesc(_nm)} <small>{len(_sps)} convidado(s)</small></summary>'
                         f'<p>{_links}</p></details>\n')
    programas_body = band('O canal', 'Os Programas', 'YouTube &amp; Spotify — novos episódios toda semana') + f'''
<section class="programas first" aria-labelledby="h-progs">
  <div class="wrap">
    <h2 class="sr-only" id="h-progs">Os programas do canal</h2>
    <div class="prog-grid" style="margin-top:40px">
{_cards}    </div>
    <div class="prog-cta">
      <a href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">Assistir no YouTube ↗</a>
      <a href="https://open.spotify.com/show/4GBFkc9ZaHC09krfoguHbm" target="_blank" rel="noopener">Ouvir no Spotify ↗</a>
    </div>
  </div>
</section>
<main id="conteudo" class="wrap">
  <div class="ad-slot" data-ad-slot="1400"></div>
  <div class="sec-head">
    <h2>Últimos episódios</h2>
    <span class="note">Direto do canal</span>
    <a href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener" class="all">Ver no YouTube ↗</a>
  </div>
  <div class="ep-grid">
{_ult}
  </div>
  <div class="ad-slot" data-ad-slot="1401"></div>
  <div class="sec-head" style="margin-top:34px">
    <h2>Quem já passou pelos programas</h2>
    <span class="note">todos os convidados, com verbete na Enciclopédia</span>
  </div>
{_quem_passou}
</main>
'''

    _kyra = [p for p in _yt_progs if p['nome'] == 'Críticas Teatrais']
    _capa_crit = '\n'.join(yt_cell(v, 'Críticas Teatrais') for _, _n, v in _yt_videos(_kyra, 3))
    index_main = index_main.replace('__CRITICA_CAPA__', _capa_crit)
    _capa_progs, _visto_capa = '', set()
    for _p in _yt_progs:
        _nm = _p['nome'].split(' — ')[0]
        if _nm in _visto_capa: continue
        _visto_capa.add(_nm)
        if len(_capa_progs.split('</a>')) > 5: break
        _rt, _dc = _PDESC.get(_nm, ('Programa', 'Novos episódios no canal do FOYER.'))
        _capa_progs += ('      <a class="show" href="' + _rvesc(_p['urlPlaylist']) + '" target="_blank" rel="noopener">'
                        '<span class="ep">' + _rvesc(_rt) + '</span><span class="tri">▶</span>'
                        '<h3>' + _rvesc(_nm) + '</h3><p>' + _rvesc(_dc) + '</p></a>\n')
    index_main = index_main.replace('__PROGRAMAS_CAPA__', _capa_progs)

    # ---------- CRÍTICA ----------
    _crit_vids = '\n'.join(yt_cell(v, 'Críticas Teatrais', cedo=(_k == 0)) for _k, (_, _n, v) in enumerate(_yt_videos(_kyra, 6)))
    _bruno = [p for p in _yt_progs if p['nome'] == 'Por Bruno Cavalcanti']
    _bruno_vids = '\n'.join(yt_cell(v, 'Por Bruno Cavalcanti') for _, _n, v in _yt_videos(_bruno, 3))
    _crit_mats = [p for p in MATERIAS if p.get('cat') == 'Crítica'][:12]
    _crit_cells = '\n'.join(real_cell(p) for p in _crit_mats)
    critica_body = band('Editoria', 'Crítica', 'A redação assiste, pensa e assina — sem medo de opinião') + f'''
<main id="conteudo" class="wrap">
  <div class="sec-head">
    <h2>Crítica em vídeo</h2>
    <span class="note">Por Kyra Piscitelli — os espetáculos em cartaz, toda semana</span>
    <a href="https://www.youtube.com/playlist?list=PLFPAp2PKrLk15leURL9x9-HQjDGTeXP2R" target="_blank" rel="noopener" class="all">Ver no YouTube ↗</a>
  </div>
  <div class="ep-grid">
{_crit_vids}
  </div>
  <div class="ad-slot" data-ad-slot="1501"></div>
  <div class="sec-head">
    <h2>Do acervo: Por Bruno Cavalcanti</h2>
    <span class="note">Críticas em vídeo de temporadas passadas</span>
  </div>
  <div class="ep-grid">
{_bruno_vids}
  </div>
  <div class="sec-head">
    <h2>Do acervo: crítica escrita</h2>
    <span class="note">Textos de temporadas passadas</span>
    <a href="cat-critica.html" class="all">Todas →</a>
  </div>
  <div class="news-grid three">
{_crit_cells}
  </div>
</main>
'''

    # ---------- ENTREVISTAS ----------
    _ent_vids = '\n'.join(yt_cell(v, 'Programa do Foyer', cedo=(_k == 0)) for _k, (_, _n, v) in enumerate(_yt_videos(_yt_por_papel('entrevista'), 9)))
    _ent_mats = [p for p in MATERIAS if p.get('cat') == 'Entrevista'][:6]
    _ent_extra = ''
    if _ent_mats:
        _ent_cells = '\n'.join(real_cell(p) for p in _ent_mats)
        _ent_extra = f'''  <div class="sec-head">
    <h2>Entrevistas escritas</h2>
    <span class="note">Do acervo do FOYER</span>
  </div>
  <div class="news-grid three">
{_ent_cells}
  </div>
'''
    entrevistas_body = band('Editoria', 'Entrevistas', 'Conversas longas com quem faz o palco acontecer') + f'''
<main id="conteudo" class="wrap">
  <div class="sec-head">
    <h2>No Programa do Foyer</h2>
    <span class="note">O talk do canal — elencos, criadores e bastidores</span>
    <a href="https://www.youtube.com/playlist?list=PLFPAp2PKrLk2xo9BULjM0wmganFcGd88C" target="_blank" rel="noopener" class="all">Temporada atual ↗</a>
  </div>
  <div class="ep-grid">
{_ent_vids}
  </div>
  <div class="ad-slot" data-ad-slot="1601"></div>
{_ent_extra}</main>
'''
    print(f"• YouTube: {sum(len(p.get('videos', [])) for p in _yt_progs)} episódios em {len(_yt_progs)} playlists")

# ---------------------------------------------------------------- AGENDA / SOBRE / CONTATO (conteúdo real)
_MES_ABREV = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']

def _agd_linha(p, destaque=''):
    ev = p.get('evento') or {}
    try:
        _y, _m, _d = (ev.get('inicio') or p['iso']).split('-')
        _dia, _mes = str(int(_d)), _MES_ABREV[int(_m) - 1]
    except Exception:
        _dia, _mes = '·', ''
    lugar = ', '.join(x for x in (ev.get('local', ''), ev.get('cidade', '')) if x)
    # desc já vem com entidades (&quot;) e o _rvesc escapava de novo: o leitor
    # via "&quot;" na Agenda (auditoria de 10/10/2026)
    meta = destaque or lugar or _desc_saida(p, 100)
    return f'''    <a class="agd-row" href="post-{p['slug']}.html">
      <span class="agd-date"><b>{_dia}</b><small>{_mes}</small></span>
      <span class="agd-what"><h3>{_rvesc(p['title'])}</h3><span class="agd-meta">{_rvesc(meta)}</span></span>
      <span class="tag agd-tag">{_rvesc(p['cat'])}</span>
    </a>\n'''

# o dia de Brasília: em UTC, a partir das 21h o evento que acaba hoje já
# saía da Agenda como encerrado (auditoria de 10/10/2026)
_hoje = _dia_brasilia(datetime.now(timezone.utc).isoformat())
_hoje7 = _dia_brasilia((datetime.now(timezone.utc) + __import__('datetime').timedelta(days=7)).isoformat())

_com_evento = [p for p in MATERIAS if p.get('evento') and (p['evento'].get('inicio') or '')]
_ativos = [p for p in _com_evento if not (p['evento'].get('fim') and p['evento']['fim'] < _hoje)]

def _fmt_curta(iso):
    try:
        _y, _m, _d = iso.split('-')
        return f'{int(_d)} de {_MES_ABREV[int(_m)-1]}'
    except Exception:
        return iso

_sec_estreia, _sec_cartaz, _sec_ultimas, _sec_vemai = '', '', '', ''
for p in sorted(_ativos, key=lambda x: x['evento']['inicio']):
    ev = p['evento']
    lugar = ', '.join(x for x in (ev.get('local', ''), ev.get('cidade', '')) if x)
    if ev['inicio'] > _hoje7:
        _sec_vemai += _agd_linha(p, f"a partir de {_fmt_curta(ev['inicio'])} · {lugar}")
    elif ev['inicio'] > _hoje:
        _sec_estreia += _agd_linha(p, f"estreia {_fmt_curta(ev['inicio'])} · {lugar}")
    elif ev.get('fim') and ev['fim'] <= _hoje7:
        _sec_ultimas += _agd_linha(p, f"até {_fmt_curta(ev['fim'])} · {lugar}")
    else:
        ate = f" · até {_fmt_curta(ev['fim'])}" if ev.get('fim') else ''
        _sec_cartaz += _agd_linha(p, f"em cartaz · {lugar}{ate}")

def _agd_sec(titulo, nota, linhas):
    if not linhas:
        return ''
    return (f'<div class="sec-head"><h2>{titulo}</h2><span class="note">{nota}</span></div>'
            f'\n  <div class="agd">\n{linhas}  </div>\n')

_agd_corpo = (_agd_sec('Estreia esta semana', 'garanta o ingresso', _sec_estreia)
              + _agd_sec('Últimas sessões', 'agora ou nunca', _sec_ultimas)
              + _agd_sec('Em cartaz agora', 'rolando neste momento', _sec_cartaz)
              + _agd_sec('Vem aí', 'já anunciado', _sec_vemai))

_AGD_CATS = {'Show', 'Festa', 'Audições', 'Edital', 'Exposições'}
_agd_mats = [p for p in MATERIAS
             if p.get('cat') in _AGD_CATS or 'estreia' in p.get('title', '').lower()][:10]
_cobertura = ''.join(_agd_linha(p) for p in _agd_mats)
if not _agd_corpo:
    _agd_corpo = ('<div class="vazio" style="border:2px dashed var(--line);padding:26px;'
                  'font-family:var(--mono);font-size:.64rem;letter-spacing:.12em;text-transform:uppercase;'
                  'color:var(--ink-soft)">A agenda está em formação: as matérias novas com data de evento '
                  'entram aqui sozinhas, e o que sai de cartaz some sozinho.</div>')

agenda_body = band('Serviço', 'Agenda', 'O que está em cartaz, o que estreia e o que sai de cena, dia a dia') + f'''
<main id="conteudo" class="wrap">
  {_agd_corpo}
  <div class="ad-slot" data-ad-slot="1701"></div>
  <div class="sec-head"><h2>Últimas coberturas de eventos</h2><span class="note">do noticiário do FOYER</span></div>
  <div class="agd">
{_cobertura}  </div>
  <div class="filters" style="padding:18px 0 40px">
    <a href="cat-show.html">Shows</a>
    <a href="cat-exposicoes.html">Exposições</a>
    <a href="cat-audicoes.html">Audições</a>
    <a href="cat-edital.html">Editais</a>
    <a href="noticias.html">Todas as notícias →</a>
  </div>
</main>
'''

try:
    _CFG = _json.load(open(os.path.join(ROOT, 'import/site.json')))
except Exception:
    _CFG = {}
try:
    _EQ_PUB = _json.load(open(os.path.join(ROOT, 'import/equipe.json'))).get('usuarios', [])
except Exception:
    _EQ_PUB = []

_n_eps = sum(len(p.get('videos', [])) for p in YT.get('programas', []))

# ---- QUEM FAZ O FOYER (ordem do Pedro, 03/08/2026)
# A página "Quem somos" tinha dois parágrafos secos sobre os fundadores e
# nada mais. Agora ela mostra o perfil de quem assina, com retrato, e abre
# para a casa inteira.
#
# A REGRA QUE MANDA AQUI: nada nesta seção é escrito no código. Nome, cargo,
# o que a pessoa cobre, bio e foto saem da aba **Equipe da Coxia**
# (import/equipe.json), com o mesmo texto que já sustenta a página de autor.
# Quem entra na casa aparece nesta página sozinho, sem ninguém mexer no
# gerador — que é justamente o que o Pedro pediu.
# 12/10/2026 (auditoria, achado 73): conta como a página de autor conta,
# separando a assinatura dupla ("Pedro Amaral e Isabel Branquinha"). Antes o
# Quem somos dizia 194 matérias e a página do Pedro, 196.
_mats_por_autor = {}
for _p in MATERIAS:
    for _quem in {x.strip() for x in str(_p.get('author') or '').split(' e ')}:
        _mats_por_autor[_quem] = _mats_por_autor.get(_quem, 0) + 1

def _eq_slug(nome):
    import unicodedata as _u
    return _re.sub(r'[^a-z0-9]+', '-',
                   _u.normalize('NFKD', nome).encode('ascii', 'ignore').decode().lower()).strip('-')

def _iniciais(nome):
    partes = [x for x in str(nome).split() if len(x) > 2]
    return ''.join(p[0] for p in partes[:2]).upper() or (str(nome)[:1].upper() or '·')

def _perfil(nome):
    """Junta o que a casa sabe de uma pessoa: o registro da Coxia por cima do
    que o gerador já conhece das assinaturas."""
    sp = _eq_slug(nome)
    base = dict(AUTORES.get(sp) or {'nome': nome, 'cargo': '', 'cobre': '', 'bio': ''})
    base['slug'] = sp
    base['materias'] = _mats_por_autor.get(nome, 0)
    return base

def _cartao_equipe(nome):
    a = _perfil(nome)
    foto = (a.get('foto') or '').strip()
    # sem retrato a moldura não some: entra o monograma, e a página não fica
    # com um buraco onde deveria haver uma pessoa
    retrato = (f'<img src="{_rvesc(foto)}" alt="{safe(a["nome"])}" width="132" height="132" loading="lazy">'
               if foto else f'<span class="mono" aria-hidden="true">{_iniciais(nome)}</span>')
    cobre = f'<p class="eq-cobre"><b>Cobre:</b> {_rvesc(a["cobre"])}</p>' if a.get('cobre') else ''
    # a bio pode ter parágrafos; na página da casa entram os dois primeiros e
    # o resto fica para a página da pessoa
    pars = [x.strip() for x in _re.split(r'\n\s*\n', (a.get('bio') or '').strip()) if x.strip()][:2]
    bio = ''.join(f'<p>{_rvesc(x)}</p>' for x in pars)
    quantas = (f'<a class="eq-mais" href="autor-{a["slug"]}.html">Ver as {a["materias"]} matérias de {_rvesc(nome.split()[0])} →</a>'
               if a['materias'] else f'<a class="eq-mais" href="autor-{a["slug"]}.html">Ver a página de {_rvesc(nome.split()[0])} →</a>')
    return f'''      <article class="eq-card">
        <div class="eq-foto">{retrato}</div>
        <div class="eq-txt">
          <h3>{_rvesc(nome)}</h3>
          <span class="eq-cargo">{_rvesc(a.get('cargo') or 'Redação')}</span>
          {cobre}{bio}
          {quantas}
        </div>
      </article>'''

_FUNDADORES = ['Pedro Amaral', 'Isabel Branquinha']
_eq_cards = '\n'.join(_cartao_equipe(n) for n in _FUNDADORES)

# a casa inteira: os fundadores, mais quem a Coxia tiver cadastrado, mais a
# assinatura coletiva. Sem repetir ninguém e sem inventar gente.
_papel_rot = {'chefe': 'Direção e edição', 'editor': 'Redação', 'autor': 'Colaboração'}
_vistos, _eq_rol = set(), ''
for _u in _EQ_PUB:
    _nome = (_u.get('nome') or '').strip()
    if not _nome or _nome in _vistos:
        continue
    _vistos.add(_nome)
    _a = _perfil(_nome)
    _funcao = (_u.get('cargo') or '').strip() or _a.get('cargo') or _papel_rot.get(_u.get('papel'), 'Redação')
    _qtd = f'{_a["materias"]} matérias' if _a['materias'] else 'na casa'
    _eq_rol += (f'      <a class="eq-linha" href="autor-{_a["slug"]}.html">'
                f'<span class="eq-n">{_rvesc(_nome)}</span>'
                f'<span class="eq-f">{_rvesc(_funcao)}</span>'
                f'<span class="eq-q">{_qtd}</span><span class="ar">→</span></a>\n')
_eq_rol += ('      <a class="eq-linha" href="autor-redacao-foyer.html">'
            '<span class="eq-n">Redação Foyer</span>'
            '<span class="eq-f">Assinatura coletiva da casa</span>'
            f'<span class="eq-q">{_mats_por_autor.get("Redação Foyer", 0)} matérias</span><span class="ar">→</span></a>\n')
_eq_quantos = len(_vistos)
sobre_body = band('O Foyer', 'Quem somos', 'Seu veículo de informação artístico') + f'''
<main id="conteudo" class="wrap">
  <style>
    .eq-bloco{{ max-width:900px; margin:34px auto 0; }}
    .eq-card{{ display:flex; gap:24px; align-items:flex-start; border:var(--b);
      background:var(--paper-2); padding:22px; margin-bottom:16px; }}
    /* a moldura é quadrada e a foto é CORTADA no centro, nunca espremida */
    .eq-foto{{ flex:0 0 132px; width:132px; height:132px; border:3px solid var(--ink);
      background:var(--wine); overflow:hidden; display:flex; align-items:center; justify-content:center; }}
    .eq-foto img{{ width:100%; height:100%; object-fit:cover; object-position:center 25%; display:block; }}
    .eq-foto .mono{{ font-family:var(--didone); font-size:2.6rem; color:var(--gold); line-height:1; }}
    .eq-txt{{ min-width:0; }}
    .eq-txt h3{{ font-family:var(--didone); font-weight:400; font-size:1.9rem; line-height:1; margin:0 0 6px; }}
    .eq-cargo{{ display:inline-block; font-family:var(--mono); font-size:.56rem; font-weight:600;
      letter-spacing:.18em; text-transform:uppercase; color:var(--gold-hi);
      background:var(--wine); padding:5px 9px 4px; margin-bottom:12px; }}
    .eq-txt p{{ font-size:.95rem; line-height:1.65; margin:0 0 10px; }}
    .eq-cobre{{ color:var(--ink-soft); }}
    .eq-mais{{ display:inline-block; font-family:var(--sans); font-weight:700; font-size:.82rem;
      border-bottom:2px solid var(--gold); padding-bottom:2px; }}
    .eq-todos{{ border:var(--b); background:var(--paper); margin-top:8px; }}
    .eq-todos summary{{ cursor:pointer; padding:16px 20px; font-family:var(--sans); font-weight:800;
      font-size:.92rem; list-style:none; display:flex; align-items:center; gap:10px; }}
    .eq-todos summary::-webkit-details-marker{{ display:none; }}
    .eq-todos summary::before{{ content:'▸'; color:var(--gold); font-size:1.1rem; }}
    .eq-todos[open] summary::before{{ content:'▾'; }}
    .eq-todos summary:hover{{ background:var(--paper-2); }}
    .eq-todos summary:focus-visible{{ outline:3px solid var(--gold); outline-offset:-3px; }}
    .eq-rol{{ border-top:var(--b); }}
    .eq-linha{{ display:grid; grid-template-columns:1fr auto auto 20px; gap:14px; align-items:baseline;
      padding:14px 20px; border-bottom:1px solid var(--line); }}
    .eq-linha:last-child{{ border-bottom:0; }}
    .eq-linha:hover{{ background:var(--paper-2); }}
    .eq-n{{ font-family:var(--sans); font-weight:800; font-size:.98rem; }}
    .eq-f{{ font-family:var(--mono); font-size:.58rem; letter-spacing:.12em; text-transform:uppercase;
      color:var(--ink-soft); }}
    .eq-q{{ font-family:var(--mono); font-size:.58rem; letter-spacing:.08em; color:var(--ink-soft); }}
    .eq-nota{{ font-size:.86rem; line-height:1.6; color:var(--ink-soft);
      padding:14px 20px 18px; margin:0; border-top:1px solid var(--line); }}
    @media (max-width:620px){{
      .eq-card{{ flex-direction:column; gap:14px; padding:16px; }}
      .eq-foto{{ flex:0 0 104px; width:104px; height:104px; }}
      .eq-txt h3{{ font-size:1.5rem; }}
      .eq-linha{{ grid-template-columns:1fr 20px; gap:2px 10px; }}
      .eq-f, .eq-q{{ grid-column:1; }}
      .eq-linha .ar{{ grid-row:1; grid-column:2; }}
    }}
  </style>
  <div class="art" style="max-width:820px; margin:0 auto">
    <div class="art-body" style="padding-top:34px">
      <p class="drop">O FOYER é um veículo de comunicação artístico — um destino online dedicado à cultura, à criatividade e à expressão artística. Nossa missão é proporcionar uma plataforma dinâmica onde artistas, entusiastas da arte e curiosos possam se conectar, explorar e se inspirar.</p>
      <p>Com uma ampla variedade de conteúdo, da música e do teatro à literatura e à dança, abraçamos todas as formas de expressão criativa: somos o ponto de encontro para descobrir talentos emergentes, acompanhar as tendências e mergulhar nas histórias por trás das obras e das performances. Seja você um artista em ascensão, um apreciador de arte ou alguém que busca se envolver no mundo da cultura, o FOYER é o seu guia para explorar, aprender e se conectar.</p>
      <h2>O que fazemos</h2>
      <p>São <b>{len(MATERIAS)} matérias</b> publicadas — notícias, críticas, entrevistas e serviço — e <b>{_n_eps} episódios</b> nos programas do canal, entre eles o <b>Programa do Foyer</b> (nosso talk com elencos e criadores), as críticas em vídeo de <b>Críticas Teatrais</b> e <b>Por Bruno Cavalcanti</b>, o game show <b>Trivia Musical</b> e o <b>Session Musical</b>, em que o teatro musical brasileiro canta em estúdio.</p>
    </div>
  </div>

  <section class="eq-bloco" aria-labelledby="eq-tit">
    <div class="sec-head"><h2 id="eq-tit">Quem assina</h2>
      <span class="note">os dois que fundaram a casa em 2023 e seguem à frente dela</span></div>
{_eq_cards}

    <details class="eq-todos">
      <summary>Ver todos que fazem o FOYER acontecer ({_eq_quantos + 1})</summary>
      <div class="eq-rol">
{_eq_rol}      </div>
      <p class="eq-nota">Esta lista é a equipe da casa. Quem entra na redação aparece aqui, com página
      própria e o nome linkado no pé de cada matéria que assinar. Os programas do canal têm ainda
      críticos e apresentadores convidados, que assinam o que dizem em vídeo.</p>
    </details>
  </section>

  <div class="art" style="max-width:820px; margin:0 auto">
    <div class="art-body">
      <h2>Como trabalhamos</h2>
      <p>Título sem caça-clique, apuração com fonte e serviço completo ao final. Todo texto é editado e aprovado por um editor antes de ir ao ar. As imagens vêm de divulgação das produções, de arquivos em licença livre, de reprodução de redes sociais quando a própria imagem é notícia e de material próprio, sempre com crédito. Ilustração feita com inteligência artificial é identificada como tal no crédito. Conteúdo publicitário, quando houver, é identificado como tal.</p>
      <p>O FOYER é um veículo independente: quem sustenta a redação é a venda de espaço publicitário,
      nunca a interferência no que publicamos. Quer a sua marca aqui? Veja os formatos e contrate em
      <a href="anuncie.html"><b>Anuncie no FOYER</b></a>.</p>
      <p>Quer falar com a redação? <a href="contato.html">Visite a página de contato</a>.</p>
      <h2>Leia o FOYER primeiro no Google</h2>
      <p>O Google deixa você escolher as fontes de notícia que prefere. Marque o FOYER e as nossas matérias aparecem em destaque quando o assunto é teatro, música e cultura.</p>
      {fonte_pref_html()}
    </div>
  </div>
</main>
'''

_email = _CFG.get('emailContato', '')
_email_bloco = (f'<p style="font-size:1.1rem">✉ <a href="mailto:{_rvesc(_email)}"><b>{_rvesc(_email)}</b></a></p>'
                if _email else
                '<p>✉ O e-mail da redação será publicado em breve.</p>')
_fones = ''.join(
    f'<p><b>{_rvesc(t["nome"])}</b> — {_rvesc(t["papel"])}<br>'
    f'☎ <a href="https://wa.me/55{"".join(ch for ch in t["fone"] if ch.isdigit())}" target="_blank" rel="noopener">'
    f'<b>{_rvesc(t["fone"])}</b></a> (WhatsApp)</p>'
    for t in _CFG.get('telefones', []))
contato_body = band('Fale conosco', 'Contato', 'Quer saber mais sobre o Foyer, sugerir uma pauta ou deixar uma mensagem?') + f'''
<main id="conteudo" class="wrap">
  <div class="art" style="max-width:820px; margin:0 auto">
    <div class="art-body" style="padding-top:34px">
      <h2>Fale com a gente</h2>
      <p>Sugestões de pauta, convites para coberturas e estreias, material de divulgação e errata:</p>
      {_email_bloco}
      {_fones}
      <h2>Publicidade e parcerias</h2>
      <p>Anúncios no site, páginas patrocinadas na Revista do FOYER e projetos especiais nos programas do canal.
      Na página <a href="anuncie.html"><b>Anuncie no FOYER</b></a> você vê cada formato em ação, sobe a sua arte,
      confere a aplicação e fecha em 5 passos — ou escreva para o e-mail acima com o assunto “Publicidade”.</p>
      <p><a class="bt-anuncie" href="anuncie.html">Ver formatos e anunciar →</a></p>
      <h2>Nossos canais</h2>
      <p>
        <a href="https://www.youtube.com/@Foyer.digital" target="_blank" rel="noopener">YouTube — @Foyer.digital ↗</a><br>
        <a href="https://open.spotify.com/show/4GBFkc9ZaHC09krfoguHbm" target="_blank" rel="noopener">Spotify — Programa do Foyer ↗</a><br>
        <a href="https://www.instagram.com/foyer.digital/" target="_blank" rel="noopener">Instagram — @foyer.digital ↗</a>
      </p>
    </div>
  </div>
</main>
'''

_top_pessoas = sorted(PESSOAS.items(), key=lambda x: _n_cit(x[1]), reverse=True)
# quem trabalha no FOYER não ocupa o topo do índice (mas segue com verbete e na busca)
def _slug_nome(n):
    import unicodedata as _u
    n = _u.normalize('NFKD', n).encode('ascii', 'ignore').decode()
    return _re.sub(r'[^a-zA-Z0-9]+', '-', n).strip('-').lower()
_CASA = {'pedro-amaral', 'isabel-branquinha', 'pedro-cantelli', 'pedro-cobron', 'gerson-steves'}
_CASA |= {_slug_nome(u.get('nome', '')) for u in _EQ_PUB}
_enc_rows = ''
for _sp, _pp in [x for x in _top_pessoas if x[0] not in _CASA][:60]:
    _enc_rows += f'''    <li><a class="ency-row" href="pessoa-{_sp}.html">
      <span class="nm">{_rvesc(_pp['nome'])}</span><span class="of">{_papeis_resumo(_pp['aparicoes'])}</span><span class="ct">{_ap_txt(_pp)}</span><span class="ar">→</span>
    </a></li>\n'''
# o número real já vai no HTML (12/10/2026): robô, prévia de link e leitor
# sem JavaScript liam "0 Pessoas mapeadas"; o JS só anima a partir dele
_capa_enc = ('<div class="ency-stats">'
  f'<div class="stat"><span class="n" data-v="{len(PESSOAS)}">{_num_br(len(PESSOAS))}</span><span class="l">Pessoas mapeadas</span></div>'
  f'<div class="stat"><span class="n" data-v="{len(MATERIAS)}">{_num_br(len(MATERIAS))}</span><span class="l">Matérias no acervo</span></div>'
  f'<div class="stat"><span class="n" data-v="{_n_eps}">{_num_br(_n_eps)}</span><span class="l">Episódios dos programas</span></div>'
  '</div>\n  <ul class="ency-table" aria-label="Índice de pessoas">'
  '<li aria-hidden="true"><div class="ency-row head"><span>Nome</span><span class="of">Presença</span><span class="ct">Aparições</span><span class="ar"></span></div></li>')
for _sp, _pp in [x for x in _top_pessoas if x[0] not in _CASA][:4]:
    _capa_enc += (f'<li><a class="ency-row" href="pessoa-{_sp}.html"><span class="nm">{_rvesc(_pp["nome"])}</span>'
                  f'<span class="of">{_papeis_resumo(_pp["aparicoes"])}</span>'
                  f'<span class="ct">{_n_cit(_pp)}</span><span class="ar">→</span></a></li>')
_capa_enc += '</ul>'
index_main = index_main.replace('__ENCICLOPEDIA_CAPA__', _capa_enc)
# as mais lidas da semana, logo abaixo das Notícias (12/10/2026)
index_main = index_main.replace('<div class="wrap">__MAIS_LIDAS__</div>',
                                (f'<div class="wrap">{_mais_lidas_html()}</div>' if _mais_lidas_html() else ''))

# ---- índice da Enciclopédia (05/10/2026): destaques com foto, folhear por
# letra e por função, quem entrou há pouco, os mais citados, e a busca.
_PESSOAS_IDX = [x for x in _top_pessoas if x[0] not in _CASA]
_destaque = [(sp, pp) for sp, pp in _PESSOAS_IDX if pp.get('foto')][:18]
_ency_cards = ''.join(
    f'<a class="ency-card" href="pessoa-{sp}.html">{_foto_verbete(pp, "")}<span class="tx"><b>{safe(pp["nome"])}</b><small>{safe(pp.get("funcao") or _papeis_resumo(pp["aparicoes"]))}</small></span></a>'
    for sp, pp in _destaque)
_hoje_iso = datetime.now(timezone.utc).date().isoformat()
_recentes = sorted([(sp, pp) for sp, pp in PESSOAS.items() if pp.get('primeira')], key=lambda x: x[1]['primeira'], reverse=True)[:12]
# auditoria de 12/10/2026: as linhas eram <a role="row"> dentro de role="table",
# e o papel de linha apagava o de link: o leitor de tela não achava nenhum dos
# nomes na lista de links. Agora é lista de verdade (<ul><li><a>), com o mesmo
# visual de tabela; o cabeçalho é só enfeite e fica escondido do leitor.
def _ency_row(sp, pp, conta=True):
    return (f'<li><a class="ency-row" href="pessoa-{sp}.html"><span class="nm">{_rvesc(pp["nome"])}'
            f'<small>{safe(pp.get("funcao") or "")}</small></span><span class="of">{_papeis_resumo(pp["aparicoes"])}</span>'
            f'<span class="ct">{_ap_txt(pp)}</span><span class="ar">→</span></a></li>\n')
_enc_rows = ''.join(_ency_row(sp, pp) for sp, pp in _PESSOAS_IDX[:60])
_enc_novos = ''.join(_ency_row(sp, pp) for sp, pp in _recentes)
_n_foto = sum(1 for pp in PESSOAS.values() if pp.get('foto'))
_n_bio = sum(1 for pp in PESSOAS.values() if pp.get('bio'))
enciclopedia_body = band('Projeto Foyer', 'Enciclopédia do FOYER', 'Quem faz o teatro e a cultura no Brasil: cada nome leva ao histórico completo de matérias e programas') + f"""
<main id="conteudo" class="wrap">
  <div class="ency-stats">
    <div class="stat"><span class="n" data-v="{len(PESSOAS)}">{_num_br(len(PESSOAS))}</span><span class="l">Pessoas mapeadas</span></div>
    <div class="stat"><span class="n" data-v="{_n_bio}">{_num_br(_n_bio)}</span><span class="l">Com bio</span></div>
    <div class="stat"><span class="n" data-v="{len(MATERIAS)}">{_num_br(len(MATERIAS))}</span><span class="l">Matérias no acervo</span></div>
    <div class="stat"><span class="n" data-v="{_n_eps}">{_num_br(_n_eps)}</span><span class="l">Episódios dos programas</span></div>
  </div>
  <form class="ency-search" role="search" aria-label="Buscar na enciclopédia" onsubmit="return false;">
    <input type="search" id="enc-q" placeholder="Busque uma pessoa — artista, autor, convidado…" aria-label="Buscar pessoa">
    <button type="submit">Buscar</button>
  </form>
  <div class="ency-letras" id="enc-letras" role="group" aria-label="Folhear por letra">
    <button type="button" data-l="" class="on" aria-pressed="true">Todos</button>{''.join(f'<button type="button" data-l="{c}" aria-pressed="false">{c}</button>' for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')}
  </div>
  <div class="ency-chips" id="enc-funcoes" role="group" aria-label="Filtrar por função">
    <button type="button" data-f="" class="on" aria-pressed="true">Todas as funções</button>
    <button type="button" data-f="atriz|ator|atuação" aria-pressed="false">Atrizes e atores</button>
    <button type="button" data-f="direção|diretor" aria-pressed="false">Direção</button>
    <button type="button" data-f="dramaturg|autor|escritor" aria-pressed="false">Dramaturgia</button>
    <button type="button" data-f="cantor|música|compositor|músico" aria-pressed="false">Música</button>
    <button type="button" data-f="produ" aria-pressed="false">Produção</button>
    <button type="button" data-f="coreogr|bailarin|dançarin" aria-pressed="false">Dança</button>
    <button type="button" data-f="cenogr|figurin|ilumina" aria-pressed="false">Cenografia, figurino e luz</button>
    <button type="button" data-f="apresenta|jornalista|crític" aria-pressed="false">Imprensa e programas</button>
  </div>
  <div id="enc-padrao">
    <div class="sec-head"><h2>Em destaque</h2><span class="note">os mais presentes no FOYER, com retrato</span></div>
    <div class="ency-grid">{_ency_cards}</div>
    <div class="ad-slot" data-ad-slot="1801"></div>
    <div class="sec-head"><h2>Entraram há pouco</h2><span class="note">nomes que chegaram ao acervo nas últimas publicações</span></div>
    <ul class="ency-table" aria-label="Novos na enciclopédia" style="margin-bottom:26px">
{_enc_novos}    </ul>
    <div class="sec-head"><h2>Os mais citados</h2><span class="note">60 nomes com mais aparições</span></div>
  </div>
  <p class="sr-only" id="enc-status" role="status"></p>
  <ul class="ency-table" aria-label="Índice de pessoas" id="enc-res">
{_enc_rows}  </ul>
  <p class="note" style="font-family:var(--mono);font-size:.6rem;letter-spacing:.12em;text-transform:uppercase;color:var(--ink-soft);padding:18px 0 40px">
    Índice montado automaticamente a partir do acervo do FOYER e completado com fontes públicas (Wikipédia). Use a busca, as letras e as funções para chegar aos {len(PESSOAS)} verbetes.
    Erro ou nome faltando? <a href="mailto:contato@foyer.digital?subject=Enciclopédia%20FOYER">Escreva para a redação</a>.
  </p>
</main>
<script>
(function(){{
  var IDX = null, res = document.getElementById('enc-res'), padrao = document.getElementById('enc-padrao'), lista0 = res.innerHTML;
  var q = document.getElementById('enc-q'), letra = '', funcao = '';
  function norm(t){{ return (t || '').normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase(); }}
  function linha(p){{
    var foto = p.p ? '<span class="vb-foto mini"><img src="' + p.p + '" alt="" loading="lazy"></span>' : '';
    return '<li><a class="ency-row" href="' + p.u + '"><span class="nm">' + p.n + (p.f ? '<small>' + p.f + '</small>' : '') + '</span><span class="of"></span><span class="ct">' + p.c + (p.c == 1 ? ' aparição' : ' aparições') + '</span><span class="ar">→</span></a></li>';
  }}
  // auditoria de 10/10/2026: a lista parava em 200 sem avisar (a letra M
  // terminava em 'Mary'). Agora conta tudo, desenha 200 e oferece o resto.
  var lim = 200, achados = [];
  function desenha(){{
    res.innerHTML = achados.length ? achados.slice(0, lim).map(linha).join('') + (achados.length > lim
        ? '<li><div class="ency-row head" style="grid-template-columns:1fr auto"><span>Mostrando ' + lim + ' de ' + achados.length.toLocaleString('pt-BR') + ' nomes</span><span class="ency-chips" style="margin:0"><button type="button" id="enc-todos">Mostrar todos</button></span></div></li>' : '')
      : '<li><div class="ency-row"><span class="nm">Nenhuma pessoa encontrada</span><span class="of"></span><span class="ct"></span><span class="ar"></span></div></li>';
    var bt = document.getElementById('enc-todos');
    if(bt) bt.addEventListener('click', function(){{
      var de = lim; lim = Infinity; desenha();
      var a = res.querySelectorAll('a.ency-row')[de]; if(a) a.focus();
    }});
  }}
  // auditoria de 12/10/2026: a lista mudava sem aviso para quem usa leitor de
  // tela; agora a contagem vai para uma região de status (só a contagem, não
  // a lista inteira)
  var st = document.getElementById('enc-status');
  function avisa(t){{ if(st) st.textContent = t; }}
  function marca(grupo, b){{
    [].forEach.call(grupo.querySelectorAll('button'), function(x){{
      x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
    }});
  }}
  function roda(){{
    var v = norm(q.value.trim());
    if(v.length < 2 && !letra && !funcao){{ res.innerHTML = lista0; padrao.style.display = ''; avisa(''); return; }}
    var go = function(){{
      // os termos do botão perdem o acento como a função do verbete
      // ('direção' nunca casava com 'direcao' e o filtro escondia 4 de 5 diretores)
      var hits = [], fs = funcao ? norm(funcao).split('|') : [];
      var lista = IDX.slice();
      if(letra) lista.sort(function(a, b){{ return norm(a.n) < norm(b.n) ? -1 : 1; }});
      for(var i = 0; i < lista.length; i++){{
        var p = lista[i], n = norm(p.n);
        if(v.length >= 2 && n.indexOf(v) === -1) continue;
        if(letra && n.charAt(0) !== letra.toLowerCase()) continue;
        if(fs.length){{ var f = norm(p.f); var ok = false; for(var k = 0; k < fs.length; k++) if(f.indexOf(fs[k]) !== -1) ok = true; if(!ok) continue; }}
        hits.push(p);
      }}
      padrao.style.display = 'none';
      achados = hits; lim = 200; desenha();
      var n = hits.length, fr = n === 1 ? '1 nome encontrado' : (n ? n.toLocaleString('pt-BR') + ' nomes encontrados' : 'Nenhuma pessoa encontrada');
      if(letra) fr += ' com a letra ' + letra;
      avisa(fr);
    }};
    if(IDX) go();
    else fetch('assets/pessoas-index.json').then(function(r){{ return r.json(); }}).then(function(d){{ IDX = d; go(); }});
  }}
  // espera a pessoa parar de digitar (150 ms) antes de redesenhar a lista (12/10/2026)
  var _espera = null;
  q.addEventListener('input', function(){{ clearTimeout(_espera); _espera = setTimeout(roda, 150); }});
  document.getElementById('enc-letras').addEventListener('click', function(e){{
    var b = e.target.closest('button'); if(!b) return;
    letra = b.dataset.l; marca(this, b); roda();
  }});
  document.getElementById('enc-funcoes').addEventListener('click', function(e){{
    var b = e.target.closest('button'); if(!b) return;
    funcao = b.dataset.f; marca(this, b); roda();
  }});
  var qs = new URLSearchParams(location.search).get('q'); if(qs){{ q.value = qs; roda(); }}
}})();
</script>
"""

# ---------------------------------------------------------------- monta tudo

# abertura do aplicativo: uma arte brutalista sorteada a cada entrada (só no app instalado)
_SPLASH = '''<div id="abre" hidden>
<style>
#abre{ position:fixed; inset:0; z-index:999; background:#380A06; opacity:1; transition:opacity .5s; }
#abre.sai{ opacity:0; pointer-events:none; }
#abre svg.fundo{ position:absolute; inset:0; width:100%; height:100%; }
#abre .marca{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center;
  justify-content:center; z-index:2; }
#abre.alto .marca{ justify-content:flex-start; padding-top:64px; }
#abre .marca img{ width:150px; filter:drop-shadow(0 4px 22px rgba(0,0,0,.55)); }
#abre .marca span{ margin-top:18px; font-family:var(--mono); font-weight:600; font-size:.6rem;
  letter-spacing:.34em; text-transform:uppercase; color:#CEB26A; text-align:center; padding:0 20px; }
</style>
<svg width="0" height="0" style="position:absolute">
<defs>
<filter id="ab-gr"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
<pattern id="ab-cab" width="62" height="44" patternUnits="userSpaceOnUse"><circle cx="31" cy="28" r="16" fill="#170606"/></pattern>
<pattern id="ab-lmp" width="46" height="46" patternUnits="userSpaceOnUse"><circle cx="23" cy="23" r="6" fill="#CEB26A"/></pattern>
<symbol id="ab-1" viewBox="0 0 390 844" preserveAspectRatio="xMidYMid slice"><rect width="390" height="844" fill="#380A06"/><polygon points="195,-40 30,844 360,844" fill="#E9CB85" opacity=".18"/><ellipse cx="195" cy="800" rx="150" ry="26" fill="#E9CB85" opacity=".3"/><circle cx="195" cy="690" r="26" fill="#120505"/><rect x="164" y="719" width="62" height="95" rx="10" fill="#120505"/><rect width="390" height="844" filter="url(#ab-gr)" opacity=".12"/></symbol>
<symbol id="ab-2" viewBox="0 0 390 844" preserveAspectRatio="xMidYMid slice"><rect width="390" height="844" fill="#4E0F09"/><rect x="10" width="18" height="844" fill="#380A06"/><rect x="54" width="22" height="844" fill="#380A06"/><rect x="100" width="16" height="844" fill="#380A06"/><rect x="142" width="24" height="844" fill="#380A06"/><rect x="192" width="18" height="844" fill="#380A06"/><rect x="234" width="22" height="844" fill="#380A06"/><rect x="280" width="16" height="844" fill="#380A06"/><rect x="322" width="24" height="844" fill="#380A06"/><rect x="366" width="18" height="844" fill="#380A06"/><rect width="390" height="90" fill="#E9CB85" opacity=".14"/><rect y="760" width="390" height="14" fill="#CEB26A" opacity=".85"/><rect width="390" height="844" filter="url(#ab-gr)" opacity=".12"/></symbol>
<symbol id="ab-3" viewBox="0 0 390 844" preserveAspectRatio="xMidYMid slice"><rect width="390" height="844" fill="#380A06"/><ellipse cx="195" cy="180" rx="300" ry="200" fill="#E9CB85" opacity=".13"/><rect y="560" width="390" height="284" fill="url(#ab-cab)"/><circle cx="217" cy="644" r="16" fill="#CEB26A"/><rect width="390" height="844" filter="url(#ab-gr)" opacity=".12"/></symbol>
<symbol id="ab-4" viewBox="0 0 390 844" preserveAspectRatio="xMidYMid slice"><rect width="390" height="844" fill="#380A06"/><rect width="390" height="56" fill="url(#ab-lmp)" opacity=".9"/><rect y="788" width="390" height="56" fill="url(#ab-lmp)" opacity=".9"/><rect x="36" y="250" width="318" height="344" fill="none" stroke="#CEB26A" stroke-width="3"/><rect x="36" y="250" width="318" height="344" fill="#E9CB85" opacity=".08"/><rect width="390" height="844" filter="url(#ab-gr)" opacity=".12"/></symbol>
<symbol id="ab-5" viewBox="0 0 390 844" preserveAspectRatio="xMidYMid slice"><rect width="390" height="844" fill="#380A06"/><rect x="62" width="4" height="844" fill="#CEB26A" opacity=".55"/><rect x="134" width="4" height="844" fill="#CEB26A" opacity=".4"/><rect x="206" width="4" height="844" fill="#CEB26A" opacity=".55"/><rect x="278" width="4" height="844" fill="#CEB26A" opacity=".4"/><rect x="336" width="4" height="844" fill="#CEB26A" opacity=".55"/><rect x="50" y="420" width="34" height="66" fill="#CEB26A" opacity=".32"/><rect x="194" y="240" width="34" height="66" fill="#CEB26A" opacity=".32"/><rect x="322" y="560" width="34" height="66" fill="#CEB26A" opacity=".32"/><rect width="390" height="844" filter="url(#ab-gr)" opacity=".12"/></symbol>
<symbol id="ab-6" viewBox="0 0 390 844" preserveAspectRatio="xMidYMid slice"><rect width="390" height="844" fill="#380A06"/><circle cx="195" cy="320" r="34" fill="#E9CB85" opacity=".18"/><circle cx="195" cy="460" r="34" fill="#E9CB85" opacity=".38"/><circle cx="195" cy="650" r="46" fill="#CEB26A"/><g stroke="#E9CB85" stroke-width="3" opacity=".7"><line x1="195" y1="560" x2="195" y2="530"/><line x1="131" y1="586" x2="110" y2="565"/><line x1="259" y1="586" x2="280" y2="565"/><line x1="105" y1="650" x2="75" y2="650"/><line x1="285" y1="650" x2="315" y2="650"/></g><rect width="390" height="844" filter="url(#ab-gr)" opacity=".12"/></symbol>
</defs>
</svg>
<svg class="fundo" viewBox="0 0 390 844" preserveAspectRatio="xMidYMid slice"><use id="abre-use" href="#ab-1"/></svg>
<div class="marca"><img src="assets/logo/foyer-stacked-gold-sm.png" alt="FOYER"><span class="abre-frase">O saguão do teatro brasileiro</span></div>
</div>
<script>(function(){try{
  var el = document.getElementById('abre');
  var app = window.matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  if(!app || sessionStorage.getItem('foyer-abriu')){ el.remove(); return; }
  sessionStorage.setItem('foyer-abriu', '1');
  var n = 1 + Math.floor(Math.random() * 6);
  document.getElementById('abre-use').setAttribute('href', '#ab-' + n);
  if(n === 6){ el.classList.add('alto'); el.querySelector('.abre-frase').textContent = 'Terceiro sinal: vai começar'; }
  el.hidden = false;
  setTimeout(function(){ el.classList.add('sai'); setTimeout(function(){ el.remove(); }, 550); }, 1400);
}catch(e){}})();</script>'''

# capa tem ordem própria: ticker+masthead antes da nav
# Título e descrição da capa com o que o FOYER é (auditoria de SEO de
# 21/11/2026): "FOYER" sozinho é palavra comum (saguão) e marca de outras
# empresas; o título precisa dizer teatro e teatro musical brasileiro.
capa_html = (head('FOYER | Portal de teatro e teatro musical brasileiro',
                  'O FOYER é o portal do teatro e do teatro musical brasileiro: notícias, crítica, o que está em cartaz, revista semanal, programas e a Enciclopédia do Teatro Musical Brasileiro.',
                  ld=BUSCA_LD, ads=True)
             + '\n' + _SPLASH + '\n' + DEFS + '\n' + '<header class="topo">\n' + index_body + '\n' + UTIL + '</header>\n' + nav('index.html')
             + '\n' + index_main + '\n' + ADS_CASA + FOOTER + '</body>\n</html>\n')
with open(os.path.join(ROOT, 'index.html'), 'w') as f:
    f.write(capa_html)
print('•', 'index.html', len(capa_html)//1024, 'KB')

import glob as _glob
for _f in _glob.glob(os.path.join(ROOT, 'post-*.html')) + _glob.glob(os.path.join(ROOT, 'noticias*.html')) + _glob.glob(os.path.join(ROOT, 'cat-*.html')) + _glob.glob(os.path.join(ROOT, 'pessoa-*.html')):
    os.remove(_f)

_tot = len(NOTICIAS)
_pages = (_tot + POR_PAGINA - 1) // POR_PAGINA
for _n in range(1, _pages + 1):
    _fname = 'noticias.html' if _n == 1 else f'noticias-p{_n}.html'
    page(_fname, 'Notícias de teatro e teatro musical | FOYER' if _n == 1 else f'Notícias de teatro e teatro musical, página {_n} | FOYER',
         ('Notícias de teatro, teatro musical e cultura no Brasil: estreias, elencos, temporadas, prêmios e bastidores, atualizadas todos os dias pela redação do FOYER.'
          if _n == 1 else f'Notícias de teatro e teatro musical do FOYER, página {_n} de {_pages}.'), 'noticias.html',
         listing_body(NOTICIAS, _n, _pages, 'noticias', 'Notícias',
                      f'{_tot} matérias no acervo — página {_n} de {_pages}'))

_TITULO_CAT = {'Crítica': 'Críticas escritas do acervo'}
# Título e descrição de cada editoria (auditoria de SEO de 21/11/2026): era
# "Teatro — FOYER" e "Matérias de Teatro no FOYER.", que não dizem nada ao
# Google. Editoria nova sem linha aqui fica com um texto genérico decente.
_SEO_CAT = {
    'Teatro': ('Notícias de teatro brasileiro',
               'Estreias, temporadas, elencos, montagens e bastidores do teatro brasileiro, com cobertura diária do FOYER.'),
    'Teatro Musical': ('Notícias de teatro musical no Brasil e na Broadway',
                       'Musicais em cartaz, estreias, elencos, audições e bastidores do teatro musical brasileiro e internacional.'),
    'Crítica': ('Críticas de teatro e teatro musical',
                'Críticas escritas do FOYER sobre espetáculos de teatro e teatro musical, com o olhar da redação.'),
    'Cinema': ('Cinema: notícias e estreias',
               'Notícias de cinema, estreias, festivais e adaptações de teatro e musicais para as telas.'),
    'Música': ('Música: notícias, shows e lançamentos',
               'Shows, discos, turnês e a música que atravessa o teatro e o teatro musical.'),
    'Dança': ('Dança: espetáculos e notícias',
              'Espetáculos de dança, companhias, estreias e festivais no Brasil.'),
    'Televisão': ('Televisão: notícias e bastidores',
                  'Novelas, séries e programas de TV, e os artistas do teatro que passam pela televisão.'),
    'Streaming': ('Streaming: séries, filmes e musicais',
                  'O que estreia no streaming, com atenção a musicais, adaptações e artistas do teatro.'),
    'Literatura': ('Literatura: livros, autores e dramaturgia',
                   'Lançamentos, autores, dramaturgia publicada e os livros que viram palco.'),
    'Exposições': ('Exposições em cartaz e arte',
                   'Exposições, mostras e museus, com destaque para o que dialoga com as artes cênicas.'),
    'Audições': ('Audições e testes para teatro e musicais',
                 'Audições abertas, testes de elenco e oportunidades para artistas de teatro e teatro musical.'),
    'Edital': ('Editais de cultura e teatro',
               'Editais, leis de incentivo, prêmios e chamadas abertas para quem faz teatro e cultura no Brasil.'),
    'Show': ('Shows: agenda e notícias',
             'Shows, turnês e apresentações musicais no Brasil.'),
    'Festa': ('Festas e eventos culturais', 'Festas, celebrações e eventos da cena cultural.'),
    'Programa': ('Programas do FOYER', 'Os programas em vídeo e áudio do FOYER, com entrevistas e bastidores.'),
    'Astrologia': ('Astrologia', 'A coluna de astrologia do FOYER.'),
    'Notícia': ('Notícias de cultura', 'Notícias de cultura do FOYER.'),
}
for _c in _cats:
    _posts = [x for x in NOTICIAS if x['cat'] == _c or _c in x.get('cats', [])]
    _cp = (len(_posts) + POR_PAGINA - 1) // POR_PAGINA
    _base = 'cat-' + _cat_slug(_c)
    for _n in range(1, _cp + 1):
        _fname = f'{_base}.html' if _n == 1 else f'{_base}-p{_n}.html'
        # cat-critica.html e critica.html tinham o mesmo título "Crítica —
        # FOYER" (12/10/2026): a editoria de textos ganha nome próprio, e a
        # seção Crítica (com os vídeos) fica com o nome curto
        _tc = _TITULO_CAT.get(_c, _c)
        _st, _sd = _SEO_CAT.get(_c, (_tc, f'Notícias e matérias de {_c} no FOYER, o portal do teatro e do teatro musical brasileiro.'))
        page(_fname, f'{_st} | FOYER' if _n == 1 else f'{_st}, página {_n} | FOYER',
             _sd if _n == 1 else f'{_sd.rstrip(".")}. Página {_n} de {_cp}.', 'noticias.html',
             listing_body(_posts, _n, _cp, _base, _c,
                          f'{len(_posts)} matérias — página {_n} de {_cp}', active=_c))

_ec_posts = [x for x in NOTICIAS if _em_cartaz(x)]
_ec_pages = max(1, (len(_ec_posts) + POR_PAGINA - 1) // POR_PAGINA)
for _n in range(1, _ec_pages + 1):
    _fname = 'cat-em-cartaz.html' if _n == 1 else f'cat-em-cartaz-p{_n}.html'
    page(_fname, 'Em cartaz: peças e musicais em temporada | FOYER' if _n == 1 else f'Em cartaz, página {_n} | FOYER',
         'Peças em temporada agora, cobertas pelo FOYER.' if _n == 1 else f'Peças em temporada agora, cobertas pelo FOYER, página {_n} de {_ec_pages}.', 'noticias.html',
         listing_body(_ec_posts, _n, _ec_pages, 'cat-em-cartaz', 'Em Cartaz',
                      f'{len(_ec_posts)} espetáculo(s) em temporada agora — a página se atualiza sozinha',
                      active='Em Cartaz'))

# ---------------------------------------------------------------- OPINIÃO (seção)
def _op_foto(nome, tam='mini'):
    c = COLUNISTAS.get(nome) or {}
    f = c.get('foto') or ''
    if f and os.path.exists(os.path.join(ROOT, f)):
        return f'<span class="op-foto {tam}"><img src="{f}" alt="{safe(nome)}" loading="lazy"></span>'
    return f'<span class="op-foto {tam}"><i>{safe((nome or "F")[:1])}</i></span>'

def op_cell(p):
    """Card de opinião: selo do tipo, quem assina (com função) e a data, no
    molde do card comum do site."""
    href = 'post-' + p['slug'] + '.html'
    fn = _funcao_autor(p)
    quem = 'Editorial do Foyer' if p.get('tipo') == 'editorial' else (_e(p['author']) + (f' · {_e(fn)}' if fn else ''))
    return (f'    <article class="news-cell{" tipo" if _sem_foto_op(p) else ""}" data-cat="{_e(p["cat"])}">\n'
            f'      {real_ph(p, href, cap=False)}\n'
            f'      <div class="cbody">\n'
            + (f'        <p>{p["desc"][:110]}…</p>\n' if _sem_foto_op(p) else
               f'        <span class="tag wine">{_selo_opiniao(p)}</span>\n'
               f'        <h3><a href="{href}">{_e(p["title"])}</a></h3>\n')
            + f'        <div class="meta-row">\n'
            f'          <span class="meta-l">{short_date(p)} — {quem}</span>\n'
            f'          <button class="share-min" data-share="native" data-title="{safe(p["title"])}" data-url="{BASE}/{href}">Compartilhar ↗</button>\n'
            f'        </div>\n'
            f'      </div>\n'
            f'    </article>')

def _op_destaque(p, rotulo):
    href = 'post-' + p['slug'] + '.html'
    fn = _funcao_autor(p)
    if p.get('tipo') == 'editorial':
        quem = '<b>Editorial do Foyer</b>'
        foto = ''
    else:
        quem = f'por <b>{safe(p["author"])}</b>' + (f', {safe(fn)}' if fn else '')
        foto = _op_foto(p['author'], 'grande')
    desc = _corta(p['desc'], 220)
    return (f'  <article class="op-destaque{" tipo" if _sem_foto_op(p) else ""}">\n'
            + (_capa_tipo(p, href, grande=True, classe='op-capa ph-tipo') + '\n' if _sem_foto_op(p) else
               f'    <a class="op-capa" href="{href}" aria-label="{safe(p["title"])}"><img src="{wiximg(p["img"])}" alt="" loading="lazy" onerror="this.parentNode.style.display=\'none\'"></a>\n')
            + f'    <div class="op-txt">\n'
            + ('' if _sem_foto_op(p) else
               f'      <span class="tag wine">{rotulo}</span>\n'
               f'      <h2><a href="{href}">{_e(p["title"])}</a></h2>\n')
            + f'      <p class="dek">{desc}</p>\n'
            f'      <div class="op-assina">{foto}<span>{quem}<small>{p["date"]}</small></span></div>\n'
            f'    </div>\n'
            f'  </article>')

_OP_ESTILO = """
  <style>
    .op-sec{ margin:0 0 44px; }
    .op-destaque{ display:grid; grid-template-columns:1.15fr 1fr; border:var(--b); background:var(--paper); overflow:hidden; }
    .op-capa{ display:block; aspect-ratio:16/10; border-right:var(--b); background:var(--paper-2); }
    .op-capa img{ width:100%; height:100%; object-fit:cover; display:block; }
    .op-txt{ padding:24px 26px 22px; display:flex; flex-direction:column; }
    /* capa tipográfica: o título já está na capa; o resumo e a assinatura ficam centrados ao lado */
    .op-destaque.tipo .op-capa{ aspect-ratio:16/9; }
    .op-destaque.tipo .op-txt{ justify-content:center; gap:22px; }
    .op-destaque.tipo .op-txt .dek{ font-size:1.08rem; line-height:1.6; margin:0; }
    .op-destaque.tipo .op-assina{ margin-top:0; }
    .op-txt h2{ font-family:var(--black); font-weight:400; text-transform:uppercase; letter-spacing:-.01em;
      font-size:clamp(1.3rem,2.4vw,2rem); line-height:1.02; margin:12px 0 12px; text-wrap:balance; }
    .op-txt h2 a{ color:inherit; text-decoration:none; }
    .op-txt h2 a:hover{ text-decoration:underline; text-underline-offset:4px; }
    .op-txt .dek{ margin:0 0 18px; color:var(--ink-soft); line-height:1.55; font-size:.95rem; }
    .op-assina{ margin-top:auto; display:flex; align-items:center; gap:12px; font-family:var(--sans); font-size:.9rem; }
    .op-assina small{ display:block; font-family:var(--mono); font-size:.58rem; letter-spacing:.12em; text-transform:uppercase; color:var(--ink-soft); margin-top:3px; }
    .op-foto{ flex:0 0 44px; width:44px; height:44px; border:2px solid var(--ink); overflow:hidden; background:var(--wine);
      display:inline-flex; align-items:center; justify-content:center; }
    .op-foto.grande{ flex-basis:56px; width:56px; height:56px; }
    .op-foto img{ width:100%; height:100%; object-fit:cover; object-position:center 25%; display:block; }
    .op-foto i{ font-style:normal; font-family:var(--didone); color:var(--gold); font-size:1.3rem; }
    .op-colunista{ display:flex; align-items:center; gap:12px; margin:18px 0 12px; }
    .op-colunista b{ display:block; font-family:var(--sans); font-size:1rem; }
    .op-colunista span{ font-family:var(--mono); font-size:.58rem; letter-spacing:.12em; text-transform:uppercase; color:var(--ink-soft); }
    .op-vazio{ font-family:var(--sans); color:var(--ink-soft); padding:30px 0; }
    .bl-funcao{ font-weight:400; text-transform:none; letter-spacing:0; }
    @media (max-width:820px){
      .op-destaque{ grid-template-columns:1fr; }
      .op-capa{ border-right:0; border-bottom:var(--b); }
    }
  </style>
"""

def _op_filtros(active):
    """A barra de filtros da seção, no molde da de Notícias: Tudo, Colunas,
    Artigos e, só quando existir algum, Editoriais (sem contagem, pedido do
    Pedro, 01/10/2026)."""
    n = lambda t: len([x for x in OPINIAO if x.get('tipo') == t])
    itens = [('opiniao.html', 'Tudo', '*'), ('opiniao-colunas.html', 'Colunas', 'coluna'), ('opiniao-artigos.html', 'Artigos', 'artigo')]
    if n('editorial'):
        itens.append(('opiniao-editoriais.html', 'Editoriais', 'editorial'))
    return '<nav class="filters" aria-label="Ver só um tipo">' + ''.join(
        f'<a href="{h}"{" class=on aria-current=page" if a == active else ""}>{r}</a>' for h, r, a in itens) + '</nav>'

def _op_colunas_html(lista, cabecalho_sempre=False):
    """Colunas agrupadas por colunista (da mais nova para a mais antiga)."""
    ordem, grupos = [], {}
    for x in lista:
        if x['author'] not in grupos:
            ordem.append(x['author']); grupos[x['author']] = []
        grupos[x['author']].append(x)
    html = ''
    for nome in ordem:
        g = grupos[nome]
        c = COLUNISTAS.get(nome) or {}
        if cabecalho_sempre or len(ordem) > 1:
            sub = ' · '.join(v for v in [c.get('coluna') or g[0].get('coluna') or '', c.get('periodicidade') or '', c.get('funcao') or g[0].get('autorFuncao') or ''] if v)
            html += f'<div class="op-colunista">{_op_foto(nome)}<div><b>{safe(nome)}</b><span>{safe(sub)}</span></div></div>'
        html += '<div class="news-grid three">\n' + '\n'.join(op_cell(x) for x in g) + '\n</div>'
    return html

def _op_pagina(active, miolo):
    return (band('Seção', 'Opinião', 'Colunas, artigos de convidados e os editoriais do FOYER')
            + '\n<main id="conteudo" class="wrap">' + _OP_ESTILO + '\n' + _op_filtros(active) + '\n' + miolo
            # o mesmo espaço de publicidade das listas de Notícias (1003): a seção
            # nasceu sem ele em 01/10/2026 e ficou fora da receita do Google
            + '\n  <div class="ad-slot" data-ad-slot="1003"></div>\n</main>\n')

def opiniao_body():
    """A página Tudo é um índice: no alto, o ÚLTIMO texto que saiu em
    Opinião, seja coluna, artigo ou editorial (pedido do Pedro, 01/10/2026);
    depois as colunas e os artigos mais recentes, com atalho para as listas."""
    if not OPINIAO:
        return _op_pagina('*', '<p class="op-vazio">A seção está sendo preparada. As primeiras colunas chegam em breve.</p>')
    ultimo = OPINIAO[0]
    colunas = [x for x in OPINIAO if x.get('tipo') == 'coluna' and x is not ultimo]
    artigos = [x for x in OPINIAO if x.get('tipo') == 'artigo' and x is not ultimo]
    partes = ['<section class="op-sec"><div class="sec-head"><h2>O mais recente</h2><span class="note">o último texto publicado em Opinião</span></div>'
              + _op_destaque(ultimo, _selo_opiniao(ultimo)) + '</section>']
    if colunas:
        partes.append('<section class="op-sec" id="colunas"><div class="sec-head"><h2>Colunas</h2><span class="note">as mais recentes</span>'
                      '<a href="opiniao-colunas.html" class="all">Todas →</a></div>' + _op_colunas_html(colunas[:6]) + '</section>')
    if artigos:
        partes.append('<section class="op-sec" id="artigos"><div class="sec-head"><h2>Artigos</h2><span class="note">convidados do FOYER, os mais recentes</span>'
                      '<a href="opiniao-artigos.html" class="all">Todos →</a></div>'
                      '<div class="news-grid three">\n' + '\n'.join(op_cell(x) for x in artigos[:6]) + '\n</div></section>')
    return _op_pagina('*', ''.join(partes))

def opiniao_lista_body(tipo):
    lista = [x for x in OPINIAO if x.get('tipo') == tipo]
    titulo = {'coluna': 'Colunas', 'artigo': 'Artigos', 'editorial': 'Editoriais'}[tipo]
    nota = {'coluna': 'espaço fixo de cada colunista, da mais nova para a mais antiga',
            'artigo': 'textos avulsos de convidados', 'editorial': 'a opinião do FOYER, assinada pela casa'}[tipo]
    vazio = {'coluna': 'Ainda não há colunas publicadas.', 'artigo': 'Ainda não há artigos publicados.',
             'editorial': 'O FOYER ainda não publicou editoriais.'}[tipo]
    miolo = f'<section class="op-sec"><div class="sec-head"><h2>{titulo}</h2><span class="note">{nota}</span></div>'
    if not lista:
        miolo += f'<p class="op-vazio">{vazio}</p>'
    elif tipo == 'coluna':
        miolo += _op_colunas_html(lista, cabecalho_sempre=True)
    else:
        miolo += '<div class="news-grid three">\n' + '\n'.join(op_cell(x) for x in lista) + '\n</div>'
    return _op_pagina(tipo, miolo + '</section>')

# lista ainda vazia (Editoriais, hoje) sai do Google e do sitemap até ganhar o
# primeiro texto; ninguém linka para ela, e página vazia conta como conteúdo
# raso (auditoria de 10/10/2026)
_OP_VAZIAS = set()
for _t, _f, _d in (('coluna', 'opiniao-colunas.html', 'As colunas de opinião do FOYER, por colunista.'),
                   ('artigo', 'opiniao-artigos.html', 'Artigos de opinião de convidados do FOYER.'),
                   ('editorial', 'opiniao-editoriais.html', 'Os editoriais do FOYER.')):
    _vz = not any(x.get('tipo') == _t for x in OPINIAO)
    if _vz:
        _OP_VAZIAS.add(_f)
    page(_f, {'coluna': 'Colunas', 'artigo': 'Artigos', 'editorial': 'Editoriais'}[_t] + ' — Opinião — FOYER', _d, 'opiniao.html', opiniao_lista_body(_t),
         robots=('noindex,follow' if _vz else ''))
page('opiniao.html', 'Opinião — FOYER', 'Colunas, artigos de convidados e os editoriais do FOYER sobre teatro, música e cultura.', 'opiniao.html', opiniao_body())
# a categoria antiga vira ponte para a seção: nenhum link compartilhado quebra
for _old in ('cat-artigo-de-opiniao.html', 'cat-artigo-de-opiniao-p2.html'):
    with open(os.path.join(ROOT, _old), 'w') as _f:
        _f.write('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
                 '<meta http-equiv="refresh" content="0; url=opiniao.html">'
                 '<link rel="canonical" href="' + BASE + '/opiniao.html"><meta name="robots" content="noindex">'
                 '<title>Opinião — FOYER</title></head>'
                 '<body><p>Os artigos de opinião agora ficam em <a href="opiniao.html">Opinião</a>.</p></body></html>')
print('• opiniao.html + pontes de cat-artigo-de-opiniao')
# endereços antigos que ainda podem estar em links de fora (05/10/2026)
for _old, _novo, _tit in (('assine.html', 'revista.html#assinar', 'Assine a Revista — FOYER'),
                          ('em-cartaz.html', 'agenda.html', 'Agenda — FOYER')):
    with open(os.path.join(ROOT, _old), 'w') as _f:
        _f.write('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
                 '<meta http-equiv="refresh" content="0; url=' + _novo + '">'
                 '<link rel="canonical" href="' + BASE + '/' + _novo.split('#')[0] + '"><meta name="robots" content="noindex">'
                 '<title>' + _tit + '</title></head>'
                 '<body><p>Esta página mudou de endereço: <a href="' + _novo + '">' + _tit + '</a>.</p></body></html>')

page('critica.html', 'Crítica — FOYER', 'Críticas de teatro, musicais, dança e ópera no FOYER.', 'critica.html', critica_body, extra=YT_PRECONNECT)
page('entrevistas.html', 'Entrevistas — FOYER', 'Entrevistas com artistas e profissionais do palco.', 'entrevistas.html', entrevistas_body, extra=YT_PRECONNECT)
page('agenda.html', 'Agenda — FOYER', 'Estreias, temporadas e eventos de teatro pelo Brasil.', 'agenda.html', agenda_body)
page('programas.html', 'Programas — FOYER', 'Os programas do canal Foyer no YouTube e Spotify.', 'programas.html', programas_body, extra=YT_PRECONNECT)
page('enciclopedia.html', 'Enciclopédia — FOYER', 'Enciclopédia do Teatro Musical Brasileiro: artistas, espetáculos e fichas técnicas.', 'enciclopedia.html', enciclopedia_body)
page('revista.html', 'A Revista — FOYER', 'A revista semanal do Foyer: edições fechadas para ler online ou baixar em PDF.', 'revista.html', revista_body)
# Busca e descadastro são ferramentas, não conteúdo (12/10/2026): ficam fora
# do Google (noindex, mas os links seguem valendo) e fora do sitemap.
page('busca.html', 'Buscar — FOYER', 'Busque matérias, críticas, artistas e espetáculos no FOYER.', 'busca.html',
     busca_body.replace('__ACERVO__', f'{len(MATERIAS):,}'.replace(',', '.')), robots='noindex,follow')
page('sobre.html', 'Quem somos — FOYER', 'O FOYER: portal de jornalismo cultural e canal de programas sobre teatro, música e artes.', 'index.html', sobre_body)
page('contato.html', 'Contato — FOYER', 'Fale com a redação do FOYER: pautas, imprensa, parcerias e publicidade.', 'index.html', contato_body)
principios_body = band('Institucional', 'Princípios Editoriais', 'Como o FOYER apura, escreve e corrige') + '''
<main id="conteudo" class="wrap">
  <div class="art" style="max-width:820px; margin:0 auto">
    <div class="art-body" style="padding-top:34px">
      <h2>O que publicamos</h2>
      <p>O FOYER cobre teatro, música e artes cênicas no Brasil e no mundo: notícias, guias de programação, explicadores, perfis e memória do palco. Todo conteúdo publicado é baseado em fatos verificáveis, com fontes citadas no próprio texto sempre que a informação não for de apuração direta da casa.</p>
      <h2 id="apuracao">Apuração e revisão</h2>
      <p>Usamos ferramentas digitais de pesquisa e checagem. Todo texto é editado e aprovado por um editor, que responde pelo que foi publicado. Serviço (datas, horários, preços e locais) é conferido na fonte antes da publicação e vale para a data em que a matéria foi ao ar.</p>
      <h2 id="correcoes">Correções</h2>
      <p>Erramos? Corrigimos. Matérias corrigidas ou ampliadas exibem o selo "Atualizada em" com data e horário da mudança. Para apontar um erro, escreva para <a href="mailto:programafoyer@gmail.com">programafoyer@gmail.com</a> com o endereço da matéria: respondemos e, quando for o caso, corrigimos com registro visível.</p>
      <h2>Imagens e créditos</h2>
      <p>Usamos fotografias de divulgação oficial das produções que cobrimos, imagens em licença livre (com autor e licença citados) e material próprio. Quando não há foto liberada para uso, a matéria pode levar uma ilustração feita com inteligência artificial, sempre identificada no crédito e nunca apresentada como registro de uma cena ou de uma pessoa real. O crédito acompanha a imagem na página da matéria. Nas capas e listas, ele aparece ao passar o mouse sobre a foto.</p>
      <h2>Independência</h2>
      <p>Conteúdo publicitário ou patrocinado, quando existir, é identificado como tal. A curadoria dos guias e da agenda é decisão exclusiva da redação, sem interferência de bilheteiras ou produções.</p>
      <h2>Quem responde</h2>
      <p>O FOYER é dirigido por Pedro Amaral e Isabel Branquinha. Fale com a redação: <a href="mailto:programafoyer@gmail.com">programafoyer@gmail.com</a> ou pela página de <a href="contato.html">contato</a>.</p>
    </div>
  </div>
</main>
'''
page('principios.html', 'Princípios Editoriais — FOYER', 'Como o FOYER apura, escreve, credita imagens e corrige: os princípios editoriais da casa.', 'principios.html', principios_body)
# ---------------------------------------------------------------- PRODUÇÕES DO FOYER
# A vitrine do estúdio (produção, assessoria de imprensa, redes sociais para
# espetáculos). Fica FORA do menu principal de propósito: o leitor de notícia
# não precisa dela; o Pedro manda o endereço para clientes. Só no rodapé e no
# mapa do site. Sem publicidade da casa (cliente não vê anúncio de outra
# peça). Tudo que aparece vem de import/producoes.json. Os trabalhos com
# "exemplo": true são mockups ilustrativos, carimbados como tal na página
# (nunca um cliente inventado passando por real); o chefe troca pela Coxia.

_PR_ICONES = {
    0: '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 18h36v22a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2z"/><path d="M6 18l4-9h32l-4 9"/><path d="M14 9l4 9M22 9l4 9M30 9l4 9"/><path d="M18 30h12"/></svg>',
    1: '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 20v8a3 3 0 0 0 3 3h5l16 8V9L14 17H9a3 3 0 0 0-3 3z"/><path d="M36 18a8 8 0 0 1 0 12"/><path d="M40 13a14 14 0 0 1 0 22"/><path d="M14 31l2 9h5l-2-9"/></svg>',
    2: '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="14" y="4" width="20" height="40" rx="4"/><path d="M21 8h6"/><path d="M24 36h.01"/><path d="M24 28s-6-4-6-8a3.5 3.5 0 0 1 6-2.5A3.5 3.5 0 0 1 30 20c0 4-6 8-6 8z"/></svg>',
}

def producoes_body():
    try:
        d = _json.load(open(os.path.join(ROOT, 'import/producoes.json')))
        _eqd = _json.load(open(os.path.join(ROOT, 'import/equipe.json')))
    except (OSError, ValueError):
        return None
    eq = {u['id']: u for u in _eqd.get('usuarios', [])}
    ct = d.get('contato', {})
    hero = d.get('hero', {})
    fone = ''.join(ch for ch in ct.get('whatsapp', '') if ch.isdigit())
    zap = 'https://wa.me/55' + fone + '?text=' + _uq.quote(ct.get('mensagem', '')) if fone else ''
    # letreiro: a fita repete duas vezes para a rolagem ser contínua
    _let = ''.join(f'<span>{safe(x)}</span><i>✦</i>' for x in d.get('letreiro', []))
    letreiro = f'<div class="pr-let" aria-hidden="true"><div class="pr-let-fita">{_let}{_let}{_let}</div></div>' if _let else ''
    manifesto = ''.join(f'<p>{safe(x)}</p>' for x in d.get('manifesto', []))
    servicos = ''.join(
        f'<article class="pr-serv pr-rv"><span class="pr-ico">{_PR_ICONES.get(i, "")}</span><span class="pr-n">{i + 1:02d}</span><h3>{safe(sv["nome"])}</h3>'
        + (f'<p class="pr-para">{safe(sv["para"])}</p>' if sv.get('para') else '')
        + f'<p>{safe(sv["texto"])}</p>'
        + ('<b class="pr-inc">O que entra</b><ul>' + ''.join(f'<li>{safe(x)}</li>' for x in sv.get('inclui', [])) + '</ul>' if sv.get('inclui') else '')
        + '</article>'
        for i, sv in enumerate(d.get('servicos', [])))
    passos = ''.join(
        f'<li class="pr-passo pr-rv"><span class="pr-num">{i + 1}</span><div><h3>{safe(p["nome"])}</h3><p>{safe(p["texto"])}</p></div></li>'
        for i, p in enumerate(d.get('passos', [])))
    difs = ''.join(
        f'<article class="pr-dif pr-rv"><h3>{safe(x["nome"])}</h3><p>{safe(x["texto"])}</p></article>'
        for x in d.get('diferenciais', []))
    faq = ''.join(
        f'<details class="pr-faq"><summary>{safe(x["p"])}</summary><p>{safe(x["r"])}</p></details>'
        for x in d.get('faq', []))
    cases = ''
    # um item vazio (null) gravado por engano no arquivo não pode derrubar o
    # deploy do site inteiro: só entra o que é trabalho de verdade
    _cases = [c for c in (d.get('cases') or []) if isinstance(c, dict)]
    if _cases:
        tem_ex = any(c.get('exemplo') for c in _cases)
        cards = ''
        for k, c in enumerate(_cases):
            if c.get('exemplo'):
                n_arte = int(c.get('arte') or (k % 6) + 1)
                img = (f'<span class="ph"><svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice"><use href="#ph-{n_arte}"/></svg>'
                       f'<i class="pr-ex">Exemplo ilustrativo</i></span>')
            elif c.get('img'):
                img = (f'<span class="ph"><img src="{c["img"]}" alt="{safe(c.get("titulo", ""))}" loading="lazy" '
                       f'onerror="this.parentNode.style.display=\'none\'"></span>')
            else:
                img = ''
            tags = ''.join(f'<span class="tag wine">{safe(t)}</span>' for t in c.get('servicos', []))
            ano = f'<span class="pr-ano">{safe(str(c["ano"]))}</span>' if c.get('ano') else ''
            blocos = ''
            if c.get('desafio'):
                blocos += f'<div class="pr-bl"><b>O desafio</b><p>{safe(c["desafio"])}</p></div>'
            if c.get('texto'):
                blocos += f'<div class="pr-bl"><b>O que fizemos</b><p>{safe(c["texto"])}</p></div>'
            if c.get('resultado'):
                blocos += f'<div class="pr-bl res"><b>O resultado</b><p>{safe(c["resultado"])}</p></div>'
            link = f'<a class="pr-mais" href="{c["link"]}" target="_blank" rel="noopener">Ver o espetáculo ↗</a>' if c.get('link') else ''
            cards += (f'<article class="pr-case pr-rv">{img}<div class="pr-case-txt"><div class="tags">{tags}{ano}</div>'
                      f'<h3>{safe(c.get("titulo", ""))}</h3>{blocos}{link}</div></article>')
        nota = ('<p class="pr-sub">Enquanto os trabalhos do estúdio entram nesta página, os cartões abaixo são exemplos ilustrativos '
                'de como cada caso é contado: o desafio, o que foi feito e o resultado.</p>') if tem_ex else \
               '<p class="pr-sub">Cada trabalho contado do mesmo jeito: o desafio, o que foi feito e o resultado.</p>'
        cases = f'<section class="pr-sec" id="trabalhos"><h2>Trabalhos</h2>{nota}<div class="pr-cases">{cards}</div></section>'
    depo = ''
    _depos = [x for x in (d.get('depoimentos') or []) if isinstance(x, dict)]
    if _depos:
        depo = '<section class="pr-sec"><h2>Quem já trabalhou com a gente</h2><div class="pr-depos">' + ''.join(
            f'<blockquote class="pr-depo pr-rv"><p>“{safe(x["texto"])}”</p><footer><b>{safe(x.get("quem", ""))}</b>'
            + (f'<span>{safe(x["cargo"])}</span>' if x.get('cargo') else '') + '</footer></blockquote>'
            for x in _depos) + '</div></section>'
    quem = ''
    for uid in d.get('quem', []):
        u = eq.get(uid)
        if not u:
            continue
        paras = [x.strip() for x in (u.get('bio') or '').split('\n') if x.strip()][:2]
        bio = ''.join(f'<p>{safe(x)}</p>' for x in paras)
        cobre = f'<p class="pr-cobre"><b>Cobre no FOYER:</b> {safe(u["cobre"])}</p>' if u.get('cobre') else ''
        foto = (f'<span class="pr-foto"><img src="{u["foto"]}" alt="{safe(u["nome"])}"></span>'
                if u.get('foto') and os.path.exists(os.path.join(ROOT, u['foto']))
                else f'<span class="pr-foto"><i>{safe(u["nome"][:1])}</i></span>')
        quem += (f'<article class="pr-pessoa pr-rv">{foto}<div><h3>{safe(u["nome"])}</h3>'
                 f'<span class="pr-cargo">{safe(u.get("cargo", ""))}</span>{bio}{cobre}</div></article>')
    contato_btns = ''
    if zap:
        contato_btns += f'<a class="pr-bt" href="{zap}" target="_blank" rel="noopener">WhatsApp · {safe(ct.get("nomeWhats", ""))}</a>'
    if ct.get('email'):
        contato_btns += f'<a class="pr-bt alt" href="mailto:{ct["email"]}">{safe(ct["email"])}</a>'
    hero_btn = (f'<a class="pr-bt" href="{zap}" target="_blank" rel="noopener">{safe(hero.get("botao", "Falar no WhatsApp"))}</a>' if zap else '') + \
               '<a class="pr-bt alt" href="#trabalhos">Ver trabalhos ↓</a>'
    atende = f'<p class="pr-atende"><b>Atendemos</b> {safe(hero["atende"])}</p>' if hero.get('atende') else ''
    flutua = (f'<a class="pr-zap" href="{zap}" target="_blank" rel="noopener" aria-label="Falar no WhatsApp" title="Falar no WhatsApp">'
              '<svg viewBox="0 0 32 32" fill="currentColor" aria-hidden="true"><path d="M16 3C9 3 3.3 8.6 3.3 15.5c0 2.4.7 4.7 1.9 6.7L3 29l7-1.8c1.9 1 4 1.6 6.1 1.6 7 0 12.7-5.6 12.7-12.5S23 3 16 3zm0 22.9c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4.1 1.1 1.1-4-.3-.4a10.2 10.2 0 0 1-1.6-5.4C5.3 9.8 10.1 5.1 16 5.1s10.7 4.7 10.7 10.4S21.9 25.9 16 25.9zm5.9-7.8c-.3-.2-1.9-.9-2.2-1-.3-.1-.5-.2-.7.2-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.6-1.6-1-.9-1.6-1.9-1.8-2.2-.2-.3 0-.5.1-.7l.5-.6.3-.5c.1-.2.1-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4-.3.3-1.1 1.1-1.1 2.7s1.2 3.1 1.3 3.3c.2.2 2.3 3.5 5.6 4.9 2.6 1 3.1.8 3.7.8.6-.1 1.9-.8 2.1-1.5.3-.7.3-1.4.2-1.5-.1-.2-.3-.3-.5-.5z"/></svg></a>') if zap else ''
    estilo = """
  <style>
    .pr{ max-width:1080px; padding-top:22px; }
    .pr-rv{ opacity:0; transform:translateY(16px); transition:opacity .6s ease, transform .6s ease; }
    .pr-rv.in{ opacity:1; transform:none; }
    @media (prefers-reduced-motion:reduce){ .pr-rv{ opacity:1; transform:none; transition:none; } }
    /* o letreiro: fita que rola como marquise de teatro */
    /* fundo escuro fixo (12/10/2026): no Blackout o --ink vira creme e o
       dourado da fita sumia (1,25:1) */
    .pr-let{ overflow:hidden; border:3px solid var(--ink); border-bottom:0; background:#16100D; color:var(--gold-hi, var(--gold)); }
    .pr-let-fita{ display:flex; gap:22px; white-space:nowrap; padding:10px 0; width:max-content; animation:prFita 38s linear infinite;
      font-family:var(--mono); font-size:.62rem; letter-spacing:.32em; text-transform:uppercase; }
    .pr-let-fita i{ font-style:normal; color:var(--gold); }
    @keyframes prFita{ to{ transform:translateX(-33.333%); } }
    @media (prefers-reduced-motion:reduce){ .pr-let-fita{ animation:none; } }
    /* o palco: fundo vinho FIXO com cortina que abre; cores claras fixas por cima, o Blackout não muda este bloco */
    .pr-palco{ position:relative; overflow:hidden; border:3px solid var(--ink); background:#380A06; color:#EFE9DB;
      margin:0 0 0; min-height:440px; display:flex; align-items:center; justify-content:center; }
    .pr-palco .luz{ position:absolute; left:50%; top:-60px; width:720px; height:620px; transform:translateX(-50%);
      background:radial-gradient(ellipse at top, rgba(233,203,133,.36), transparent 62%); pointer-events:none; }
    .pr-palco .chao{ position:absolute; left:0; right:0; bottom:0; height:64px;
      background:linear-gradient(180deg, transparent, rgba(0,0,0,.45)); pointer-events:none; }
    .pr-palco .dentro{ position:relative; text-align:center; padding:62px 28px 54px; z-index:2; max-width:780px; }
    .pr-palco em{ display:block; font-style:normal; font-family:var(--mono); font-size:.62rem; letter-spacing:.32em; text-transform:uppercase; color:#E9CB85; }
    .pr-palco h1{ font-family:var(--didone); font-weight:400; font-size:clamp(2.3rem,6.4vw,4.4rem); line-height:1; margin:16px 0 16px; color:#EFE9DB; text-wrap:balance; }
    .pr-palco p{ margin:0 auto 26px; color:rgba(239,232,218,.86); font-size:clamp(.98rem,1.5vw,1.12rem); line-height:1.6; max-width:38em; }
    .pr-palco .bts{ display:flex; gap:12px; justify-content:center; flex-wrap:wrap; }
    .pr-atende{ margin:22px auto 0 !important; font-family:var(--mono) !important; font-size:.6rem !important; letter-spacing:.14em; text-transform:uppercase; color:rgba(239,232,218,.7) !important; }
    .pr-atende b{ color:#E9CB85; font-weight:600; }
    .pr-cort{ position:absolute; top:0; bottom:0; width:54%; z-index:4;
      background:repeating-linear-gradient(90deg, #4E0F09 0 26px, #3d0c07 26px 52px); box-shadow:0 0 34px rgba(0,0,0,.5); }
    .pr-cort.e{ left:0; transform-origin:left center; animation:prAbre 1.3s .3s cubic-bezier(.7,0,.3,1) forwards; }
    .pr-cort.d{ right:0; transform-origin:right center; animation:prAbre 1.3s .3s cubic-bezier(.7,0,.3,1) forwards; }
    @keyframes prAbre{ to{ transform:scaleX(.04); } }
    @media (prefers-reduced-motion:reduce){ .pr-cort{ display:none; } }
    /* manifesto: três frases grandes, com a barra dourada da casa */
    .pr-mani{ border:3px solid var(--ink); border-top:0; background:var(--paper); padding:40px 36px; margin:0 0 54px;
      display:grid; grid-template-columns:auto 1fr; gap:26px; align-items:start; }
    .pr-mani em{ font-style:normal; font-family:var(--mono); font-size:.58rem; letter-spacing:.28em; text-transform:uppercase;
      color:var(--ink-soft); writing-mode:vertical-rl; transform:rotate(180deg); border-left:3px solid var(--gold); padding-left:10px; }
    /* texto corrido na fonte de leitura: a display (didone) fica só nos títulos curtos,
       em parágrafo ela cansa (observação do Pedro, 16/09/2026) */
    .pr-mani div p{ font-family:var(--sans); font-weight:500; font-size:clamp(1.02rem,1.55vw,1.2rem); line-height:1.65; margin:0 0 14px; max-width:36em; color:var(--ink); }
    .pr-mani div p:last-child{ margin-bottom:0; color:var(--wine); font-weight:700; }
    :root[data-theme="dark"] .pr-mani div p:last-child{ color:#E9CB85; }
    .pr-sec{ margin:0 0 58px; }
    .pr-sec > h2{ font-family:var(--black); font-weight:400; text-transform:uppercase; font-size:1.05rem; letter-spacing:.04em;
      margin:0 0 6px; padding-bottom:10px; border-bottom:var(--b); }
    .pr-sec > .pr-sub{ margin:8px 0 20px; color:var(--ink-soft); font-size:.95rem; max-width:64ch; line-height:1.55; }
    /* serviços */
    .pr-servs{ display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin-top:16px; }
    .pr-serv{ border:var(--b); background:var(--paper); padding:22px 20px 20px; display:flex; flex-direction:column; position:relative;
      transition:transform .18s ease, box-shadow .18s ease; }
    .pr-serv:hover{ transform:translateY(-4px); box-shadow:0 14px 30px rgba(22,16,13,.14); }
    .pr-ico{ display:block; width:44px; height:44px; color:var(--wine); margin-bottom:12px; }
    :root[data-theme="dark"] .pr-ico{ color:#E9CB85; }
    .pr-ico svg{ width:100%; height:100%; }
    /* número em vinho no claro (o dourado sobre creme dava 1,7:1) e dourado no Blackout (12/10/2026) */
    .pr-serv .pr-n{ position:absolute; top:16px; right:18px; font-family:var(--mono); font-size:.75rem; letter-spacing:.2em; color:var(--wine); }
    :root[data-theme="dark"] .pr-serv .pr-n{ color:var(--gold); }
    .pr-serv h3{ font-family:var(--didone); font-weight:400; font-size:1.5rem; line-height:1.1; margin:0 0 10px; }
    .pr-serv .pr-para{ font-weight:700; color:var(--ink); font-size:.9rem; line-height:1.5; margin:0 0 10px; }
    .pr-serv p{ margin:0 0 14px; line-height:1.65; color:var(--ink-soft); font-size:.93rem; }
    .pr-serv .pr-inc{ display:block; font-family:var(--mono); font-size:.56rem; letter-spacing:.2em; text-transform:uppercase; color:var(--ink-soft); margin-top:auto; padding-top:12px; border-top:1px solid var(--line); }
    .pr-serv ul{ margin:6px 0 0; padding:0; list-style:none; }
    .pr-serv li{ font-family:var(--mono); font-size:.6rem; letter-spacing:.1em; text-transform:uppercase; padding:5px 0 5px 16px; position:relative; }
    .pr-serv li::before{ content:'✦'; position:absolute; left:0; color:var(--gold); }
    /* trabalhos: estudos de caso, foto grande, lados alternados */
    .pr-cases{ display:grid; gap:22px; margin-top:6px; }
    .pr-case{ border:var(--b); background:var(--paper); display:grid; grid-template-columns:1.1fr 1fr; overflow:hidden; }
    .pr-case:nth-child(even) .ph{ order:2; border-left:var(--b); border-right:0; }
    .pr-case .ph{ display:block; position:relative; min-height:280px; border-right:var(--b); background:var(--paper-2); }
    .pr-case .ph img, .pr-case .ph svg{ width:100%; height:100%; object-fit:cover; display:block; position:absolute; inset:0; }
    .pr-ex{ position:absolute; left:14px; top:14px; z-index:2; font-style:normal; font-family:var(--mono); font-size:.54rem; letter-spacing:.2em;
      text-transform:uppercase; background:var(--gold); color:var(--wine); padding:6px 10px; border:2px solid var(--wine); }
    .pr-case-txt{ padding:24px 26px 26px; }
    .pr-case .tags{ display:flex; gap:6px; flex-wrap:wrap; align-items:center; margin-bottom:12px; }
    .pr-case h3{ font-family:var(--didone); font-weight:400; font-size:clamp(1.4rem,2.2vw,1.8rem); line-height:1.1; margin:0 0 16px; }
    .pr-bl{ border-top:1px solid var(--line); padding:10px 0; }
    .pr-bl b{ display:block; font-family:var(--mono); font-size:.56rem; letter-spacing:.2em; text-transform:uppercase; color:var(--ink-soft); margin-bottom:4px; }
    .pr-bl p{ margin:0; font-size:.92rem; line-height:1.6; color:var(--ink-soft); }
    .pr-bl.res p{ color:var(--ink); font-weight:700; }
    .pr-ano{ font-family:var(--mono); font-size:.58rem; letter-spacing:.12em; color:var(--ink-soft); margin-left:auto; }
    .pr-mais{ display:inline-block; margin-top:12px; font-family:var(--mono); font-size:.6rem; letter-spacing:.12em; text-transform:uppercase; color:var(--wine); font-weight:700; text-decoration:none; }
    :root[data-theme="dark"] .pr-mais{ color:var(--gold); }
    /* passos */
    .pr-passos{ list-style:none; margin:16px 0 0; padding:0; display:grid; grid-template-columns:repeat(4,1fr); gap:0; border:var(--b); background:var(--paper); }
    .pr-passo{ display:flex; gap:12px; padding:20px 18px; border-right:1px solid var(--line); }
    .pr-passo:last-child{ border-right:0; }
    .pr-num{ flex:0 0 40px; width:40px; height:40px; border-radius:50%; border:2px solid var(--ink); background:var(--gold); color:var(--wine);
      font-family:var(--black); font-size:1.05rem; display:flex; align-items:center; justify-content:center; }
    .pr-passo h3{ font-family:var(--didone); font-weight:400; font-size:1.25rem; margin:6px 0 6px; line-height:1.1; }
    .pr-passo p{ margin:0; font-size:.88rem; line-height:1.55; color:var(--ink-soft); }
    .pr-difs{ display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-top:16px; }
    .pr-dif{ border-left:4px solid var(--gold); padding:4px 0 6px 16px; }
    .pr-dif h3{ font-family:var(--didone); font-weight:400; font-size:1.3rem; margin:0 0 6px; line-height:1.15; }
    .pr-dif p{ margin:0; font-size:.92rem; line-height:1.6; color:var(--ink-soft); }
    .pr-quem{ display:grid; grid-template-columns:1fr 1fr; gap:18px; margin-top:16px; align-items:start; }
    .pr-pessoa{ display:flex; gap:18px; align-items:flex-start; border:var(--b); background:var(--paper); padding:20px; }
    .pr-foto{ flex:0 0 124px; width:124px; height:124px; border:3px solid var(--ink); overflow:hidden; display:flex; align-items:center; justify-content:center; background:var(--wine); }
    .pr-foto img{ width:100%; height:100%; object-fit:cover; object-position:center 25%; display:block; }
    .pr-foto i{ font-style:normal; font-family:var(--didone); font-size:2.4rem; color:var(--gold); }
    .pr-pessoa h3{ font-family:var(--didone); font-weight:400; font-size:1.45rem; margin:0 0 2px; line-height:1.1; }
    .pr-cargo{ display:block; font-family:var(--mono); font-size:.58rem; letter-spacing:.14em; text-transform:uppercase; color:var(--ink-soft); margin-bottom:10px; }
    .pr-pessoa p{ margin:0 0 10px; font-size:.9rem; line-height:1.6; color:var(--ink-soft); }
    .pr-pessoa .pr-cobre{ font-size:.82rem; margin:0; padding-top:8px; border-top:1px solid var(--line); }
    .pr-pessoa .pr-cobre b{ color:var(--ink); }
    .pr-depos{ display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:16px; margin-top:16px; }
    .pr-depo{ margin:0; border:var(--b); padding:20px; background:var(--paper); }
    .pr-depo p{ font-family:var(--sans); font-size:1rem; line-height:1.6; margin:0 0 14px; }
    .pr-depo footer{ font-family:var(--mono); font-size:.6rem; letter-spacing:.12em; text-transform:uppercase; color:var(--ink-soft); }
    .pr-depo footer b{ display:block; color:var(--ink); }
    .pr-faqs{ margin-top:12px; border-top:1px solid var(--line); }
    .pr-faq{ border-bottom:1px solid var(--line); }
    .pr-faq summary{ cursor:pointer; list-style:none; padding:16px 34px 16px 0; position:relative; font-weight:700; font-size:1rem; }
    .pr-faq summary::-webkit-details-marker{ display:none; }
    .pr-faq summary::after{ content:'+'; position:absolute; right:4px; top:12px; font-family:var(--didone); font-size:1.5rem; color:var(--gold); }
    .pr-faq[open] summary::after{ content:'−'; }
    .pr-faq p{ margin:0 0 18px; line-height:1.65; color:var(--ink-soft); max-width:70ch; }
    .pr-transp{ border-left:4px solid var(--gold); padding:4px 0 4px 18px; margin:0 0 54px; max-width:60ch; }
    .pr-transp b{ display:block; font-family:var(--mono); font-size:.58rem; letter-spacing:.2em; text-transform:uppercase; color:var(--ink-soft); margin-bottom:6px; }
    .pr-transp p{ margin:0; line-height:1.65; color:var(--ink-soft); }
    .pr-cta{ border:3px solid var(--ink); background:#380A06; color:#EFE9DB; padding:46px 28px; text-align:center; margin:0 0 30px; position:relative; overflow:hidden; }
    .pr-cta .luz{ position:absolute; left:50%; top:-80px; width:560px; height:420px; transform:translateX(-50%); background:radial-gradient(ellipse at top, rgba(233,203,133,.26), transparent 62%); pointer-events:none; }
    .pr-cta > *{ position:relative; }
    .pr-cta em{ display:block; font-style:normal; font-family:var(--mono); font-size:.6rem; letter-spacing:.3em; text-transform:uppercase; color:#E9CB85; }
    .pr-cta h2{ font-family:var(--didone); font-weight:400; font-size:clamp(1.9rem,4.4vw,2.8rem); line-height:1.05; margin:10px 0 8px; color:#EFE9DB; }
    .pr-cta p{ margin:0 auto 24px; color:rgba(239,232,218,.85); max-width:40em; }
    .pr-cta .bts{ display:flex; gap:12px; justify-content:center; flex-wrap:wrap; }
    .pr-bt{ display:inline-block; border:2px solid #E9CB85; background:#E9CB85; color:#380A06; text-decoration:none;
      font-family:var(--mono); font-weight:700; font-size:.75rem; letter-spacing:.16em; text-transform:uppercase; padding:14px 22px; transition:background .15s, color .15s, transform .15s; }
    .pr-bt.alt{ background:transparent; color:#E9CB85; text-transform:none; letter-spacing:.04em; }
    .pr-bt:hover{ background:#EFE9DB; border-color:#EFE9DB; color:#380A06; transform:translateY(-2px); }
    /* o botão flutuante de WhatsApp: aparece depois de uma tela de rolagem */
    .pr-zap{ position:fixed; right:18px; bottom:22px; z-index:70; width:56px; height:56px; border-radius:50%; background:var(--gold); color:var(--wine);
      border:3px solid var(--ink); display:flex; align-items:center; justify-content:center; box-shadow:0 8px 24px rgba(0,0,0,.28);
      opacity:0; pointer-events:none; transform:translateY(10px); transition:opacity .25s, transform .25s; }
    .pr-zap.on{ opacity:1; pointer-events:auto; transform:none; }
    .pr-zap svg{ width:30px; height:30px; }
    body.tem-zap #volta-topo{ right:86px; }
    @media (max-width:820px){
      .pr-servs, .pr-quem, .pr-difs{ grid-template-columns:1fr; }
      .pr-case{ grid-template-columns:1fr; }
      .pr-case .ph, .pr-case:nth-child(even) .ph{ order:0; border-right:0; border-left:0; border-bottom:var(--b); min-height:0; aspect-ratio:16/9; }
      .pr-passos{ grid-template-columns:1fr 1fr; }
      .pr-passo:nth-child(2){ border-right:0; } .pr-passo:nth-child(-n+2){ border-bottom:1px solid var(--line); }
      .pr-mani{ grid-template-columns:1fr; padding:28px 22px; gap:14px; }
      .pr-mani em{ writing-mode:horizontal-tb; transform:none; border-left:0; border-bottom:2px solid var(--gold); padding:0 0 6px; }
    }
    @media (max-width:600px){
      .pr{ padding-top:14px; }
      .pr-palco{ min-height:0; }
      .pr-palco .dentro{ padding:42px 18px 34px; }
      .pr-mani{ margin-bottom:36px; }
      .pr-sec{ margin-bottom:40px; }
      .pr-passos{ grid-template-columns:1fr; }
      .pr-passo{ border-right:0; border-bottom:1px solid var(--line); }
      .pr-passo:last-child{ border-bottom:0; }
      .pr-case-txt{ padding:18px 16px 20px; }
      .pr-pessoa{ gap:14px; padding:14px; flex-direction:column; }
      .pr-foto{ flex-basis:96px; width:96px; height:96px; }
      .pr-cta{ padding:32px 18px; }
      .pr-bt{ width:100%; text-align:center; box-sizing:border-box; }
      .pr-zap{ right:14px; bottom:16px; width:52px; height:52px; }
    }
  </style>
"""
    script = """
  <script>
  (function(){
    var els = document.querySelectorAll('.pr-rv');
    if(!('IntersectionObserver' in window)){ els.forEach(function(e){ e.classList.add('in'); }); }
    else {
      var io = new IntersectionObserver(function(ents){
        ents.forEach(function(en){ if(en.isIntersecting){ en.target.classList.add('in'); io.unobserve(en.target); } });
      }, { rootMargin:'0px 0px -8% 0px', threshold:.08 });
      els.forEach(function(e){ io.observe(e); });
    }
    var z = document.querySelector('.pr-zap');
    if(z){
      document.body.classList.add('tem-zap');
      var mostra = function(){ z.classList.toggle('on', window.scrollY > 520); };
      window.addEventListener('scroll', mostra, { passive:true }); mostra();
    }
  })();
  </script>
"""
    return f"""
<main id="conteudo" class="wrap pr">{estilo}
  {letreiro}
  <section class="pr-palco" aria-label="Estúdio FOYER">
    <div class="luz"></div><div class="chao"></div>
    <div class="pr-cort e"></div><div class="pr-cort d"></div>
    <div class="dentro">
      <em>{safe(hero.get('kicker', 'Estúdio FOYER'))}</em>
      <h1>{safe(hero.get('titulo', d.get('nome', 'Produções do FOYER')))}</h1>
      <p>{safe(hero.get('texto', d.get('chamada', '')))}</p>
      <div class="bts">{hero_btn}</div>
      {atende}
    </div>
  </section>
  <section class="pr-mani" aria-label="Manifesto"><em>Manifesto</em><div>{manifesto}</div></section>
  <section class="pr-sec" id="servicos">
    <h2>O que fazemos</h2>
    <p class="pr-sub">Três serviços que podem ser contratados juntos ou separados, sempre sob medida para o porte da temporada.</p>
    <div class="pr-servs">{servicos}</div>
  </section>
  {cases}
  <section class="pr-sec">
    <h2>Como funciona</h2>
    <ol class="pr-passos">{passos}</ol>
  </section>
  <section class="pr-sec">
    <h2>Por que o FOYER</h2>
    <div class="pr-difs">{difs}</div>
  </section>
  <section class="pr-sec">
    <h2>Quem faz</h2>
    <div class="pr-quem">{quem}</div>
  </section>
  {depo}
  <section class="pr-sec">
    <h2>Perguntas frequentes</h2>
    <div class="pr-faqs">{faq}</div>
  </section>
  <aside class="pr-transp"><b>Redação e estúdio</b><p>{safe(d.get('transparencia', ''))}</p></aside>
  <section class="pr-cta" id="contato">
    <div class="luz"></div>
    <em>Vamos conversar</em>
    <h2>Conte da sua peça</h2>
    <p>Mande o projeto, a data de estreia e o que precisa. A resposta vem de quem vai trabalhar com você.</p>
    <div class="bts">{contato_btns}</div>
  </section>
  {flutua}
</main>{script}
"""

_pr_body = producoes_body()
if _pr_body:
    page('producoes.html', 'Produções do FOYER: produção, assessoria de imprensa e redes sociais para espetáculos',
         'O estúdio do FOYER faz produção, assessoria de imprensa e redes sociais para espetáculos, com a experiência de quem cobre teatro todos os dias.',
         'producoes.html', _pr_body)

page('privacidade.html', 'Política de Privacidade — FOYER', 'Política de privacidade e cookies do FOYER.', 'privacidade.html', privacidade_body)

# ---------------------------------------------------------------- TERMOS DE USO
# A página que faltava para o lançamento (31/07/2026). Ela não inventa regra
# nova: junta num lugar só o que a casa já pratica e já diz espalhado pelo
# site (direito de imagem das fotos, correção de erro, publicidade rotulada,
# uso do acervo por terceiros). Escrita para ser LIDA, não para se defender.
termos_body = band('Institucional', 'Termos de Uso',
    'O que você pode esperar do FOYER, e o que a casa espera de quem lê. Última atualização: 31 de julho de 2026') + '''
<main id="conteudo" class="wrap">
  <div class="legal">
    <h2>Quem é o FOYER</h2>
    <p>O FOYER (foyer.digital) é um portal brasileiro de jornalismo cultural dedicado ao teatro, à música e às
    artes, publicado por Pedro Amaral Martin &amp; Cia Ltda (nome fantasia Foyer Estúdio e Comunicação),
    CNPJ 31.153.535/0001-26. Ao usar o site você concorda com estes termos.
    Se não concordar com algum deles, o caminho honesto é não usar.</p>

    <h2>O conteúdo é nosso, e a leitura é sua</h2>
    <p>Os textos, as fotos próprias, os vídeos, as ilustrações, a Enciclopédia do Teatro Musical Brasileiro e as
    edições da Revista do Foyer pertencem ao FOYER ou a quem nos licenciou o uso. Você pode ler, imprimir para
    uso pessoal, citar trechos curtos com <b>crédito e link</b>, e compartilhar os endereços à vontade.</p>
    <p>Não pode: republicar a matéria inteira em outro site ou rede, usar nosso conteúdo para treinar sistemas
    comerciais sem acordo, nem apresentar nosso material como se fosse seu. Quem quiser reproduzir algo maior,
    escreva para <a href="mailto:programafoyer@gmail.com">programafoyer@gmail.com</a>: costuma dar certo.</p>

    <h2>As fotos têm dono</h2>
    <p>As imagens de espetáculos são de divulgação das produções ou de bancos com licença livre, sempre com o
    crédito ao lado. O direito de uso é da produção ou do fotógrafo, não nosso: o crédito no site <b>não</b>
    autoriza você a reutilizar a foto. Se você é o autor de uma imagem e ela está aqui sem a devida autorização,
    escreva para nós que retiramos ou corrigimos o crédito no mesmo dia.</p>

    <h2>Quando a gente erra</h2>
    <p>Jornal erra. O que o FOYER promete é o que fazemos com o erro: matéria corrigida ganha uma
    <b>nota de correção visível no próprio texto</b>, dizendo o que estava errado e quando foi corrigido. Não
    apagamos o rastro e não corrigimos em silêncio. Viu um erro? Escreva.</p>

    <h2>Publicidade sempre com nome</h2>
    <p>Todo anúncio no site e na revista é <b>rotulado como Publicidade</b> e nunca se disfarça de matéria. Nenhum
    anunciante escolhe, aprova ou vê pauta antes de publicada, e ninguém compra o que a crítica vai dizer. As
    condições de quem contrata estão nas <a href="regras-publicidade.html">Regras de Publicidade</a>.</p>

    <h2>Seus dados</h2>
    <p>O cadastro da revista pede o que é preciso para entregá-la, e nada além. O que fazemos com isso está na
    <a href="privacidade.html">Política de Privacidade</a>, que faz parte destes termos. Você pode sair da lista
    a qualquer momento pelo link no rodapé de cada edição.</p>

    <h2>A revista e o acervo</h2>
    <p>Assinar é de graça. O assinante lê a edição na quinta às 7h; ela abre para todo mundo na sexta e fica no
    acervo. Podemos mudar dia, formato ou frequência avisando na própria revista, e não cobramos nada para
    ler.</p>

    <h2>O que o site não é</h2>
    <p>Informações de agenda, preço, horário e local são publicadas conforme divulgadas pelas produções e
    <b>mudam sem aviso</b>. Confirme sempre na bilheteria antes de sair de casa. Também não somos responsáveis
    pelo conteúdo de sites de terceiros para os quais apontamos.</p>

    <h2>Área restrita</h2>
    <p>A Coxia é a área interna da redação. O acesso é pessoal, individual e registrado. Entrar sem autorização,
    ou emprestar o acesso, é violação destes termos.</p>

    <h2>Mudanças e conversa</h2>
    <p>Estes termos podem mudar, e a data de atualização no alto da página sempre dirá quando. Aplica-se a lei
    brasileira, e o foro é o da comarca de São Paulo. Antes disso, porém, existe o caminho mais curto: escreva
    para <a href="mailto:programafoyer@gmail.com">programafoyer@gmail.com</a> que a gente resolve conversando.</p>
  </div>
</main>
'''
page('termos.html', 'Termos de Uso — FOYER',
     'Os termos de uso do FOYER: direitos do conteúdo, uso das fotos, correções, publicidade e dados.',
     'termos.html', termos_body)


# ---- mídia kit: a página comercial da revista, com o retrato agregado do leitor
# ATENÇÃO AO r'''. Este bloco tem expressões regulares com retrovisor (\1),
# que é como se confere CPF de dígito repetido. Sem o r, o Python lê \1
# como escape octal e grava um byte de controle no lugar: a regra passa a
# não casar nada e 111.111.111-11 vira CPF válido no formulário de
# publicidade. Aconteceu, e só apareceu quando alguém tentou.
anuncie_body = band('Comercial', 'Anuncie no FOYER', 'No site todos os dias, na revista toda quinta. Veja como o seu anúncio fica antes de fechar — e feche direto no WhatsApp') + r'''
<main id="conteudo" class="wrap">
  <style>
    .az-palco{ position:relative; overflow:hidden; border:3px solid var(--ink); background:#380A06;
      color:var(--paper); margin:26px 0; min-height:240px; display:flex; align-items:center; justify-content:center; }
    .az-palco .luz{ position:absolute; left:50%; top:-40px; width:520px; height:460px; transform:translateX(-50%);
      background:radial-gradient(ellipse at top, rgba(233,203,133,.32), transparent 62%); pointer-events:none; }
    .az-palco .dentro{ position:relative; text-align:center; padding:44px 24px; z-index:2; }
    .az-palco .dentro em{ display:block; font-style:normal; font-family:var(--mono); font-size:.6rem;
      letter-spacing:.3em; text-transform:uppercase; color:var(--gold); }
    .az-palco .dentro h2{ font-family:var(--didone); font-weight:400; font-size:clamp(1.9rem,5vw,2.9rem);
      /* O fundo desta caixa é vinho FIXO (#380A06), não segue o tema. Usar
         var(--paper) aqui fazia o título virar preto sobre vinho no
         Blackout: 1,07 de contraste, invisível. Cor clara fixa, como o
         fundo. */
      line-height:1.05; margin:10px 0 8px; color:#EFE9DB; }
    .az-palco .dentro p{ margin:0; color:rgba(239,232,218,.85); font-size:.95rem; }
    .az-cort{ position:absolute; top:0; bottom:0; width:54%; z-index:4;
      background:repeating-linear-gradient(90deg, #4E0F09 0 26px, #3d0c07 26px 52px);
      box-shadow:0 0 34px rgba(0,0,0,.5); }
    .az-cort.e{ left:0; transform-origin:left center; animation:azAbre 1.2s .35s cubic-bezier(.7,0,.3,1) forwards; }
    .az-cort.d{ right:0; transform-origin:right center; animation:azAbre 1.2s .35s cubic-bezier(.7,0,.3,1) forwards; }
    @keyframes azAbre{ to{ transform:scaleX(.04); } }

    .az-wiz{ border:3px solid var(--ink); background:var(--paper); margin:26px 0 10px; }
    .az-topo{ display:flex; align-items:center; gap:8px; padding:14px 18px; border-bottom:2px solid var(--ink); flex-wrap:wrap; }
    .az-topo b{ font-family:var(--didone); font-weight:400; font-size:1.3rem; }
    .az-pts{ margin-left:auto; display:flex; gap:6px; align-items:center; }
    .az-pts i{ width:10px; height:10px; border:2px solid var(--ink); background:transparent; }
    .az-pts i.on{ background:var(--gold); }
    .az-pts small{ font-family:var(--mono); font-size:.56rem; letter-spacing:.1em; color:var(--ink-soft); margin-left:6px; }
    .az-corpo{ padding:18px; }
    .az-passo{ display:none; }
    .az-passo.on{ display:block; animation:azSobe .35s ease; }
    @keyframes azSobe{ from{ opacity:0; transform:translateY(10px);} to{ opacity:1; transform:none; } }
    .az-passo.on > *{ animation:azFilho .45s ease backwards; }
    .az-passo.on > *:nth-child(1){ animation-delay:.03s; } .az-passo.on > *:nth-child(2){ animation-delay:.09s; }
    .az-passo.on > *:nth-child(3){ animation-delay:.15s; } .az-passo.on > *:nth-child(4){ animation-delay:.21s; }
    .az-passo.on > *:nth-child(5){ animation-delay:.27s; } .az-passo.on > *:nth-child(6){ animation-delay:.33s; }
    .az-passo.on > *:nth-child(n+7){ animation-delay:.39s; }
    @keyframes azFilho{ from{ opacity:0; transform:translateY(8px);} to{ opacity:1; transform:none; } }
    @keyframes azCarimbo{ 0%{ transform:scale(1);} 35%{ transform:scale(.96);} 70%{ transform:scale(1.03);} 100%{ transform:none; } }
    .az-fcard.on, .az-op.on, #az-pf.on, #az-pj.on{ animation:azCarimbo .3s ease; }
    .az-pts i.novo{ animation:azPonto .4s ease; }
    @keyframes azPonto{ 0%{ transform:scale(.3);} 55%{ transform:scale(1.45);} 100%{ transform:none; } }
    [data-arte] img{ animation:azEntraArte .5s ease; }
    @keyframes azEntraArte{ from{ opacity:0; transform:scale(1.05);} to{ opacity:1; transform:none; } }
    #az-arte-ok{ animation:azCarimbo .4s ease; }
    #az-bloco-pf, #az-bloco-pj, #az-bloco-end{ animation:azSobe .35s ease; }
    .az-sacola.brilha{ animation:azBrilha .7s ease; }
    @keyframes azBrilha{ 0%{ background:rgba(206,178,106,.45);} 100%{ background:transparent; } }
    .az-rev > div{ animation:azFilho .4s ease backwards; }
    .az-rev > div:nth-child(1){ animation-delay:.03s; } .az-rev > div:nth-child(2){ animation-delay:.09s; }
    .az-rev > div:nth-child(3){ animation-delay:.15s; } .az-rev > div:nth-child(4){ animation-delay:.21s; }
    .az-rev > div:nth-child(5){ animation-delay:.27s; } .az-rev > div:nth-child(6){ animation-delay:.33s; }
    .az-rev > div:nth-child(n+7){ animation-delay:.39s; }
    .az-aceite.ok{ animation:azCarimbo .35s ease; border-color:var(--gold); }
    .az-aceite.ok::after{ content:'\2726'; color:var(--wine); margin-left:auto; align-self:center;
      animation:azPonto .5s ease; }

    .az-passo h4{ font-family:var(--didone); font-weight:400; font-size:1.3rem; margin:0 0 4px; }
    .az-passo .sub{ font-size:.86rem; color:var(--ink-soft); margin:0 0 14px; }

    /* passo 1: site e revista separados, cada formato desenhado e animado */
    .az-canal{ display:flex; align-items:baseline; gap:10px; margin:18px 0 10px; padding-bottom:6px;
      border-bottom:3px solid var(--wine); }
    .az-canal.rev{ border-bottom-color:var(--gold); margin-top:26px; }
    .az-canal b{ font-family:var(--didone); font-weight:400; font-size:1.3rem; }
    .az-canal span{ font-family:var(--mono); font-size:.56rem; letter-spacing:.1em; text-transform:uppercase; color:var(--ink-soft); }
    .az-fgrid{ display:grid; gap:12px; }
    .az-fgrid.tres{ grid-template-columns:repeat(3,1fr); }
    .az-fgrid.dois{ grid-template-columns:repeat(2,1fr); }
    @media (max-width:760px){ .az-fgrid.tres, .az-fgrid.dois{ grid-template-columns:1fr; } }
    .az-fcard{ border:2px solid var(--ink); background:transparent; text-align:left; cursor:pointer;
      padding:12px 14px; font:inherit; color:inherit; transition:transform .15s ease, box-shadow .15s ease; }
    .az-fcard:hover{ transform:translateY(-3px); box-shadow:0 8px 22px rgba(35,8,5,.16); }
    .az-fcard.on{ background:var(--wine); color:var(--paper); border-color:var(--wine); }
    .az-fcard.on .fc-r{ color:rgba(239,232,218,.85); }
    .az-fcard b{ font-family:var(--didone); font-weight:400; font-size:1.1rem; display:block; margin-top:10px; }
    .az-fcard .fc-r{ font-size:.8rem; line-height:1.45; display:block; margin-top:4px; color:var(--ink-soft); }
    /* o desenho: site em janelinha, revista em página */
    .mini{ position:relative; display:block; height:120px; border:2px solid var(--ink); overflow:hidden; }
    .mini.msite{ background:#F6F1E6; }
    .mini .nv{ display:block; height:20px; background:var(--wine); }
    .mini .ln{ display:block; height:6px; background:#e0d7c0; margin:9px 12px 0; }
    .mini .ln.c{ width:55%; }
    .mini .selo{ position:absolute; display:flex; align-items:center; justify-content:center;
      background:var(--gold); color:var(--wine); font-family:var(--mono); font-size:.44rem; font-weight:700;
      letter-spacing:.1em; text-align:center; line-height:1.5; padding:4px; }
    .mini.mrev{ background:rgba(78,15,9,.06); display:flex; align-items:center; justify-content:center; }
    .mini .pgm{ position:relative; display:block; width:80px; height:104px; border:2px solid var(--ink);
      background:#F6F1E6; overflow:hidden; }
    .mini .pgm .ln{ margin:8px 8px 0; height:5px; }
    .mini .pgm .tt{ display:block; height:9px; background:#cfc4a6; margin:8px 8px 0; width:70%; }
    .mini .pgm .fol{ position:absolute; left:0; right:0; bottom:0; height:10px; border-top:1px solid var(--ink); }
    /* As animações: cada formato se apresenta sozinho, em loop.
       Cada gesto imita o que o formato FAZ na página — a cortina abre, o
       entreato entra pela lateral no meio do texto, o cartaz é pregado na
       parede, a página vira, a meia sobe do pé. E nenhum deles congela no
       meio do caminho: depois de entrar, o selo continua respirando, para a
       fileira nunca parecer uma foto. (Refeito em 31/07/2026: antes o
       movimento durava 1,2s de cada 5s e o resto era pura imobilidade.) */
    .mini-cortina .selo{ inset:26% 20%; box-shadow:0 8px 18px rgba(0,0,0,.35);
      animation:miPulso 5s ease-in-out infinite; }
    @keyframes miPulso{
      0%,4%{ opacity:0; transform:scale(.55); }
      13%{ opacity:1; transform:scale(1.06); }
      18%{ transform:scale(1); }
      50%{ transform:scale(1.035); }
      82%{ opacity:1; transform:scale(1); }
      93%,100%{ opacity:0; transform:scale(.55); } }
    .mini-entreato .selo{ left:12px; right:12px; top:46px; height:30px;
      animation:miDesliza 5s ease-in-out infinite; }
    @keyframes miDesliza{
      0%,4%{ opacity:0; transform:translateX(-26px); }
      14%{ opacity:1; transform:translateX(6px); }
      20%{ transform:translateX(0); }
      50%{ transform:translateX(5px); }
      80%{ transform:translateX(0); opacity:1; }
      93%,100%{ opacity:0; transform:translateX(26px); } }
    /* o cartaz é PREGADO na parede: sobe de baixo, torto, e assenta */
    .mini-cartaz .selo{ left:50%; top:50%; width:64px; height:64px;
      transform:translate(-50%,-50%); transform-origin:50% 0;
      animation:miCartaz 5s ease-in-out infinite; }
    @keyframes miCartaz{
      0%,4%{ opacity:0; transform:translate(-50%,20px) rotate(-9deg) scale(.86); }
      15%{ opacity:1; transform:translate(-50%,-58%) rotate(4deg) scale(1.04); }
      24%{ transform:translate(-50%,-50%) rotate(-2deg) scale(1); }
      34%{ transform:translate(-50%,-50%) rotate(0deg); }
      60%{ transform:translate(-50%,-52%) rotate(1.5deg); }
      82%{ opacity:1; transform:translate(-50%,-50%) rotate(0deg); }
      93%,100%{ opacity:0; transform:translate(-50%,18px) rotate(7deg) scale(.86); } }
    @keyframes miSobe{
      0%,4%{ transform:translateY(115%); }
      14%{ transform:translateY(-8%); }
      20%{ transform:translateY(0); }
      44%{ transform:translateY(-13%); }
      64%{ transform:translateY(-3%); }
      82%{ transform:translateY(0); }
      93%,100%{ transform:translateY(115%); } }
    .mini-inteira .selo{ inset:0 0 10px 0; flex-direction:column;
      animation:miVira 5s ease-in-out infinite; transform-origin:left center; }
    @keyframes miVira{
      0%,4%{ opacity:0; transform:rotateY(78deg); }
      16%{ opacity:1; transform:rotateY(-6deg); }
      26%{ transform:rotateY(0deg); }
      44%{ transform:rotateY(11deg); }
      64%{ transform:rotateY(-4deg); }
      82%{ opacity:1; transform:rotateY(0deg); }
      93%,100%{ opacity:0; transform:rotateY(78deg); } }
    .mini-meia .selo{ left:0; right:0; bottom:10px; height:44%;
      animation:miSobe 5s ease-in-out infinite; }
    /* entradas defasadas: sempre há um formato se apresentando */
    .az-fgrid .az-fcard:nth-child(2) .selo{ animation-delay:.7s; }
    .az-fgrid .az-fcard:nth-child(3) .selo{ animation-delay:1.4s; }
    .az-fgrid.dois .az-fcard:nth-child(1) .selo{ animation-delay:.35s; }
    .az-fgrid.dois .az-fcard:nth-child(2) .selo{ animation-delay:1.05s; }
    /* ESTA PÁGINA ANIMA PARA TODO MUNDO (ordem do Pedro, 31/07/2026).
       O anuncie.html é a vitrine comercial da casa: é aqui que o produtor
       decide se o FOYER parece um veículo vivo ou um panfleto. O Pedro pediu
       a cortina de volta e, depois, os cartões — então a regra passa a ser
       uma só, e não um remendo: nesta página nada é desligado por causa da
       preferência de movimento reduzido. O RESTO DO SITE continua obedecendo
       (matéria, capa, revista, cadastro), porque lá o leitor está lendo, e
       ali a preferência dele manda. */
    .az-como{ border-left:4px solid var(--gold); background:rgba(206,178,106,.1); padding:12px 16px; margin-top:14px; display:none; }
    .az-como.on{ display:block; animation:azSobe .3s ease; }
    .az-como h5{ font-family:var(--mono); font-size:.58rem; font-weight:700; letter-spacing:.18em;
      text-transform:uppercase; color:var(--wine); margin:0 0 6px; }
    .az-como p{ margin:0 0 8px; font-size:.88rem; line-height:1.6; }
    .az-como ul{ margin:0; padding-left:16px; font-size:.8rem; color:var(--ink-soft); }
    .az-como li{ margin:3px 0; }
    .az-vaga{ display:none; }
    .az-vaga.on{ display:block; margin-top:10px; padding:8px 10px; border:1.5px solid var(--ink);
      background:var(--paper); font-size:.8rem; line-height:1.5; }
    .az-vaga.urge{ border-color:var(--wine); }
    .az-campo{ margin:0 0 12px; }
    .az-campo label{ display:block; font-family:var(--mono); font-size:.58rem; font-weight:700;
      letter-spacing:.14em; text-transform:uppercase; color:var(--ink-soft); margin-bottom:5px; }
    .az-campo input, .az-campo textarea{ width:100%; box-sizing:border-box; border:2px solid var(--ink);
      background:var(--paper); color:var(--ink); font:inherit; padding:10px 12px; }
    .az-campo small{ display:block; font-size:.74rem; color:var(--ink-soft); margin-top:4px; }
    .az-grid2{ display:grid; grid-template-columns:1fr 1fr; gap:0 12px; }
    @media (max-width:600px){ .az-grid2{ grid-template-columns:1fr; } }
    .az-aceite{ display:flex; gap:10px; align-items:flex-start; border:2px solid var(--wine);
      padding:12px 14px; margin:14px 0 0; font-size:.85rem; line-height:1.5; }
    .az-aceite input{ width:18px; height:18px; margin-top:2px; accent-color:#4E0F09; }
    .az-leia{ margin:8px 0 0; font-size:.82rem; }
    .az-leia a{ color:var(--wine); }
    .az-orca{ border:2px solid var(--wine); background:rgba(206,178,106,.1); padding:12px 16px; margin-top:6px; }
    .az-orca em{ display:block; font-style:normal; font-family:var(--mono); font-size:.56rem; font-weight:700;
      letter-spacing:.2em; text-transform:uppercase; color:var(--wine); margin-bottom:6px; }
    .az-orca .parcelas{ font-size:.8rem; color:var(--ink-soft); }
    .az-orca .total{ font-family:var(--didone); font-size:1.6rem; margin-top:4px; }
    .az-orca .nota-v{ font-size:.72rem; color:var(--ink-soft); margin-top:4px; }
    .az-ops{ display:flex; flex-wrap:wrap; gap:10px; }
    .az-op{ border:2px solid var(--ink); background:transparent; cursor:pointer; padding:10px 14px;
      font:inherit; font-size:.88rem; font-weight:600; color:inherit; }
    .az-op.on{ background:var(--wine); color:var(--gold); border-color:var(--wine); }

    /* passo 2: o provador — a arte aplicada de verdade */
    .az-prova{ display:grid; grid-template-columns:280px 1fr; gap:18px; align-items:start; }
    @media (max-width:760px){ .az-prova{ grid-template-columns:1fr; } }
    .az-envio{ border:2px dashed var(--wine); padding:14px; text-align:center; }
    .az-envio input{ display:none; }
    .az-envio .bt-arte{ display:inline-block; border:2px solid var(--wine); background:var(--wine); color:var(--gold);
      cursor:pointer; padding:11px 16px; font-family:var(--mono); font-weight:700; font-size:.6rem;
      letter-spacing:.12em; text-transform:uppercase; }
    .az-envio p{ font-size:.76rem; color:var(--ink-soft); margin:10px 0 0; line-height:1.5; }
    .az-envio .ok{ display:none; margin-top:8px; font-family:var(--mono); font-size:.6rem; color:#2c5a2e; font-weight:700; }
    .pv-caixa{ display:flex; justify-content:center; }
    .pv-rot{ text-align:center; font-family:var(--mono); font-size:.56rem; letter-spacing:.18em;
      text-transform:uppercase; color:var(--ink-soft); margin:8px 0 0; }
    /* o site em miniatura */
    .pv-site{ position:relative; width:100%; max-width:430px; aspect-ratio:4/5; border:3px solid var(--ink);
      background:var(--paper); overflow:hidden; }
    .pv-site .nav{ height:34px; background:var(--wine); display:flex; align-items:center; padding:0 12px;
      color:var(--gold); font-family:var(--didone); font-size:.95rem; }
    .pv-site .tit{ margin:14px 12px 8px; height:16px; width:70%; background:#d8cdb4; }
    .pv-site .ln{ margin:7px 12px; height:7px; background:#e4dcc6; }
    .pv-site .ln.c{ width:55%; }
    .pv-ent{ margin:12px; border:2px solid var(--ink); padding:8px; display:none; }
    .pv-ent em{ display:block; font-style:normal; font-family:var(--mono); font-size:.44rem; font-weight:700;
      letter-spacing:.2em; text-transform:uppercase; color:var(--ink-soft); margin-bottom:6px; }
    .pv-ent .arte{ aspect-ratio:16/9; }
    .pv-cortina{ position:absolute; inset:0; background:rgba(20,6,3,.72); display:none;
      align-items:center; justify-content:center; padding:16px; }
    .pv-cortina .cx{ background:var(--paper); border:3px solid var(--ink); width:78%; padding:8px;
      box-shadow:0 14px 40px rgba(0,0,0,.5); position:relative; }
    .pv-cortina .cx::after{ content:'✕'; position:absolute; top:-12px; right:-12px; width:26px; height:26px;
      background:var(--gold); color:var(--wine); border:2px solid var(--ink); display:flex; align-items:center;
      justify-content:center; font-weight:700; font-size:.8rem; }
    .pv-cortina em{ display:block; font-style:normal; font-family:var(--mono); font-size:.44rem; font-weight:700;
      letter-spacing:.2em; text-transform:uppercase; color:var(--ink-soft); margin:2px 0 6px; }
    .pv-cortina .arte{ aspect-ratio:4/5; }
    .pv-cartaz{ margin:12px; border:2px solid var(--ink); padding:8px; display:none; }
    .pv-cartaz em{ display:block; font-style:normal; font-family:var(--mono); font-size:.44rem; font-weight:700;
      letter-spacing:.2em; text-transform:uppercase; color:var(--ink-soft); margin-bottom:6px; }
    .pv-cartaz .arte{ aspect-ratio:1/1; max-width:150px; margin:0 auto; }
    /* a página da revista em miniatura */
    .pv-pg{ position:relative; width:300px; aspect-ratio:720/972; border:3px solid var(--ink);
      background:#F6F1E6; overflow:hidden; display:none; flex-direction:column; }
    .pv-pg .selo{ position:absolute; top:0; left:0; z-index:3; background:var(--gold); color:var(--wine);
      font-family:var(--mono); font-size:.44rem; font-weight:700; letter-spacing:.16em; text-transform:uppercase;
      padding:4px 8px; }
    .pv-pg .arte-cheia{ flex:1; }
    .pv-pg .folio{ height:26px; border-top:2px solid var(--ink); display:flex; align-items:center;
      justify-content:space-between; padding:0 10px; font-family:var(--mono); font-size:.4rem;
      letter-spacing:.12em; text-transform:uppercase; color:var(--ink-soft); }
    .pv-pg .txts{ padding:12px 12px 6px; }
    .pv-pg .txts .tit{ height:13px; width:80%; background:#d8cdb4; margin-bottom:8px; }
    .pv-pg .txts .ln{ height:6px; background:#e4dcc6; margin:5px 0; }
    .pv-pg .txts .ln.c{ width:60%; }
    .pv-meia{ margin:8px 12px 10px; border:2px solid var(--ink); padding:6px; margin-top:auto; }
    .pv-meia em{ display:block; font-style:normal; font-family:var(--mono); font-size:.42rem; font-weight:700;
      letter-spacing:.18em; text-transform:uppercase; color:var(--ink-soft); margin-bottom:5px; }
    .pv-meia .arte{ aspect-ratio:16/9; }
    /* a arte (ou o convite a ela) */
    .arte{ position:relative; background:#4E0F09; display:flex; align-items:center; justify-content:center; overflow:hidden; }
    .arte img{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
    .arte .ph{ color:var(--gold); font-family:var(--mono); font-size:.5rem; font-weight:700;
      letter-spacing:.18em; text-transform:uppercase; text-align:center; border:2px dashed var(--gold);
      padding:10px 12px; opacity:.85; }

    .az-rev{ border:2px dashed var(--wine); padding:12px 14px; margin-bottom:12px; }
    .az-rev div{ display:flex; gap:10px; padding:3px 0; font-size:.86rem; align-items:flex-start; }
    .az-rev em{ font-style:normal; font-family:var(--mono); font-size:.56rem; letter-spacing:.12em;
      text-transform:uppercase; color:var(--ink-soft); min-width:110px; padding-top:3px; }
    .az-rev img{ max-width:130px; max-height:100px; border:2px solid var(--ink); }
    .az-nav{ display:flex; gap:10px; padding:0 18px 18px; }
    .az-volta{ border:2px solid var(--ink); background:transparent; cursor:pointer; padding:12px 16px;
      font-family:var(--mono); font-weight:700; font-size:.75rem; letter-spacing:.12em; text-transform:uppercase; }
    .az-vai{ margin-left:auto; border:2px solid var(--wine); background:var(--wine); color:var(--gold);
      cursor:pointer; padding:12px 20px; font-family:var(--mono); font-weight:700; font-size:.75rem;
      letter-spacing:.12em; text-transform:uppercase; }
    .az-vai{ transition:transform .18s ease, background .18s ease, color .18s ease; }
    .az-vai:hover{ background:var(--gold); color:var(--wine); transform:translateY(-2px); }
    .az-vai:active{ transform:translateY(0) scale(.97); }
    .az-erro{ color:#8a1f14; font-size:.82rem; margin:8px 18px 0; display:none; }
    .az-fim{ text-align:center; padding:34px 18px; display:none; }
    .az-fim.on{ display:block; animation:azSobe .4s ease; }
    .az-fim .carimbo{ display:inline-block; border:3px solid #2c5a2e; color:#2c5a2e; font-family:var(--mono);
      font-weight:700; font-size:.8rem; letter-spacing:.2em; text-transform:uppercase; padding:10px 18px;
      transform:rotate(-3deg); margin-bottom:14px; }
    .az-fim h3{ font-family:var(--didone); font-weight:400; font-size:1.7rem; margin:0 0 8px; }
    .az-fim p{ margin:0; color:var(--ink-soft); }
    .az-nota{ font-family:var(--mono); font-size:.6rem; letter-spacing:.08em; color:var(--ink-soft); margin:10px 0 30px; }
    .mk-leitor{ display:none; border:2px solid var(--wine); padding:18px 20px; margin:0 0 26px; }
    .mk-leitor.mostra{ display:block; }
    .mk-leitor h2{ font-family:var(--didone); font-weight:400; font-size:1.5rem; margin:0 0 4px; }
    .mk-leitor .mk-nota{ font-family:var(--mono); font-size:.62rem; letter-spacing:.08em; color:var(--ink-soft); }
    .mk-tiles{ display:flex; flex-wrap:wrap; gap:14px; margin:14px 0 4px; }
    .mk-tile{ border:2px solid var(--ink); padding:10px 16px; min-width:130px; }
    .mk-tile b{ display:block; font-family:var(--didone); font-size:1.7rem; font-weight:400; color:var(--wine); }
    .mk-tile span{ font-family:var(--mono); font-size:.56rem; letter-spacing:.12em; text-transform:uppercase; color:var(--ink-soft); }
    .az-rito{ display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin:0 0 8px; }
    @media (max-width:760px){ .az-rito{ grid-template-columns:1fr; } }
    .az-rito-p{ display:flex; gap:10px; border:2px solid var(--ink); background:var(--paper); padding:12px 14px; }
    .az-rito-p b{ font-family:var(--didone); font-weight:400; font-size:1.6rem; color:var(--wine); line-height:1; }
    .az-rito-p span{ font-size:.82rem; line-height:1.5; }
    /* No Blackout o vinho fica quase da cor do fundo: os numerais 1, 2 e 3
       mediam 1,23 de contraste, ou seja, sumiam. O dourado é a cor que a
       casa usa para o vinho no escuro. */
    :root[data-theme="dark"] .az-rito-p b{ color:var(--gold-hi, #E9CB85); }
    .az-pts i{ cursor:pointer; }
    .az-sacola{ display:flex; flex-wrap:wrap; gap:6px 14px; padding:9px 18px; border-bottom:2px solid var(--ink);
      background:rgba(206,178,106,.12); font-size:.78rem; }
    .az-sacola b{ font-weight:700; }
    .az-sacola em{ font-style:normal; font-family:var(--mono); font-size:.52rem; letter-spacing:.14em;
      text-transform:uppercase; color:var(--ink-soft); align-self:center; }
    .az-garante{ margin:0; padding:0 18px 16px; font-family:var(--mono); font-size:.56rem;
      letter-spacing:.08em; color:var(--ink-soft); }
    .pv-caixa{ cursor:zoom-in; }
    .pv-modal{ position:fixed; inset:0; z-index:130; background:rgba(20,6,3,.82); display:none;
      align-items:center; justify-content:center; padding:16px; cursor:zoom-out; }
    .pv-modal.on{ display:flex; }
    .pv-modal .dentro{ max-height:94vh; max-width:94vw; transform:scale(1); }
    .pv-modal .pv-site, .pv-modal .pv-pg{ display:block; }
    .pv-modal .pv-pg{ display:flex; width:min(560px, 88vw); }
    .pv-modal .pv-site{ width:min(560px, 88vw); max-width:none; }
    .az-proto{ font-size:.95rem; margin:0 0 16px; }
    .az-proto b{ font-family:var(--mono); letter-spacing:.1em; background:rgba(206,178,106,.25); padding:3px 8px; }
    .az-linha-tempo{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; max-width:720px; margin:0 auto 18px; text-align:left; }
    @media (max-width:700px){ .az-linha-tempo{ grid-template-columns:1fr; } }
    .az-linha-tempo > div{ border-left:4px solid var(--gold); padding:4px 0 4px 12px; }
    .az-linha-tempo b{ display:block; font-family:var(--mono); font-size:.56rem; font-weight:700;
      letter-spacing:.16em; text-transform:uppercase; color:var(--wine); margin-bottom:3px; }
    .az-linha-tempo span{ font-size:.8rem; line-height:1.5; color:var(--ink-soft); }
    .az-zap{ display:inline-block; border:2px solid #2c5a2e; background:#2c5a2e; color:#fff;
      font-family:var(--mono); font-weight:700; font-size:.62rem; letter-spacing:.1em; text-transform:uppercase;
      padding:12px 18px; text-decoration:none; }
    .az-fim{ position:relative; overflow:hidden; }
    .az-aplauso{ position:absolute; inset:0; pointer-events:none; }
    .az-aplauso i{ position:absolute; bottom:-24px; font-style:normal; color:var(--gold); opacity:0;
      font-size:1.1rem; animation:azSobeEstrela 2.8s ease-out forwards; }
    .az-aplauso i:nth-child(1){ left:8%; animation-delay:.1s; }
    .az-aplauso i:nth-child(2){ left:22%; font-size:.8rem; animation-delay:.5s; }
    .az-aplauso i:nth-child(3){ left:37%; animation-delay:.9s; }
    .az-aplauso i:nth-child(4){ left:52%; font-size:1.4rem; animation-delay:.25s; }
    .az-aplauso i:nth-child(5){ left:66%; animation-delay:.7s; }
    .az-aplauso i:nth-child(6){ left:80%; font-size:.8rem; animation-delay:1.1s; }
    .az-aplauso i:nth-child(7){ left:92%; animation-delay:.4s; }
    @keyframes azSobeEstrela{ 0%{ opacity:0; transform:translateY(0) rotate(0); }
      15%{ opacity:1; } 100%{ opacity:0; transform:translateY(-360px) rotate(200deg); } }
    .az-fim-rot{ display:block; font-style:normal; font-family:var(--mono); font-size:.6rem; font-weight:700;
      letter-spacing:.3em; text-transform:uppercase; color:var(--wine); margin-bottom:8px; }
    .az-fim h3{ font-size:2.3rem; }
    .az-fim-sub{ color:var(--ink-soft); margin:0 0 26px; }
    .az-ingresso{ display:flex; align-items:stretch; max-width:520px; margin:6px auto 20px; text-align:left;
      border:2px dashed var(--wine); background:rgba(206,178,106,.1); position:relative; }
    .az-ingresso::before{ content:'✂'; position:absolute; top:-13px; left:16px; color:var(--wine);
      background:var(--paper); padding:0 5px; font-size:.85rem; }
    .az-ingresso .ai-e{ flex:1; padding:14px 16px; }
    .az-ingresso .ai-e em{ display:block; font-style:normal; font-family:var(--mono); font-size:.5rem;
      font-weight:700; letter-spacing:.22em; text-transform:uppercase; color:var(--wine); }
    .az-ingresso .ai-e b{ font-family:var(--didone); font-weight:400; font-size:1.3rem; display:block; margin:3px 0 2px; }
    .az-ingresso .ai-e span{ display:block; font-size:.8rem; }
    .az-ingresso .ai-e i{ display:block; font-style:normal; font-family:var(--mono); font-size:.62rem;
      color:var(--ink-soft); margin-top:4px; }
    .az-ingresso .ai-d{ display:flex; flex-direction:column; align-items:center; justify-content:center; gap:2px;
      padding:12px 16px; border-left:2px dashed var(--wine); min-width:120px; text-align:center; }
    .az-ingresso .ai-d em{ font-style:normal; font-family:var(--mono); font-size:.48rem; letter-spacing:.24em;
      text-transform:uppercase; color:var(--ink-soft); }
    .az-ingresso .ai-d strong{ font-family:var(--mono); font-size:.95rem; letter-spacing:.08em; }
    .az-ingresso .ai-d span{ font-family:var(--mono); font-size:.46rem; letter-spacing:.1em;
      text-transform:uppercase; color:var(--ink-soft); }
    .az-fim-casa{ margin:16px 0 0; font-size:.84rem; color:var(--ink-soft); }
    .az-fim-casa a{ color:var(--wine); font-weight:700; }
    /* A CORTINA ABRE PARA TODO MUNDO (ordem do Pedro, 31/07/2026).
       Ela ficava parada para quem tem "reduzir movimento" ligado no aparelho.
       O Pedro pediu a cortina de volta como era, e é a casa dele: a abertura
       do palco é a primeira coisa que o anunciante vê e é ela que diz que
       aqui é teatro. O movimento é de UMA vez só, dura 1,2s e não se repete,
       que é o tipo mais brando de animação nesse quesito. A luz do refletor
       sobe junto, para a cena não chegar seca. Os selos dos cartões, esses
       sim, seguem parados com a preferência ligada: eles são um laço
       infinito, e laço infinito é o que de fato incomoda quem pediu menos
       movimento. */
    .az-palco .luz{ animation:azLuz 1.8s .2s ease-out both; }
    @keyframes azLuz{ from{ opacity:0; } to{ opacity:1; } }
  </style>

  <div class="az-palco">
    <div class="az-cort e"></div><div class="az-cort d"></div>
    <div class="luz"></div>
    <div class="dentro">
      <em>Terceiro sinal</em>
      <h2>Veja o seu anúncio no palco antes de fechar</h2>
      <p>Escolha o formato, suba a sua arte e confira a aplicação na hora. O pedido cai direto na mesa da direção.</p>
      <p class="az-direto">__CANAL_DIRETO__</p>
    </div>
  </div>

  <div class="az-rito">
    <div class="az-rito-p"><b>1</b><span><strong>Você monta e vê.</strong> Escolhe o formato, sobe a arte e confere a aplicação real antes de qualquer compromisso.</span></div>
    <div class="az-rito-p"><b>2</b><span><strong>O pedido cai na mesa da direção.</strong> Sem robô de vendas: quem lê é quem faz a revista.</span></div>
    <div class="az-rito-p"><b>3</b><span><strong>A direção te chama no WhatsApp.</strong> O orçamento você já viu na hora; na conversa fecham só o pagamento e a data, e nada vai ao ar sem o seu ok.</span></div>
  </div>

  <div class="az-wiz" id="az-wiz">
    <div class="az-topo"><b>Contratar em 5 passos</b><span class="az-pts" id="az-pts"></span></div>
    <div class="az-sacola" id="az-sacola" hidden></div>
    <div class="az-corpo">

      <div class="az-passo on" data-p="1">
        <h4>1. Onde a sua marca entra?</h4>
        <p class="sub">Bem-vindo ao camarote comercial da casa. Os desenhos mostram cada formato em ação; toque num deles que a gente te conta o resto.</p>

        <div class="az-canal"><b>No site</b><span>todos os dias · para todo visitante do foyer.digital</span></div>
        <div class="az-fgrid tres" id="az-formatos">
          <button class="az-fcard" type="button" data-f="cortina">
            <span class="mini msite mini-cortina"><i class="nv"></i><i class="ln"></i><i class="ln"></i><i class="ln c"></i><i class="ln"></i>
              <span class="selo">SUA ARTE<br>NA ABERTURA</span></span>
            <b>A Cortina de entrada</b>
            <span class="fc-r">Quem chega vê a sua arte antes de tudo, 1x por dia.</span>
          </button>
          <button class="az-fcard" type="button" data-f="entreato">
            <span class="mini msite mini-entreato"><i class="nv"></i><i class="ln"></i><i class="ln"></i>
              <span class="selo">SEU ANÚNCIO NO MEIO DA LEITURA</span><i class="ln"></i><i class="ln c"></i></span>
            <b>O Entreato</b>
            <span class="fc-r">A sua arte dentro das matérias, no meio da leitura.</span>
          </button>
          <button class="az-fcard" type="button" data-f="cartaz">
            <span class="mini msite mini-cartaz"><i class="nv"></i><i class="ln"></i><i class="ln"></i><i class="ln c"></i><i class="ln"></i>
              <span class="selo">O SEU<br>CARTAZ</span></span>
            <b>O Cartaz</b>
            <span class="fc-r">A arte quadrada da peça, no meio da matéria e na capa.</span>
          </button>
        </div>

        <div class="az-canal rev"><b>Na revista</b><span>toda quinta · fechada como uma edição impressa · fica no acervo para sempre</span></div>
        <div class="az-fgrid dois">
          <button class="az-fcard" type="button" data-f="pagina-inteira">
            <span class="mini mrev mini-inteira"><span class="pgm"><i class="ln"></i><i class="ln"></i><i class="ln c"></i>
              <span class="selo">SUA ARTE<br>PÁGINA<br>INTEIRA</span><em class="fol"></em></span></span>
            <b>Página inteira</b>
            <span class="fc-r">O formato do seu pôster: uma página da edição é toda sua.</span>
          </button>
          <button class="az-fcard" type="button" data-f="meia-pagina">
            <span class="mini mrev mini-meia"><span class="pgm"><i class="tt"></i><i class="ln"></i><i class="ln"></i><i class="ln c"></i>
              <span class="selo">SUA ARTE<br>MEIA PÁGINA</span><em class="fol"></em></span></span>
            <b>Meia página</b>
            <span class="fc-r">O fim de uma matéria é seu: o leitor termina o texto na sua arte.</span>
          </button>
        </div>
        <div class="az-como" id="az-como"></div>

      </div>

      <div class="az-passo" data-p="2">
        <h4>2. A arte — deixa a gente te mostrar como fica</h4>
        <p class="sub" id="az-arte-sub">Suba a sua arte e ela entra na aplicação real, na hora.</p>
        <div class="az-prova">
          <div class="az-envio" id="az-envio">
            <label class="bt-arte" for="az-arquivo">Subir a minha arte</label>
            <input type="file" id="az-arquivo" accept="image/*">
            <span class="ok" id="az-arte-ok">✓ arte aplicada — confira ao lado</span>
            <p id="az-arte-spec"></p>
            <p style="margin-top:8px">Ainda não tem a arte? Siga sem ela: a gente acerta na conversa (e fazemos a arte com você, se precisar).</p>
          </div>
          <div>
            <div class="pv-caixa">
              <div class="pv-site" id="pv-site">
                <div class="nav">FOYER</div>
                <div class="tit"></div>
                <div class="ln"></div><div class="ln"></div><div class="ln c"></div>
                <div class="pv-ent" id="pv-ent"><em>Publicidade</em><div class="arte" data-arte><span class="ph">Sua arte aqui</span></div></div>
                <div class="ln"></div><div class="ln"></div><div class="ln c"></div><div class="ln"></div>
                <div class="pv-cortina" id="pv-cortina"><div class="cx"><em>Publicidade</em><div class="arte" data-arte><span class="ph">Sua arte aqui</span></div></div></div>
                <div class="pv-cartaz" id="pv-cartaz"><em>Publicidade</em>
                  <div class="arte" data-arte><span class="ph">Sua arte aqui</span></div></div>
              </div>
              <div class="pv-pg" id="pv-pg">
                <span class="selo">Publicidade</span>
                <div class="arte arte-cheia" id="pv-pg-cheia" data-arte><span class="ph">Sua arte aqui<br>página inteira</span></div>
                <div class="txts" id="pv-pg-txts" style="display:none"><div class="tit"></div>
                  <div class="ln"></div><div class="ln"></div><div class="ln c"></div><div class="ln"></div><div class="ln"></div><div class="ln c"></div></div>
                <div class="pv-meia" id="pv-meia" style="display:none"><em>Publicidade</em><div class="arte" data-arte><span class="ph">Sua arte aqui</span></div></div>
                <div class="folio"><span>FOYER · A REVISTA</span><span>PÁG. 9</span></div>
              </div>
            </div>
            <p class="pv-rot" id="pv-rot">a aplicação real do seu anúncio</p>
            <div class="az-campo" id="az-legenda-campo" style="display:none;margin-top:10px">
              <label for="az-legenda-tx">Uma linha para descrever a arte (opcional)</label>
              <input type="text" id="az-legenda-tx" maxlength="90" placeholder="Peça X em cartaz no Teatro Y">
              <small>serve de legenda para quem usa leitor de tela e aparece se a imagem demorar a carregar.</small>
            </div>
            <div class="az-campo" style="margin-top:10px">
              <label for="az-link">Para onde o clique leva</label>
              <input type="url" id="az-link" placeholder="https://… bilheteria, Sympla, site da peça, Instagram">
              <small id="az-link-eco">Todo anúncio no FOYER é clicável: quem toca na sua arte cai onde você escolher.</small>
            </div>
          </div>
        </div>
      </div>

      <div class="az-passo" data-p="3">
        <h4>3. A temporada — e o orçamento na hora, sem surpresa</h4>
        <div class="az-campo"><label for="az-inicio">Quando você quer começar?</label>
          <input type="text" id="az-inicio" placeholder="ex.: semana que vem · edição de 6 de agosto · o quanto antes">
          <small>o anúncio pode entrar a qualquer momento da sua temporada em cartaz, não só na estreia.</small></div>
        <div class="az-campo"><label id="az-dur-rot">Por quanto tempo?</label>
          <div class="az-ops" id="az-duracao" role="group" aria-labelledby="az-dur-rot"></div>
          <small id="az-dur-nota">no site a temporada se vende por semana: 7 dias cheios, da meia-noite do dia combinado até o fim do último dia. A semana seguinte é sempre mais barata: 2ª com −10%, 3ª com −20%, 4ª com −30%.</small></div>
        <div class="az-orca" id="az-orca" hidden></div>
      </div>

      <div class="az-passo" data-p="4">
        <h4>4. Quem assina — e os dados da nota fiscal</h4>
        <p class="sub">A parte séria, rapidinho: toda publicidade do FOYER sai com nota fiscal. Diga em nome de quem ela deve ser emitida:</p>
        <div class="az-ops" style="margin-bottom:14px">
          <button class="az-op" type="button" id="az-pf" data-tp="pf">👤 Pessoa física (CPF)</button>
          <button class="az-op" type="button" id="az-pj" data-tp="pj">🏛 Empresa / produtora (CNPJ)</button>
        </div>
        <div id="az-bloco-pf" style="display:none">
          <div class="az-campo"><label for="az-nome-pf">Nome completo (como vai na nota) *</label><input type="text" id="az-nome-pf"></div>
          <div class="az-campo"><label for="az-cpf">CPF *</label><input type="text" id="az-cpf" inputmode="numeric" placeholder="000.000.000-00"></div>
        </div>
        <div id="az-bloco-pj" style="display:none">
          <div class="az-campo"><label for="az-razao">Razão social (como vai na nota) *</label><input type="text" id="az-razao"></div>
          <div class="az-campo"><label for="az-fantasia">Nome fantasia (opcional)</label><input type="text" id="az-fantasia" placeholder="ex.: Teatro Exemplo"></div>
          <div class="az-campo"><label for="az-cnpj">CNPJ *</label><input type="text" id="az-cnpj" inputmode="numeric" placeholder="00.000.000/0000-00"></div>
          <div class="az-campo"><label for="az-im">Inscrição municipal (se a empresa for contribuinte de ISS; opcional)</label><input type="text" id="az-im"></div>
          <div class="az-campo"><label for="az-resp">Quem fala com a gente (nome do responsável) *</label><input type="text" id="az-resp"></div>
        </div>
        <div id="az-bloco-end" style="display:none">
          <div class="az-campo"><label for="az-cep">CEP *</label><input type="text" id="az-cep" inputmode="numeric" placeholder="00000-000">
            <small id="az-cep-st">digite o CEP e o endereço se preenche sozinho</small></div>
          <div class="az-campo"><label for="az-logr">Endereço (rua/avenida) *</label><input type="text" id="az-logr"></div>
          <div class="az-grid2">
            <div class="az-campo"><label for="az-num">Número *</label><input type="text" id="az-num"></div>
            <div class="az-campo"><label for="az-compl">Complemento</label><input type="text" id="az-compl" placeholder="sala, andar…"></div>
          </div>
          <div class="az-campo"><label for="az-bairro">Bairro *</label><input type="text" id="az-bairro"></div>
          <div class="az-grid2">
            <div class="az-campo"><label for="az-cidade">Cidade *</label><input type="text" id="az-cidade"></div>
            <div class="az-campo"><label for="az-uf">UF *</label><input type="text" id="az-uf" maxlength="2" placeholder="SP"></div>
          </div>
          <div class="az-campo"><label for="az-email">E-mail (recebe a nota e o orçamento) *</label><input type="email" id="az-email"></div>
          <div class="az-campo"><label for="az-whats">WhatsApp (com DDD) *</label><input type="tel" id="az-whats" placeholder="11 90000-0000">
            <small>é por ele que confirmamos os dados e combinamos o pagamento</small></div>
          <div class="az-campo"><label for="az-insta">Instagram (opcional)</label><input type="text" id="az-insta" placeholder="@suacasa"></div>
          <div class="az-campo"><label for="az-msg">Algo mais sobre o anúncio? (opcional)</label>
            <textarea id="az-msg" rows="3" placeholder="ex.: a temporada vai até setembro; queremos focar nos fins de semana"></textarea></div>
        </div>
        <input type="hidden" id="az-nome"><input type="hidden" id="az-empresa">
      </div>

      <div class="az-passo" data-p="5">
        <h4>5. Última olhada no espelho — e o palco é seu</h4>
        <div class="az-rev" id="az-rev"></div>
        <label class="az-aceite"><input type="checkbox" id="az-aceite">
          <span>Li e aceito as <b>Regras de Publicidade do FOYER</b>. *</span></label>
        <p class="az-leia"><a href="regras-publicidade.html" target="_blank" rel="noopener">Se quiser ler as regras, clique aqui</a></p>
        <p style="font-size:.84rem;color:var(--ink-soft);margin:12px 0 0">Ao enviar, o pedido (com a sua arte, o orçamento e os dados da nota) cai direto na mesa da direção do FOYER.
        Na conversa de WhatsApp confirmamos os dados, conferimos a arte e combinamos só a forma de pagamento. Nada vai ao ar sem o seu ok final.</p>
      </div>
    </div>
    <p class="az-erro" id="az-erro"></p>
    <div class="az-nav">
      <button class="az-volta" type="button" id="az-volta" style="visibility:hidden">← Voltar</button>
      <button class="az-vai" type="button" id="az-vai">Avançar →</button>
    </div>
    <p class="az-garante">Publicidade sempre rotulada · você aprova a versão final antes de ir ao ar · o período combinado não muda depois que as veiculações começam</p>
    <div class="az-fim" id="az-fim">
      <div class="az-aplauso" aria-hidden="true"><i>✦</i><i>✦</i><i>✦</i><i>✦</i><i>✦</i><i>✦</i><i>✦</i></div>
      <em class="az-fim-rot">O pedido chegou</em>
      <h3>Recebemos o seu pedido.</h3>
      <p class="az-fim-sub">Está na mesa da direção com a arte e o orçamento. A sua semana fica reservada quando o pagamento entrar, e é a direção que confirma.</p>
      <div class="az-ingresso">
        <div class="ai-e">
          <em>FOYER · temporada de anúncios</em>
          <b>Pedido em análise</b>
          <span id="az-fim-formato"></span>
          <i id="az-fim-orca"></i>
        </div>
        <div class="ai-d"><em>protocolo</em><strong id="az-proto-n"></strong><span>guarde este número</span></div>
      </div>
      <div class="az-linha-tempo">
        <div><b>Agora</b><span>o seu pedido, a arte e o orçamento já estão na mesa da direção</span></div>
        <div><b>Em até 1 dia útil</b><span>a direção te chama no WhatsApp, pelo nome, para confirmar tudo e combinar o pagamento</span></div>
        <div><b>Com o pagamento</b><span>aí sim a sua semana fica reservada no calendário da casa, e ninguém mais ocupa aquele período</span></div>
        <div><b>Antes de ir ao ar</b><span>você aprova a versão final; o primeiro dia das veiculações é sua decisão</span></div>
      </div>
      <a class="az-zap" id="az-zap" target="_blank" rel="noopener" href="#">Quer adiantar? A direção já está no WhatsApp →</a>
      <p class="az-fim-casa">Enquanto isso, a casa é sua: <a href="revista.html">folheie a edição da semana</a> e veja a companhia que a sua marca vai ter.</p>
    </div>
  </div>
  <p class="az-nota">Curadoria editorial não é negociável: anúncio é sempre rotulado, nunca vira matéria.</p>

  <div class="pv-modal" id="pv-modal" role="dialog" aria-label="Prévia ampliada"><div class="dentro"></div></div>
  <div class="mk-leitor" id="mk-leitor">
    <h2>O leitor da revista</h2>
    <p class="mk-nota">Retrato agregado e anônimo dos assinantes cadastrados, direto do censo da casa.</p>
    <div class="mk-tiles" id="mk-tiles"></div>
  </div>
</main>
<script>
(function(){
  var M = { url:'https://jcaqjlrzmrtzjyfbljxh.supabase.co', key:'sb_publishable_IeMSoNvrWisQxJg9uP-V1w_jmVMQ0YB' };
  var FORMATOS = [
    { id:'cortina', canal:'site', nome:'A Cortina de entrada', onde:'No site · na chegada',
      resumo:'A sua arte recebe quem chega ao FOYER, uma vez por dia.',
      como:'Quem abre qualquer página do site vê a sua arte numa caixa central, sobre o conteúdo, com o rótulo Publicidade e um botão de fechar. Aparece UMA vez por dia para cada visitante: presença garantida, sem irritar quem lê.',
      specs:['Arte: imagem em pé ou quadrada, 4:5 — mande 1080×1350 (a caixa tem 514 de largura no computador)','Onde: todas as páginas do site','Frequência: 1 vez por dia por visitante','Exclusividade: a Cortina tem UMA vaga; enquanto a sua temporada corre, nenhum outro anunciante entra nela','A caixa nunca passa da altura da tela: arte muito comprida entra inteira, um pouco menor','Link: a arte inteira clica para o seu endereço'],
      spec:'Imagem em pé ou quadrada, 4:5 · mande 1080×1350' },
    { id:'entreato', canal:'site', nome:'O Entreato', onde:'No site · dentro das matérias',
      resumo:'O seu anúncio no meio da leitura, em todas as matérias.',
      como:'A sua arte entra DENTRO das matérias do site, depois do 4º parágrafo, com o rótulo Publicidade. O leitor encontra o anúncio no meio da leitura, como o intervalo de um espetáculo: é o formato de maior convivência com o conteúdo.',
      specs:['Arte: imagem deitada, 16:9 — mande 1600×900 (ela ocupa a largura da matéria, 788 de largura no computador)','Onde: dentro das matérias do site','Frequência: no ar durante toda a temporada. O formato tem 3 vagas: com mais de um anunciante, o lugar é SORTEADO a cada visita, em partes iguais para todos','Arte mais em pé que 16:9 entra inteira, com margem de papel dos lados','Link: a arte clica para o seu endereço'],
      spec:'Imagem deitada, 16:9 · mande 1600×900' },
    { id:'cartaz', canal:'site', nome:'O Cartaz', onde:'No site · na matéria e na capa',
      resumo:'A arte quadrada da peça, no meio da matéria e na capa.',
      como:'O formato que você já tem pronto: a arte quadrada do Instagram, a mesma do cartaz do espetáculo. Ela entra DENTRO das matérias, mais para o fim da leitura, e também na CAPA do site, no lugar de uma das chamadas ao lado da manchete do dia. É o único formato que aparece nos dois lugares.',
      specs:['Arte: quadrada, 1:1 — mande 1080×1080, a mesma do Instagram','Onde: no meio das matérias (468 de lado) e na capa, no Giro e na grade de Notícias (230 e 280 de lado)','Frequência: no ar durante toda a temporada. O formato tem 3 vagas: com mais de um anunciante, os lugares são SORTEADOS a cada visita, em partes iguais para todos','A arte entra inteira: nada é cortado nem esticado','Link: a arte clica para o seu endereço'],
      spec:'Arte quadrada, 1:1 · mande 1080×1080' },
    { id:'pagina-inteira', canal:'revista', nome:'Página inteira', onde:'Na revista · uma página sua',
      resumo:'Uma página da edição é toda sua, para sempre no acervo.',
      como:'Uma página INTEIRA da revista de quinta é sua: a arte ocupa a página toda, com o rótulo Publicidade. As posições têm nome (a ímpar dos Recortes, a face da agenda, a porta da contracapa) e a edição fica na estante para sempre: o seu anúncio não some no feed. O link do anúncio sai marcado (utm) para você medir de onde veio o leitor.',
      specs:['Arte: imagem em pé, proporção 4:5 — mande 1440×1800 (o espaço na página é 714×896)','Onde: uma página da edição, em posição nomeada','Permanência: a edição fica no acervo para sempre','A arte entra inteira: nada é cortado nem esticado; o que sobra vira margem de papel','Link: na revista lida no site, a arte clica para o seu endereço, com marcação de origem (utm)'],
      spec:'Imagem em pé, 4:5 · mande 1440×1800' },
    { id:'meia-pagina', canal:'revista', nome:'Meia página', onde:'Na revista · fim de matéria',
      resumo:'O leitor termina a matéria e encontra a sua arte.',
      como:'O pé da última página de uma matéria da edição é seu, como nas revistas impressas: o leitor termina o texto e encontra a sua arte, emoldurada e com o rótulo Publicidade. É o formato de entrada da revista, no lugar mais lido de todos: o fim de uma boa matéria.',
      specs:['Arte: mesma largura da página inteira, metade da altura — mande 1440×900 (o espaço é 714×448)','Onde: o pé da última página de uma matéria da edição, de ponta a ponta do papel','Permanência: a edição fica no acervo para sempre','A arte entra inteira: nada é cortado nem esticado; o que sobra vira margem de papel','Link: na revista lida no site, a arte clica para o seu endereço'],
      spec:'Metade da página · mande 1440×900' }
  ];
  // o site se vende por SEMANA, a revista por EDIÇÃO; cada uma vale 7 dias
  var DURACOES = {
    site: ['1 semana', '2 semanas', '3 semanas', '4 semanas', 'a combinar'],
    revista: ['1 edição', '2 edições', '3 edições', '4 edições', 'a combinar']
  };
  function duracoesDoCanal(){
    var f = fmt();
    return DURACOES[(f && f.canal) === 'revista' ? 'revista' : 'site'];
  }
  function unidadeDoCanal(pl){
    var f = fmt();
    var rev = (f && f.canal) === 'revista';
    return rev ? (pl ? 'edições' : 'edição') : (pl ? 'semanas' : 'semana');
  }
  var REGRAS_VERSAO = '3';   // a versão das Regras de Publicidade que este funil apresenta
  var VALORES = { cortina:200, entreato:150, cartaz:180, 'pagina-inteira':240, 'meia-pagina':130 };
  var DESCONTO = [0, 0, .10, .20, .30];   // da 1ª à 4ª edição
  function orcamento(){
    var f = fmt();
    if(!f || !st.duracao || st.duracao === 'a combinar') return null;
    var n = Number(st.duracao.charAt(0));
    var base = VALORES[f.id], total = 0, partes = [];
    for(var i = 1; i <= n; i++){
      var vi = Math.round(base * (1 - DESCONTO[i]));
      total += vi;
      partes.push(i + 'ª ' + unidadeDoCanal(false) + ': R$ ' + vi +
                  (DESCONTO[i] ? ' (−' + (DESCONTO[i] * 100) + '%)' : ''));
    }
    return { total: total, partes: partes, n: n, base: base };
  }
  function moeda(x){ return 'R$ ' + x.toLocaleString('pt-BR'); }
  var st = { formato:'', cupom:false, duracao:'', arte:'' };
  var passo = 1, TOTAL = 5;
  var ROT = { 1:'o formato', 2:'a arte', 3:'a temporada', 4:'quem assina', 5:'a revisão' };
  var VAI = { 1:'Quero este palco →', 2:'Ficou bonito, seguir →', 3:'Fechar a temporada →', 4:'Dados prontos →', 5:'Subir ao palco ✦' };

  function fmt(){ return FORMATOS.filter(function(x){ return x.id === st.formato; })[0]; }
  function pintaDuracoes(){
    var lista = duracoesDoCanal();
    document.getElementById('az-duracao').innerHTML = lista.map(function(d){
      return '<button class="az-op' + (st.duracao === d ? ' on' : '') + '" type="button" data-d="' + d + '">' + d + '</button>';
    }).join('');
    // trocou de canal? a duração antiga não vale mais
    if(st.duracao && lista.indexOf(st.duracao) < 0) st.duracao = '';
    var nota = document.getElementById('az-dur-nota');
    if(nota){
      var f = fmt(), rev = (f && f.canal) === 'revista';
      nota.textContent = rev
        ? 'a revista se vende por edição: cada edição é uma semana da casa, de quinta a quarta. A edição seguinte é sempre mais barata: 2ª com −10%, 3ª com −20%, 4ª com −30%.'
        : 'no site a temporada se vende por semana: 7 dias cheios, da meia-noite do dia combinado até o fim do último dia. A semana seguinte é sempre mais barata: 2ª com −10%, 3ª com −20%, 4ª com −30%.';
    }
  }
  pintaDuracoes();

  function pintaComo(){
    var f = fmt(), el = document.getElementById('az-como');
    if(!f){ el.classList.remove('on'); return; }
    el.innerHTML = '<h5>Como aparece</h5><p>' + f.como + '</p><ul>' +
      f.specs.map(function(s2){ return '<li>' + s2 + '</li>'; }).join('') + '</ul>' +
      '<div class="az-vaga" id="az-vaga"></div>';
    el.classList.add('on');
    pintaVaga();
  }
  // Quantas vagas restam neste formato. O aviso só aparece quando é escasso
  // (uma vaga ou nenhuma): dizer "3 livres" só contaria ao anunciante que
  // ninguém está anunciando. Silêncio quando há espaço de sobra.
  var VAGAS_SITE = { cortina:1, entreato:3, cartaz:3 };
  var OCUPACAO = null;
  function pintaVaga(){
    var el = document.getElementById('az-vaga'), f = fmt();
    if(!el || !f || !OCUPACAO || f.canal !== 'site') return;
    var hoje = new Date().toISOString().slice(0, 10);
    var bruto = OCUPACAO[f.id];
    var lista = (Array.isArray(bruto) ? bruto : (bruto ? [bruto] : []))
      .filter(function(c){ return c && c.img && (!c.ate || c.ate >= hoje); });
    var max = VAGAS_SITE[f.id] || 1, livre = max - lista.length;
    if(livre > 1) return;                       // sobra espaço: não se comenta
    var fim = lista.map(function(c){ return c.ate || ''; }).sort()[0] || '';
    var dia = fim ? fim.slice(8, 10) + '/' + fim.slice(5, 7) : '';
    el.textContent = livre === 1
      ? (max === 1 ? '⚡ Este formato tem uma vaga só, e ela está livre.'
                   : '⚡ Resta 1 vaga neste formato.')
      : '⏳ Este formato está com as vagas tomadas' + (dia ? ' até ' + dia : '') +
        '. Você pode reservar a partir daí: mande o pedido que a direção combina a data com você.';
    el.className = 'az-vaga on' + (livre === 1 ? ' urge' : '');
  }
  fetch('import/anuncios/site.json', { cache:'no-store' })
    .then(function(r){ return r.ok ? r.json() : null; })
    .then(function(d){ if(d){ OCUPACAO = d; pintaVaga(); } })
    .catch(function(){});
  function pintaProva(){
    var f = fmt();
    var site = document.getElementById('pv-site'), pg = document.getElementById('pv-pg');
    site.style.display = f && f.canal === 'site' ? 'block' : 'none';
    pg.style.display = f && f.canal === 'revista' ? 'flex' : 'none';
    document.getElementById('pv-cortina').style.display = f && f.id === 'cortina' ? 'flex' : 'none';
    document.getElementById('pv-cartaz').style.display = f && f.id === 'cartaz' ? 'block' : 'none';
    document.getElementById('pv-ent').style.display = f && f.id === 'entreato' ? 'block' : 'none';
    var cheia = f && f.id === 'pagina-inteira';
    document.getElementById('pv-pg-cheia').style.display = cheia ? 'flex' : 'none';
    document.getElementById('pv-pg-txts').style.display = f && f.id === 'meia-pagina' ? 'block' : 'none';
    document.getElementById('pv-meia').style.display = f && f.id === 'meia-pagina' ? 'block' : 'none';
    document.getElementById('az-legenda-campo').style.display = f ? 'block' : 'none';
    document.getElementById('az-envio').style.display = 'block';
    document.getElementById('az-arte-spec').textContent = f ? f.spec : '';
    document.getElementById('az-arte-sub').textContent = f && f.id === 'cartaz'
      ? 'O cartaz é quadrado: suba a arte e veja como ela fica na matéria e na capa.'
      : 'Suba a sua arte e ela entra na aplicação real, na hora.';
    document.getElementById('pv-rot').textContent = f
      ? (f.canal === 'site' ? 'a aplicação real no site do FOYER' : 'a aplicação real na página da revista')
      : '';
    aplicaArte();
  }
  function aplicaArte(){
    document.querySelectorAll('[data-arte]').forEach(function(cx){
      var img = cx.querySelector('img'), ph = cx.querySelector('.ph');
      if(st.arte){
        if(!img){ img = document.createElement('img'); cx.appendChild(img); }
        img.src = st.arte;
        if(ph) ph.style.display = 'none';
      } else {
        if(img) img.remove();
        if(ph) ph.style.display = '';
      }
    });
    document.getElementById('az-arte-ok').style.display = st.arte ? 'block' : 'none';
  }
  document.getElementById('az-arquivo').addEventListener('change', function(){
    var f = this.files && this.files[0];
    if(!f) return;
    var lr = new FileReader();
    lr.onload = function(){
      var im = new Image();
      im.onload = function(){
        var MAX = 1400, w = im.width, h = im.height;
        if(w > MAX || h > MAX){ var r = Math.min(MAX / w, MAX / h); w = Math.round(w * r); h = Math.round(h * r); }
        var cv = document.createElement('canvas');
        cv.width = w; cv.height = h;
        cv.getContext('2d').drawImage(im, 0, 0, w, h);
        st.arte = cv.toDataURL('image/jpeg', 0.85);
        aplicaArte();
        sacola(); salvaRasc();
      };
      im.src = lr.result;
    };
    lr.readAsDataURL(f);
  });
  document.getElementById('az-legenda-tx').addEventListener('input', function(){
    var v2 = this.value || 'anúncio';
    document.querySelectorAll('[data-arte] img').forEach(function(im){ im.alt = v2; });
  });
  document.getElementById('az-link').addEventListener('input', function(){
    var d = this.value.replace(/^https?:\/\//, '').split('/')[0];
    document.getElementById('az-link-eco').textContent = d
      ? 'quem toca no anúncio vai direto para ' + d
      : 'Todo anúncio no FOYER é clicável: quem toca na sua arte cai onde você escolher.';
  });

  var pts = document.getElementById('az-pts');
  var maxVisto = 1;
  var azMexeMenos = false;   // nesta página o orçamento sobe contando, para todo mundo
  var _orcaVal = 0, _orcaAnim = null;
  function contaOrca(alvo){
    var elT = document.querySelector('#az-orca .total');
    if(!elT) return;
    if(azMexeMenos || Math.abs(alvo - _orcaVal) < 1){ elT.textContent = moeda(alvo); _orcaVal = alvo; return; }
    var de = _orcaVal, t0 = null;
    if(_orcaAnim) cancelAnimationFrame(_orcaAnim);
    function tique(ts){
      if(!t0) t0 = ts;
      var k = Math.min(1, (ts - t0) / 450);
      k = 1 - Math.pow(1 - k, 3);
      elT.textContent = moeda(Math.round(de + (alvo - de) * k));
      if(k < 1) _orcaAnim = requestAnimationFrame(tique); else _orcaVal = alvo;
    }
    _orcaAnim = requestAnimationFrame(tique);
  }
  function pintaOrca(){
    var el = document.getElementById('az-orca');
    if(!el) return;
    var o = orcamento();
    if(!o){
      var f2 = fmt();
      if(f2 && st.duracao === 'a combinar'){
        el.hidden = false;
        el.innerHTML = '<em>O orçamento</em><div class="parcelas">Temporadas maiores que 4 ' +
          unidadeDoCanal(true) + ' saem com valor combinado na conversa.</div>';
      } else el.hidden = true;
      return;
    }
    el.hidden = false;
    var mudou = o.total !== _orcaVal;
    el.innerHTML = '<em>O orçamento, na hora</em>' +
      '<div class="parcelas">' + o.partes.join(' · ') + '</div>' +
      '<div class="total"></div>' +
      '<div class="nota-v">nota fiscal para todo anúncio; o pagamento se combina no WhatsApp</div>';
    if(mudou) contaOrca(o.total);
    else el.querySelector('.total').textContent = moeda(o.total);
  }
  function sacola(){
    var f = fmt(), el = document.getElementById('az-sacola');
    pintaOrca();
    if(!f){ el.hidden = true; return; }
    var pecas = ['<em>O seu pedido</em>', '<b>' + f.nome + '</b>'];
    if(st.arte) pecas.push('arte enviada ✓');

    if(v('az-link')) pecas.push('clique → ' + v('az-link').replace(/^https?:\/\//, '').split('/')[0]);
    if(v('az-inicio')) pecas.push('começa: ' + v('az-inicio'));
    if(st.duracao){
      var oS = orcamento();
      pecas.push(st.duracao + (oS ? ' · <b>' + moeda(oS.total) + '</b>' : ''));
    }
    if(v('az-nome')) pecas.push('por ' + v('az-nome'));
    var htmlNovo = pecas.join('<span style="opacity:.4">·</span>');
    if(!el.hidden && el.dataset.antes && el.dataset.antes !== htmlNovo){
      el.classList.remove('brilha'); void el.offsetWidth; el.classList.add('brilha');
    }
    el.dataset.antes = htmlNovo;
    el.innerHTML = htmlNovo;
    el.hidden = false;
  }
  function pinta(){
    maxVisto = Math.max(maxVisto, passo);
    pts.innerHTML = '';
    for(var i = 1; i <= TOTAL; i++) pts.innerHTML += '<i data-passo="' + i + '" title="' + ROT[i] + '" class="' + (i < passo ? 'on' : (i === passo ? 'on novo' : '')) + '"></i>';
    pts.innerHTML += '<small>' + ROT[passo] + '</small>';
    sacola();
    document.querySelectorAll('.az-passo').forEach(function(p){
      p.classList.toggle('on', Number(p.dataset.p) === passo);
    });
    document.getElementById('az-volta').style.visibility = passo > 1 ? 'visible' : 'hidden';
    document.getElementById('az-vai').textContent = VAI[passo];
    document.getElementById('az-erro').style.display = 'none';
    if(passo === 2) pintaProva();
    if(passo === TOTAL) montaRevisao();
  }
  function v(id){ return document.getElementById(id).value.trim(); }
  function montaRevisao(){
    var f = fmt();
    var linhas = [
      ['Formato', f ? f.nome + ' · ' + f.onde : ''],
      ['A arte', st.arte ? '<img src="' + st.arte + '" alt="a sua arte">' : 'a combinar na conversa'],
      ['O clique leva para', v('az-link') || 'a combinar'],
      ['Começa', v('az-inicio') || 'a combinar'],
      ['Duração', st.duracao || 'a combinar'],
      ['Orçamento', (function(){ var o = orcamento();
        return o ? moeda(o.total) + ' (' + o.partes.join(' · ') + ')' : 'combinado na conversa'; })()],
      ['Nota fiscal', st.tipoPessoa === 'pj'
        ? v('az-razao') + ' · CNPJ ' + v('az-cnpj') + (v('az-im') ? ' · IM ' + v('az-im') : '')
        : v('az-nome-pf') + ' · CPF ' + v('az-cpf')],
      ['Endereço', v('az-logr') + ', ' + v('az-num') + (v('az-compl') ? ' ' + v('az-compl') : '') + ' · ' +
        v('az-bairro') + ' · ' + v('az-cidade') + '/' + v('az-uf').toUpperCase() + ' · CEP ' + v('az-cep')],
      ['Contato', v('az-nome') + ' · ' + v('az-whats') + ' · ' + v('az-email') + (v('az-insta') ? ' · ' + v('az-insta') : '')]
    ];
    if(v('az-msg')) linhas.push(['Observações', v('az-msg')]);
    linhas.push(['Regras', 'versão ' + REGRAS_VERSAO + ' das Regras de Publicidade, aceitas no envio']);
    document.getElementById('az-rev').innerHTML = linhas.map(function(l){
      return '<div><em>' + l[0] + '</em><span>' + (l[0] === 'A arte' ? l[1] : String(l[1]).replace(/</g, '&lt;')) + '</span></div>';
    }).join('');
  }
  function erro(msg){
    var e = document.getElementById('az-erro');
    e.textContent = msg; e.style.display = 'block';
  }
  function validaCPF(c){
    c = c.replace(/\D/g, '');
    if(c.length !== 11 || /^(\d)\1+$/.test(c)) return false;
    for(var t = 9; t < 11; t++){
      var d = 0;
      for(var i = 0; i < t; i++) d += Number(c[i]) * ((t + 1) - i);
      d = ((10 * d) % 11) % 10;
      if(d !== Number(c[t])) return false;
    }
    return true;
  }
  function validaCNPJ(c){
    c = c.replace(/\D/g, '');
    if(c.length !== 14 || /^(\d)\1+$/.test(c)) return false;
    var p = [5,4,3,2,9,8,7,6,5,4,3,2];
    function dv(pes){
      var soma = 0;
      for(var i = 0; i < pes.length; i++) soma += Number(c[i]) * pes[i];
      var r = soma % 11;
      return r < 2 ? 0 : 11 - r;
    }
    if(dv(p) !== Number(c[12])) return false;
    return dv([6].concat(p)) === Number(c[13]);
  }
  function mudaTP(tp){
    st.tipoPessoa = tp;
    document.getElementById('az-pf').classList.toggle('on', tp === 'pf');
    document.getElementById('az-pj').classList.toggle('on', tp === 'pj');
    document.getElementById('az-bloco-pf').style.display = tp === 'pf' ? 'block' : 'none';
    document.getElementById('az-bloco-pj').style.display = tp === 'pj' ? 'block' : 'none';
    document.getElementById('az-bloco-end').style.display = tp ? 'block' : 'none';
    sacola(); salvaRasc();
  }
  document.getElementById('az-pf').addEventListener('click', function(){ mudaTP('pf'); });
  document.getElementById('az-pj').addEventListener('click', function(){ mudaTP('pj'); });
  document.getElementById('az-aceite').addEventListener('change', function(){
    document.querySelector('.az-aceite').classList.toggle('ok', this.checked);
  });
  document.getElementById('az-cep').addEventListener('blur', function(){
    var cep = v('az-cep').replace(/\D/g, '');
    var stc = document.getElementById('az-cep-st');
    if(cep.length !== 8){ return; }
    stc.textContent = 'buscando o endereço…';
    fetch('https://viacep.com.br/ws/' + cep + '/json/')
      .then(function(r){ return r.json(); })
      .then(function(d){
        if(d.erro){ stc.textContent = 'CEP não encontrado; preencha à mão'; return; }
        if(d.logradouro) document.getElementById('az-logr').value = d.logradouro;
        if(d.bairro) document.getElementById('az-bairro').value = d.bairro;
        if(d.localidade) document.getElementById('az-cidade').value = d.localidade;
        if(d.uf) document.getElementById('az-uf').value = d.uf;
        stc.textContent = 'endereço preenchido ✓ (confira o número)';
        sacola(); salvaRasc();
      })
      .catch(function(){ stc.textContent = 'sem conexão com a busca de CEP; preencha à mão'; });
  });
  function valida(){
    if(passo === 1 && !st.formato){ erro('Escolha um formato para seguir.'); return false; }
    if(passo === 2){
      var lk = v('az-link');
      if(!lk){ erro('Diga para onde o clique leva: bilheteria, Sympla, site da peça, Instagram…'); return false; }
      if(!/^https?:\/\//i.test(lk)){ lk = 'https://' + lk; document.getElementById('az-link').value = lk; }
      if(!/^https?:\/\/[^\s]+\.[^\s]{2,}/i.test(lk)){ erro('Esse endereço não parece completo; confira o link.'); return false; }
    }
    // O passo 3 é onde o preço aparece, e era o único sem exigência nenhuma:
    // dava para atravessá-lo sem escolher a duração e chegar até o fim, com
    // CPF e endereço preenchidos, sem NUNCA ter visto um valor. O pedido caía
    // na mesa da direção como "a combinar", e a conta toda voltava a ser
    // feita no WhatsApp — o contrário do que o passo promete no título.
    // "a combinar" continua valendo (é a saída para quem quer mais de 4): o
    // que a trava exige é uma ESCOLHA, não uma duração fechada.
    if(passo === 3 && !st.duracao){
      erro('Escolha por quanto tempo, para ver o orçamento antes de seguir. Precisa de mais de 4? Escolha "a combinar".');
      return false;
    }
    if(passo === 4){
      if(!st.tipoPessoa){ erro('Diga se a nota sai em pessoa física (CPF) ou empresa (CNPJ).'); return false; }
      if(st.tipoPessoa === 'pf'){
        if(!v('az-nome-pf')){ erro('Diga o nome completo, como vai na nota.'); return false; }
        if(!validaCPF(v('az-cpf'))){ erro('Esse CPF não confere; revise os números.'); return false; }
      } else {
        if(!v('az-razao')){ erro('Diga a razão social, como vai na nota.'); return false; }
        if(!validaCNPJ(v('az-cnpj'))){ erro('Esse CNPJ não confere; revise os números.'); return false; }
        if(!v('az-resp')){ erro('Diga quem fala com a gente (o responsável).'); return false; }
      }
      if(v('az-cep').replace(/\D/g, '').length !== 8){ erro('Confira o CEP.'); return false; }
      if(!v('az-logr') || !v('az-num') || !v('az-bairro') || !v('az-cidade') || v('az-uf').length !== 2){
        erro('Complete o endereço da nota (rua, número, bairro, cidade e UF).'); return false;
      }
      if(!/.+@.+\..+/.test(v('az-email'))){ erro('Confira o e-mail.'); return false; }
      if(v('az-whats').replace(/\D/g, '').length < 10){ erro('Confira o WhatsApp (com DDD).'); return false; }
      document.getElementById('az-nome').value = st.tipoPessoa === 'pf' ? v('az-nome-pf') : v('az-resp');
      document.getElementById('az-empresa').value = st.tipoPessoa === 'pj' ? (v('az-fantasia') || v('az-razao')) : '';
    }
    if(passo === 5 && !document.getElementById('az-aceite').checked){
      erro('Falta marcar o aceite das Regras de Publicidade para enviar o pedido.'); return false;
    }
    return true;
  }
  function envia(){
    if(!valida()) return;
    var bt = document.getElementById('az-vai');
    bt.disabled = true; bt.textContent = 'Enviando…';
    var f = fmt();
    var proto = 'FY-' + Date.now().toString(36).toUpperCase().slice(-6);
    var msg = v('az-msg');
    if(v('az-legenda-tx')) msg = ('Legenda da arte: “' + v('az-legenda-tx') + '”' + (msg ? ' — ' + msg : ''));
    fetch(M.url + '/rest/v1/foyer_anuncios', {
      method: 'POST',
      headers: { 'apikey': M.key, 'Authorization': 'Bearer ' + M.key, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        canal: f.canal, formato: st.formato, cupom: st.cupom,
        inicio: v('az-inicio'), duracao: st.duracao,
        nome: v('az-nome'), empresa: v('az-empresa'), email: v('az-email'),
        whatsapp: v('az-whats').replace(/\\D/g, ''), instagram: v('az-insta'),
        mensagem: msg, arte: st.arte || null, link: v('az-link'), protocolo: proto,
        tipo_pessoa: st.tipoPessoa,
        documento: (st.tipoPessoa === 'pf' ? v('az-cpf') : v('az-cnpj')).replace(/\D/g, ''),
        faturamento: st.tipoPessoa === 'pf' ? v('az-nome-pf') : v('az-razao'),
        fantasia: v('az-fantasia'), insc_municipal: v('az-im'),
        cep: v('az-cep').replace(/\D/g, ''), logradouro: v('az-logr'), numero: v('az-num'),
        complemento: v('az-compl'), bairro: v('az-bairro'), cidade: v('az-cidade'),
        uf: v('az-uf').toUpperCase(), aceite_regras: true, aceite_em: new Date().toISOString(),
        aceite_versao: REGRAS_VERSAO,
        valor_total: (orcamento() || {}).total || null,
        orcamento: (function(){ var o = orcamento(); return o ? o.partes.join(' · ') + ' = R$ ' + o.total : 'a combinar'; })()
      })
    }).then(function(r){
      if(r.status !== 201) throw 0;
      document.querySelectorAll('.az-passo, .az-nav, .az-topo, .az-sacola, .az-garante').forEach(function(x){ x.style.display = 'none'; });
      document.getElementById('az-proto-n').textContent = proto;
      document.getElementById('az-fim-formato').textContent = f.nome + ' · ' + f.onde +
        (st.duracao ? ' · ' + st.duracao : '');
      var oF = orcamento();
      document.getElementById('az-fim-orca').textContent = oF
        ? 'orçamento ' + moeda(oF.total) + ' · nota fiscal em nome de ' + (st.tipoPessoa === 'pj' ? v('az-razao') : v('az-nome-pf'))
        : 'orçamento combinado na conversa';
      var zap = document.getElementById('az-zap');
      var oZ = orcamento();
      zap.href = 'https://wa.me/55__ZAP_DIGITOS__?text=' + encodeURIComponent(
        'Olá! Acabei de enviar um pedido de anúncio no FOYER (protocolo ' + proto + ', ' + f.nome +
        (oZ ? ', orçamento ' + moeda(oZ.total) : '') + '). Podemos falar?');
      try{ localStorage.removeItem(RK); }catch(e2){}
      document.getElementById('az-fim').classList.add('on');
    }).catch(function(){
      bt.disabled = false; bt.textContent = VAI[TOTAL];
      erro('Não foi agora. Tente de novo em instantes ou escreva para programafoyer@gmail.com.');
    });
  }
  document.addEventListener('click', function(e){
    var bf = e.target.closest('.az-fcard');
    if(bf){
      st.formato = bf.dataset.f;
      st.cupom = false;
      document.querySelectorAll('.az-fcard').forEach(function(b){ b.classList.toggle('on', b === bf); });
      pintaComo();
      pintaDuracoes();          // site vende semana, revista vende edição
      sacola(); salvaRasc();
      return;
    }
    var bd = e.target.closest('#az-duracao .az-op');
    if(bd){
      st.duracao = bd.dataset.d;
      document.querySelectorAll('#az-duracao .az-op').forEach(function(b){ b.classList.toggle('on', b === bd); });
      sacola(); salvaRasc();
      return;
    }
    if(e.target.closest('#az-vai')){
      if(!valida()) return;
      if(passo === TOTAL){ envia(); return; }
      passo++; pinta();
      return;
    }
    if(e.target.closest('#az-volta')){ if(passo > 1){ passo--; pinta(); } return; }
    var pt = e.target.closest('.az-pts i');
    if(pt){
      var alvo = Number(pt.dataset.passo);
      if(alvo <= maxVisto && (alvo < passo || valida())){ passo = alvo; pinta(); }
      return;
    }
    var pv = e.target.closest('.pv-caixa');
    if(pv && passo === 2){
      var vivo = pv.querySelector('.pv-site, .pv-pg');
      var visivel = Array.prototype.filter.call(pv.querySelectorAll('.pv-site, .pv-pg'), function(x){
        return getComputedStyle(x).display !== 'none';
      })[0];
      if(!visivel) return;
      var md = document.getElementById('pv-modal');
      md.querySelector('.dentro').innerHTML = '';
      md.querySelector('.dentro').appendChild(visivel.cloneNode(true));
      md.classList.add('on');
      return;
    }
    if(e.target.closest('#pv-modal')){ document.getElementById('pv-modal').classList.remove('on'); }
  });
  document.addEventListener('keydown', function(e){
    if(e.key === 'Escape') document.getElementById('pv-modal').classList.remove('on');
  });
  document.addEventListener('input', function(e){
    if(e.target.closest('.az-wiz')){ sacola(); salvaRasc(); }
  });
  // o rascunho sobrevive: quem sai no meio volta de onde parou
  var RK = 'foyer-anuncio-rascunho';
  function salvaRasc(){
    try{
      localStorage.setItem(RK, JSON.stringify({
        st: st, campos: ['az-legenda-tx','az-link','az-inicio','az-nome','az-empresa','az-email','az-whats','az-insta','az-msg',
          'az-nome-pf','az-cpf','az-razao','az-fantasia','az-cnpj','az-im','az-resp',
          'az-cep','az-logr','az-num','az-compl','az-bairro','az-cidade','az-uf']
          .reduce(function(a, id){ a[id] = v(id); return a; }, {})
      }));
    }catch(e){}
  }
  (function restauraRasc(){
    try{
      var r = JSON.parse(localStorage.getItem(RK) || 'null');
      if(!r || !r.st) return;
      st = r.st;
      Object.keys(r.campos || {}).forEach(function(id){
        var el = document.getElementById(id);
        if(el && r.campos[id]) el.value = r.campos[id];
      });
      if(st.formato){
        document.querySelectorAll('.az-fcard').forEach(function(b){ b.classList.toggle('on', b.dataset.f === st.formato); });
        pintaComo();
      }
      pintaDuracoes();
      if(st.duracao) document.querySelectorAll('#az-duracao .az-op').forEach(function(b){
        b.classList.toggle('on', b.dataset.d === st.duracao);
      });

      if(st.tipoPessoa) mudaTP(st.tipoPessoa);
      aplicaArte();
    }catch(e){}
  })();
  pinta();

  // retrato público dos leitores (13/10/2026): só o total e o primeiro de cada
  // lista. A chave fixa que abria o retrato completo, com nomes, saiu da página.
  fetch(M.url + '/rest/v1/rpc/foyer_leitores_publico', {
    method: 'POST',
    headers: { 'apikey': M.key, 'Authorization': 'Bearer ' + M.key, 'Content-Type': 'application/json' },
    body: '{}'
  }).then(function(r){ if(!r.ok) throw 0; return r.json(); }).then(function(d){
    if(!d || !d.total || d.total < 10) return;
    var tiles = [[d.total, 'assinantes']];
    if(d.cidade) tiles.push([d.cidade, 'cidade nº 1']);
    if(d.frequencia) tiles.push([d.frequencia, 'vão ao vivo']);
    if(d.interesse) tiles.push([d.interesse, 'linguagem nº 1']);
    // 12/10/2026 (auditoria, achado 82): a cidade, a frequência e o interesse
    // são texto livre gravado por qualquer visitante no cadastro da newsletter.
    // Iam crus para o innerHTML: um cadastro com tag na cidade virava script
    // nesta página, que é da mesma origem da Coxia. Agora entram como texto.
    var caixa = document.getElementById('mk-tiles');
    caixa.textContent = '';
    tiles.forEach(function(t){
      var div = document.createElement('div'), b = document.createElement('b'), sp = document.createElement('span');
      div.className = 'mk-tile';
      b.textContent = String(t[0]).slice(0, 60); sp.textContent = t[1];
      div.appendChild(b); div.appendChild(sp); caixa.appendChild(div);
    });
    document.getElementById('mk-leitor').classList.add('mostra');
  }).catch(function(){});
})();
</script>
'''
# canal direto antes dos 5 passos (vistoria de 06/10/2026): telefone e e-mail
# vêm de import/site.json, o mesmo lugar que a página de contato usa
_zap_fone = next((t.get('fone', '') for t in _CFG.get('telefones', []) if t.get('fone')), '')
_zap_digitos = ''.join(ch for ch in _zap_fone if ch.isdigit())
_canal_direto = 'Prefere falar antes? ' + ' · '.join(x for x in (
    (f'<a href="https://wa.me/55{_zap_digitos}?text={_uq.quote("Olá! Quero anunciar no FOYER.")}" target="_blank" rel="noopener">WhatsApp {_rvesc(_zap_fone)}</a>' if _zap_digitos else ''),
    (f'<a href="mailto:{_rvesc(_email)}?subject=Publicidade">{_rvesc(_email)}</a>' if _email else '')) if x)
_anuncie_final = anuncie_body.replace('__CANAL_DIRETO__', _canal_direto).replace('__ZAP_DIGITOS__', _zap_digitos or '5513991376169')
page('anuncie.html', 'Anuncie no FOYER', 'Anuncie no site e na revista do FOYER: veja a aplicação da sua arte antes de fechar e contrate em 5 passos, sem vendedor.', 'anuncie.html', _anuncie_final)

regras_pub_body = band('Comercial', 'Regras de Publicidade', 'As regras que valem para toda contratação de anúncio no FOYER: o que pode entrar, como corre a temporada, prazos, trocas e o que a casa garante') + '''
<main id="conteudo" class="wrap">
  <div class="legal">
    <div class="legal-body">
      <p>O FOYER é um veículo independente de jornalismo cultural. A venda de espaço publicitário sustenta a redação,
      e exatamente por isso ela segue regras claras: o leitor precisa confiar no que lê, e o anunciante precisa saber
      onde a marca dele está entrando. Estas regras valem para todos os formatos, no site e na revista.</p>

      <h2>1. O princípio: anúncio é anúncio</h2>
      <p>Toda publicidade sai com o rótulo <b>Publicidade</b> (ou <b>Divulgação</b>, nas cortesias da casa) e nunca se
      disfarça de conteúdo editorial. Anúncio não vira matéria, não compra crítica e não interfere em pauta. A curadoria
      editorial não é negociável.</p>

      <h2>2. O que NÃO anunciamos</h2>
      <p>Recusamos, sem exceção, anúncios de:</p>
      <ul>
        <li><b>Produtos e serviços ilegais</b>, ou que induzam a atividade ilegal;</li>
        <li><b>Tabaco, cigarros eletrônicos e derivados</b> (vedados pela Lei 9.294/1996);</li>
        <li><b>Armas de fogo, munições e explosivos</b>;</li>
        <li><b>Conteúdo sexualmente explícito</b> ou de exploração sexual; nudez só quando integrar obra artística
        anunciada e sem exposição gratuita;</li>
        <li><b>Qualquer conteúdo que envolva erotização, exploração ou risco a crianças e adolescentes</b> — tolerância
        zero, nos termos do ECA;</li>
        <li><b>Apostas, jogos de azar e promessas de ganho fácil</b>, incluindo pirâmides e esquemas de investimento
        com retorno garantido;</li>
        <li><b>Produtos de saúde milagrosos</b>, tratamentos sem registro sanitário ou promessas de cura;</li>
        <li><b>Discurso de ódio e discriminação</b> de qualquer natureza (raça, gênero, orientação, religião, origem,
        deficiência);</li>
        <li><b>Desinformação</b> e conteúdo que se passe por notícia;</li>
        <li><b>Propaganda político-eleitoral</b>: a casa não veicula campanha, de nenhum lado.</li>
      </ul>

      <h2>3. Bebidas alcoólicas</h2>
      <p>Só dentro das regras legais e do CONAR: nunca dirigidas a menores, nunca associando álcool a desempenho ou
      sucesso, sempre com a cláusula de responsabilidade. Bares e casas de espetáculo podem anunciar a programação
      normalmente.</p>

      <h2>4. Direitos sobre a arte</h2>
      <p>O anunciante declara, no envio do pedido, que <b>tem os direitos sobre todas as imagens, marcas, textos e
      retratos</b> usados na arte, incluindo autorização de uso de imagem das pessoas retratadas (e dos responsáveis,
      no caso de menores). O FOYER não veicula arte com direitos de terceiros sem licença, e a responsabilidade legal
      pela arte é do anunciante.</p>

      <h2>5. A oferta anunciada</h2>
      <p>Preço, desconto e condições anunciados devem ser verdadeiros e cumpridos, nos termos do Código de Defesa do
      Consumidor. Cupom do bilhete do leitor só entra com código combinado por escrito.</p>

      <h2>6. Padrões da arte</h2>
      <ul>
        <li>Imagem nítida, na proporção do formato contratado — <b>nunca esticada ou distorcida</b> (regra da casa);</li>
        <li>Texto legível; sem imitação do desenho editorial do FOYER (o anúncio não pode parecer matéria ou capa);</li>
        <li>Sem urgência falsa ("últimas horas!" sem lastro), sem caça-clique enganoso;</li>
        <li>A direção pode pedir ajustes de qualidade antes de veicular.</li>
      </ul>

      <h2>7. O direito de recusa</h2>
      <p>A direção do FOYER pode recusar ou retirar qualquer anúncio que viole estas regras ou que, a seu critério
      editorial, não combine com a casa. Publicidade é bem-vinda; o leitor vem primeiro.</p>
      <p>Se a retirada partir de decisão editorial da casa, <b>sem falta do anunciante</b>, o FOYER completa os dias
      que faltavam em outro formato equivalente ou em outro período, combinado com o anunciante. A compensação é
      sempre em <b>veiculação</b>, nunca em dinheiro. Se a retirada decorrer de violação destas regras pelo
      anunciante, nada é devolvido nem reposto.</p>

      <h2>8. Como se contrata, e quando a temporada é sua</h2>
      <p>O passo a passo de <a href="anuncie.html">Anuncie no FOYER</a> gera um <b>pedido</b>, que é uma proposta de
      contratação, não uma reserva garantida. O espaço só fica reservado quando a direção confirma o pedido e o
      pagamento é identificado. Antes disso, o período pretendido pode ser ocupado por outro anunciante.</p>
      <p>O anúncio pode entrar em <b>qualquer momento</b> da temporada do espetáculo ou da campanha: antes da
      estreia, durante o cartaz ou na reta final. Quando anunciar é decisão de quem contrata, e o FOYER não opina
      sobre isso.</p>
      <p>O pagamento é <b>antecipado</b>, combinado por WhatsApp ou e-mail com a direção. A nota fiscal de serviço é
      emitida com os dados informados no pedido; dados incorretos são de responsabilidade de quem contrata, e a
      correção depende das regras da prefeitura para cancelamento e reemissão.</p>

      <h2>9. A temporada é contada em dias cheios</h2>
      <p>No site, a temporada se vende por <b>semana</b>; na revista, por <b>edição</b> (que é a semana da casa, de
      quinta a quarta). Nos dois casos, cada unidade equivale a <b>7 dias cheios</b>: o anúncio entra na virada da
      meia-noite do primeiro dia combinado e sai no fim do último dia, no horário de Brasília. Não há cobrança nem abatimento
      por fração de dia.</p>
      <p>Na revista, o anúncio acompanha a edição em que foi veiculado: a edição fica no acervo e o anúncio continua
      nela, sem custo adicional e sem que isso configure prorrogação da temporada.</p>

      <h2>10. A arte, e o prazo para entregá-la</h2>
      <p>A arte é enviada pelo próprio passo a passo, no ato do pedido. Se a contratação for fechada sem arte, ela
      precisa chegar até <b>2 dias úteis antes</b> do primeiro dia combinado, dentro dos padrões do item 6.</p>
      <p>Arte que chegar depois desse prazo, ou fora dos padrões, atrasa a entrada do anúncio. Nesse caso, os dias
      perdidos são descontados do período contratado: a temporada termina na data combinada de qualquer forma.
      <b>O atraso na entrega da arte não gera devolução, desconto nem extensão.</b></p>

      <h2>11. O que a casa garante, e o que não garante</h2>
      <p>O FOYER garante a <b>veiculação</b> do anúncio no formato, no lugar e pelo período contratados, com o rótulo
      de publicidade e o link de destino informado.</p>
      <p>O FOYER <b>não garante</b>, e não pode garantir: número de visualizações, de cliques, de vendas, de
      ingressos ou qualquer resultado comercial; posição em buscadores; alcance em redes sociais; nem que um leitor
      específico veja o anúncio. Publicidade é exposição, não é promessa de resultado.</p>
      <p>Os números que a casa informa (vistas, cliques, pessoas) são medidos por ferramenta própria e são
      <b>estimativas de boa-fé</b>. Bloqueadores de anúncio, cache de navegador, redes corporativas e falhas de
      terceiros afetam a contagem. Divergência com a medição do anunciante não gera reembolso nem abatimento.</p>

      <h2>12. Atrasos, quedas e interrupções</h2>
      <p>O site do FOYER depende de serviços de terceiros (hospedagem, provedor de domínio, redes). Instabilidade,
      manutenção, ataque, caso fortuito ou força maior podem interromper a veiculação sem que isso seja falha da
      casa.</p>
      <p>Quando a interrupção for atribuível ao FOYER e passar de <b>24 horas seguidas</b>, a casa <b>estende a
      temporada</b> por tempo igual ao da interrupção, sem custo. <b>Essa extensão é a única compensação prevista:
      não há devolução em dinheiro, desconto retroativo, multa nem indenização de qualquer natureza</b>, incluindo
      lucros cessantes ou dano indireto.</p>
      <p>Atraso na entrada do anúncio por culpa da casa também se resolve por extensão equivalente ao fim do
      período.</p>

      <h2>13. O valor pago não é estornável</h2>
      <p>Esta é a regra mais importante desta página, e ela é assumida no aceite: <b>confirmada a contratação, o
      valor pago não é devolvido</b>, em nenhuma hipótese e em nenhum momento. Não existe estorno, reembolso,
      abatimento em contratação futura nem crédito para uso posterior. <b>O FOYER não trabalha com sistema de
      créditos.</b></p>
      <p>Se o anunciante desistir depois de contratado, ou pedir a retirada de um anúncio já pago e já no ar, o
      anúncio sai do ar quando ele quiser, mas <b>o valor não retorna</b>: o espaço foi reservado no calendário da
      casa e deixou de ser oferecido a outro anunciante naquele período.</p>

      <h2>14. O período combinado não muda depois que começa</h2>
      <p>As datas de início e de fim são acertadas antes da primeira veiculação e valem como combinadas. <b>Depois
      que as veiculações começam, o período não pode ser alterado</b>: não se adia, não se pausa para retomar
      depois, não se transfere para outra data, não se troca de formato e não se divide em partes.</p>
      <p>Mudanças de período pedidas <b>antes</b> da primeira veiculação dependem da disponibilidade do calendário e
      da concordância da direção, e nunca reduzem o valor já contratado.</p>

      <h2>15. Trocas de arte durante o período</h2>
      <p>Uma troca de arte ou de link por período contratado é feita sem custo, pedida com pelo menos <b>2 dias
      úteis</b> de antecedência. Trocas adicionais dependem da disponibilidade da casa. <b>Nenhuma troca estende o
      prazo</b>, interrompe a contagem dos dias nem altera o período combinado (item 14).</p>

      <h2>16. Posição, tamanho e convivência</h2>
      <p>A casa pode ajustar enquadramento e escala da arte para caber no espaço, sem descaracterizar a peça e sem
      distorcer a imagem. Posições nomeadas (a página ímpar dos Recortes, a face da agenda, a porta da contracapa)
      só são garantidas quando combinadas por escrito.</p>
      <p>Não há exclusividade de categoria: outro anunciante do mesmo ramo pode ocupar outro formato no mesmo
      período, salvo acordo escrito em contrário.</p>

      <h2>17. Do que o anunciante responde</h2>
      <p>Quem contrata declara e responde, sozinho, por: veracidade de tudo o que a peça afirma (preços, datas,
      elenco, condições, promoções); posse dos direitos de uso da imagem, da marca, da música, da fotografia e de
      qualquer elemento da arte; conformidade da oferta com a lei; e cumprimento do que promete ao público.</p>
      <p>Reclamação, notificação, autuação ou ação de terceiro relativa ao conteúdo do anúncio é resolvida pelo
      anunciante, que <b>mantém o FOYER a salvo</b> de custos e responsabilidades daí decorrentes, inclusive
      honorários. A casa retira a peça imediatamente ao ser notificada, e a retirada nessa hipótese não gera devolução
      nem reposição.</p>

      <h2>18. Dados e privacidade</h2>
      <p>Os dados do pedido são usados para emitir nota fiscal, falar com o anunciante e cumprir obrigações legais,
      conforme a <a href="privacidade.html">Política de Privacidade</a>. As métricas do anúncio são agregadas e
      anônimas: não identificam leitores. O FOYER não vende nem cede dados de leitores a anunciantes.</p>

      <h2>19. Como a casa fala com você</h2>
      <p>A comunicação oficial é o WhatsApp e o e-mail da direção informados no site. <b>Combinação que não esteja
      por escrito não vale</b> — nem cupom, nem posição garantida, nem desconto, nem prorrogação. O protocolo do
      pedido (FY-XXXXXX) identifica a contratação em qualquer conversa.</p>

      <h2>20. Estas regras podem mudar</h2>
      <p>A versão vigente é sempre a publicada nesta página, identificada abaixo. A versão que vale para uma
      contratação é a do <b>dia do aceite</b>, registrado com data e hora no pedido. Mudanças não retroagem sobre
      temporadas já contratadas.</p>

      <h2>21. Lei e foro</h2>
      <p>Aplica-se a legislação brasileira. Fica eleito o foro da comarca de São Paulo (SP) para o que não se
      resolver na conversa, que é sempre o caminho preferido da casa.</p>

      <h2>22. Quem responde</h2>
      <p>Dúvidas e casos não previstos: <a href="mailto:programafoyer@gmail.com">programafoyer@gmail.com</a>.
      Estas regras integram a contratação feita em <a href="anuncie.html">Anuncie no FOYER</a>, e o aceite fica
      registrado com data e hora no pedido.</p>

      <p class="legal-versao">Versão 3 destas regras, em vigor desde 30 de julho de 2026.</p>
    </div>
  </div>
</main>
'''
page('regras-publicidade.html', 'Regras de Publicidade — FOYER', 'O que pode e o que não pode anunciar no FOYER: as regras de publicidade da casa.', 'regras-publicidade.html', regras_pub_body)

# o endereço antigo segue vivo: midia-kit.html leva ao Anuncie no FOYER
with open(os.path.join(ROOT, 'midia-kit.html'), 'w') as _f:
    _f.write('<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8">'
             '<meta http-equiv="refresh" content="0; url=anuncie.html">'
             '<link rel="canonical" href="' + BASE + '/anuncie.html">'
             '<title>Anuncie no FOYER</title></head>'
             '<body><p>O mídia kit virou <a href="anuncie.html">Anuncie no FOYER</a>.</p></body></html>')
print('• anuncie.html + ponte do midia-kit')

descadastrar_body = band('Newsletter', 'Descadastrar', 'Sair da lista da Revista do FOYER') + '''
<main id="conteudo" class="wrap">
  <div class="legal">
    <div id="desc-estado"><p>Confirmando o seu descadastro…</p></div>
    <p style="margin-top:24px"><a href="./">Voltar para a capa do FOYER</a></p>
  </div>
</main>
<script>
(function(){
  var M = { url:'https://jcaqjlrzmrtzjyfbljxh.supabase.co', key:'sb_publishable_IeMSoNvrWisQxJg9uP-V1w_jmVMQ0YB' };
  var t = new URLSearchParams(location.search).get('t');
  var el = document.getElementById('desc-estado');
  if(!t){ el.innerHTML = '<h2>Link incompleto</h2><p>Use o link de descadastro que veio no rodapé do e-mail.</p>'; return; }
  fetch(M.url + '/rest/v1/rpc/foyer_nl_descadastrar', {
    method:'POST', headers:{ 'apikey':M.key, 'Authorization':'Bearer '+M.key, 'Content-Type':'application/json' },
    body: JSON.stringify({ t: t })
  }).then(function(r){ return r.json(); }).then(function(d){
    if(d && d.ok){ el.innerHTML = '<h2>Pronto, você saiu da lista</h2><p>Não vamos mais enviar a Revista do FOYER para <b>' + (d.email||'') + '</b>. Sentiremos sua falta. Se mudar de ideia, é só assinar de novo no site.</p>'; }
    else { el.innerHTML = '<h2>Não encontramos esse cadastro</h2><p>Talvez você já tenha saído da lista. Se precisar, fale com a gente pela página de <a href="contato.html">contato</a>.</p>'; }
  }).catch(function(){ el.innerHTML = '<h2>Não deu agora</h2><p>Tente de novo em instantes, ou fale com a gente pela página de <a href="contato.html">contato</a>.</p>'; });
})();
</script>'''
page('descadastrar.html', 'Descadastrar — Revista do FOYER', 'Sair da lista de e-mails da Revista do FOYER.', 'descadastrar.html', descadastrar_body, robots='noindex,follow')

def _iso_cheio(p):
    """Data de publicação com hora e fuso (12/10/2026). As 1.529 matérias do
    acervo do Wix só guardam o dia: saíam no JSON-LD como "2023-10-08", sem
    hora, enquanto o feed inventava 09:00 em UTC. Agora todas as saídas (JSON-LD,
    metas de artigo, feed e sitemap de notícias) usam a mesma convenção: a
    hora real quando existe; senão, 9h da manhã de Brasília."""
    cheia = p.get('isoFull') or ''
    if cheia:
        return cheia
    dia = (p.get('iso') or '')[:10]
    return f'{dia}T09:00:00-03:00' if len(dia) == 10 else dia

def _quando_mod(p):
    """dateModified do JSON-LD (e base do lastmod do sitemap): o mais recente
    entre a publicação e a última edição, com fuso (auditoria de 10/10/2026:
    matéria editada enquanto esperava a hora agendada saía "modificada" antes
    de existir, e o corte em 25 letras arrancava o fuso de uma das datas)."""
    pub = _iso_cheio(p)
    upd = str(p.get('atualizado') or '')
    if not upd:
        return pub
    try:
        from zoneinfo import ZoneInfo as _ZIm
        def _dt(s):
            d = datetime.fromisoformat(s.replace('Z', '+00:00'))
            return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(_ZIm('America/Sao_Paulo'))
        du = _dt(upd)
        if len(pub) > 10 and _dt(pub) >= du:
            return pub
        if len(pub) == 10 and du.strftime('%Y-%m-%d') < pub:
            return pub
        return du.isoformat(timespec='seconds')
    except Exception:
        return pub or upd

def _ld_materia(p):
    img = _og_src(p['img']) if p['img'] else (_og_tipo(p) or f'{BASE}/{OG_PADRAO}')
    if not img.startswith('http'):
        img = f'{BASE}/{img}'
    autor = (p.get('author') or 'Redação Foyer').strip()
    if autor.lower() in ('redação', 'redacao'):
        autor = 'Redação Foyer'
    # Assinatura com endereço próprio: no Google Notícias, quem assina conta
    # tanto quanto o que está escrito, e a página do autor é o que prova que
    # existe gente com nome por trás da matéria. Quem não tem página de autor
    # aponta para o próprio verbete; assinatura dupla vira duas pessoas.
    def _pessoa_ld(nome):
        _o = {'@type': 'Organization' if 'reda' in nome.lower() else 'Person', 'name': nome}
        _pg = _pagina_de_quem_assina(nome)
        if _pg:
            _o['url'] = f'{BASE}/{_pg}'
        # cargo e redes de quem assina (14/10/2026): o cargo é o de
        # import/equipe.json ou import/opiniao.json (via AUTORES); as redes,
        # só as gravadas na Coxia para o verbete da pessoa (_redes_casa).
        if _o['@type'] == 'Person':
            _cg = (AUTORES.get(_AUTOR_SLUG.get(nome, ''), {}).get('cargo') or '').strip()
            if _cg and _cg != 'Colaborador(a)':
                _o['jobTitle'] = _cg
            _rd = _redes_casa(nome)
            if _rd:
                _o['sameAs'] = _rd
        return _o
    _partes = [x.strip() for x in autor.split(' e ')]
    _a = [_pessoa_ld(x) for x in _partes] if (len(_partes) > 1 and all(_pagina_de_quem_assina(x) for x in _partes)) else _pessoa_ld(autor)
    # O tipo diz o gênero do texto (12/10/2026): coluna, artigo e editorial
    # são OpinionNewsArticle (a seção é Opinião, como no selo da página) e a
    # crítica é ReviewNewsArticle. O resto segue NewsArticle. A crítica não
    # leva itemReviewed nem nota: o acervo não guarda o nome do espetáculo
    # separado do título, e inventar seria pior que omitir.
    if _eh_opiniao(p):
        _tipo, _secao = 'OpinionNewsArticle', 'Opinião'
    elif (p.get('cat') or '') == 'Crítica':
        _tipo, _secao = 'ReviewNewsArticle', 'Crítica'
    else:
        _tipo, _secao = 'NewsArticle', p.get('cat', '')
    dados = {
        '@context': 'https://schema.org', '@type': _tipo,
        'headline': p['title'],
        **({'alternativeHeadline': p['linhaFina']} if p.get('linhaFina') else {}),
        'description': _desc_saida(p, 200),
        'image': [img],
        'datePublished': _iso_cheio(p),
        'dateModified': _quando_mod(p),
        'author': _a if isinstance(_a, list) else [_a],
        'publisher': {'@type': 'NewsMediaOrganization', 'name': 'FOYER', 'url': f'{BASE}/',
                      'publishingPrinciples': f'{BASE}/principios.html',
                      'logo': {'@type': 'ImageObject', 'url': f'{BASE}/assets/logo/foyer-stacked-gold.png'}},
        'mainEntityOfPage': f"{BASE}/post-{p['slug']}.html",
        'inLanguage': 'pt-BR',
        'articleSection': _secao,
    }
    if _secao != p.get('cat') and p.get('cat'):
        dados['keywords'] = p['cat']
    # Matéria com vídeo do YouTube (12/10/2026): o vídeo vai descrito como
    # VideoObject, com miniatura, data e endereço do player. A data de envio
    # é a do canal quando o retrato do YouTube (import/youtube.json) conhece
    # o vídeo; senão, a da matéria. Vídeo que saiu do ar não entra.
    _vids = [i for i in _VIDEOS_MAT.get(p['slug'], []) if i not in _YT_FORA]
    if _vids:
        _iv = _vids[0]
        _quando_yt = (_YT_DATA.get(_iv) or '')[:10]
        # a miniatura grande primeiro (14/10/2026), e a hqdefault, que todo
        # vídeo tem, como segunda opção
        _mins = list(dict.fromkeys([_yt_capa(_iv), f'https://i.ytimg.com/vi/{_iv}/hqdefault.jpg']))
        dados['video'] = {
            '@type': 'VideoObject',
            'name': p['title'],
            'description': _desc_saida(p, 200) or p['title'],
            'thumbnailUrl': _mins,
            'uploadDate': (f'{_quando_yt}T09:00:00-03:00' if len(_quando_yt) == 10 else _iso_cheio(p)),
            'embedUrl': f'https://www.youtube.com/embed/{_iv}',
            'url': f'https://www.youtube.com/watch?v={_iv}',
        }
    # A trilha "FOYER › Teatro › matéria" que o Google mostra no lugar do
    # endereço cru no resultado de busca. Muda o que o leitor vê antes de
    # clicar, e não custa nada.
    _cat = (p.get('cat') or '').strip()
    _pag_cat = f"cat-{_cat_slug(_cat)}.html" if _cat else ""
    trilha = [{'@type': 'ListItem', 'position': 1, 'name': 'FOYER', 'item': f'{BASE}/'}]
    if _cat and os.path.exists(os.path.join(ROOT, _pag_cat)):
        trilha.append({'@type': 'ListItem', 'position': 2, 'name': _cat, 'item': f'{BASE}/{_pag_cat}'})
    trilha.append({'@type': 'ListItem', 'position': len(trilha) + 1, 'name': p['title'][:110]})
    migalhas = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': trilha}
    # '<' vira \u003c, como no bloco do elenco: título ou linha fina com
    # '</script>' não pode fechar o JSON-LD (auditoria de 12/10/2026, achado 84)
    _ev_ld = _ld_evento(p, img)
    return ('<script type="application/ld+json">' + _json.dumps(dados, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
            '<script type="application/ld+json">' + _json.dumps(migalhas, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
            + (('<script type="application/ld+json">' + _json.dumps(_ev_ld, ensure_ascii=False).replace('<', '\\u003c') + '</script>') if _ev_ld else ''))

# ---- Ficha de evento (14/10/2026). O Google mostra espetáculo com data e
# local em buscas de peça e de ingresso no Brasil, lendo um Event na página.
# Sai só na matéria que tem o campo evento com início, local e cidade (o
# bloco da Coxia) e temporada ainda em cartaz ou por vir: temporada encerrada
# e matéria sem local físico ficam sem ficha. O nome do espetáculo é o que
# está entre aspas no título (senão, na linha fina); sem nome confiável, não
# há ficha, porque a ficha errada é pior que nenhuma. Ingresso (offers) só
# quando a matéria traz um link de página de evento numa casa de ingressos
# (_eh_link_de_ingresso), no corpo ou nas fontes, e sem preço: o preço muda e
# a casa não o apura. Nada de organizador inventado.
# TheaterEvent só para as editorias de teatro; o resto sai como Event genérico
# (um 'Show' pode ser circo, e MusicEvent seria chute)
_TIPO_EVENTO = {'Teatro': 'TheaterEvent', 'Teatro Musical': 'TheaterEvent', 'Em Cartaz': 'TheaterEvent', 'Crítica': 'TheaterEvent'}
# A ficha só sai na matéria de palco (revisão de 14/10/2026): a editoria, ou
# uma das secundárias, tem de ser de espetáculo. Sem isso, o nome entre aspas
# no título de um explicador de cinema ("O Agente Secreto") virava um Event.
_EDITORIAS_PALCO = {'Teatro', 'Teatro Musical', 'Em Cartaz', 'Crítica', 'Show', 'Dança'}
# Casas de ingresso, pela marca no domínio. O Google exige que offers.url seja
# a página que vende o ingresso daquele evento; a regra anterior casava qualquer
# endereço com 'sympla' ou com a palavra 'ingresso' (revisão de 14/10/2026), e o
# guia do blog da Sympla, a notícia do ingresso.com e a multa do Procon à
# Sympla entravam como bilheteria.
_CASAS_DE_INGRESSO = {'sympla', 'eventim', 'ingressorapido', 'ingresso', 'ticketmaster', 'uhuu', 'blueticket', 'bileto',
                      'ticket360', 'ingressodigital', 'ingressocerto', 'clubedoingresso', 'guicheweb', 'minhaentrada',
                      'q2ingressos', 'ticketsforfun'}
_PARTE_EDITORIAL = {'blog', 'ajuda', 'help', 'suporte', 'news', 'noticias', 'institucional'}
_N_EVENTOS = [0]

def _eh_link_de_ingresso(u):
    """Página de evento numa casa de ingressos: a marca é o domínio
    (bileto.sympla.com.br sim, blog.sympla.com.br não) e o caminho tem pelo
    menos duas partes (/event/119588). A página inicial e a vitrine de um
    teatro (/teatrovivo/) vendem muitos espetáculos, não o desta matéria."""
    try:
        pu = _uq.urlparse(str(u).strip())
    except Exception:
        return False
    if pu.scheme not in ('http', 'https') or not pu.hostname:
        return False
    rotulos = pu.hostname.lower().split('.')
    while rotulos and rotulos[-1] in ('br', 'com', 'net'):
        rotulos.pop()
    if not rotulos or rotulos[-1] not in _CASAS_DE_INGRESSO or _PARTE_EDITORIAL & set(rotulos[:-1]):
        return False
    partes = [x for x in pu.path.split('/') if x]
    return len(partes) >= 2 and partes[0].lower() not in _PARTE_EDITORIAL

def _nomes_entre_aspas(txt):
    """Os trechos entre aspas (curvas ou retas) com pelo menos 2 letras, na ordem."""
    out = []
    for m in _re.findall(r'[“"]([^”“"]{2,120})[”"]', str(txt or '')):
        m = m.strip(' ,;:')   # o ponto, a exclamação e a interrogação ficam: "Meu Deus!", "A Filha da..."
        if len(m) >= 2:
            out.append(m)
    return out

def _nome_espetaculo(p, so_titulo=False):
    """O nome entre aspas (curvas ou retas) no título; depois, na linha fina."""
    for campo in (('title',) if so_titulo else ('title', 'linhaFina')):
        ns = _nomes_entre_aspas(p.get(campo))
        if ns:
            return ns[0]
    return ''

def _servico_de(p):
    """O texto do bloco Serviço da matéria (do título 'Serviço' em diante), em
    minúsculas e sem marcação; vazio quando a matéria não tem o bloco."""
    try:
        corpo = open(os.path.join(ROOT, 'import/corpo', p['slug'] + '.html')).read()
    except OSError:
        return ''
    m = _re.search(r'<(?:h[1-6]|strong|b)[^>]*>\s*servi[çc]o\b', corpo, _re.I)
    if not m:
        return ''
    return _html.unescape(_re.sub(r'<[^>]+>', ' ', corpo[m.start():])).lower()

def _link_ingresso(p):
    """Primeiro link de bilheteria da matéria: nas fontes ou nos links do corpo."""
    for u in p.get('fontes') or []:
        if isinstance(u, str) and _eh_link_de_ingresso(u):
            return u.strip()
    try:
        corpo = open(os.path.join(ROOT, 'import/corpo', p['slug'] + '.html')).read()
    except OSError:
        return ''
    for u in _re.findall(r'href="(https?://[^"]+)"', corpo):
        u = _html.unescape(u)
        if _eh_link_de_ingresso(u):
            return u
    return ''

def _ld_evento(p, img):
    ev = p.get('evento') or {}
    ini, fim = str(ev.get('inicio') or '')[:10], str(ev.get('fim') or '')[:10]
    local, cidade = str(ev.get('local') or '').strip(), str(ev.get('cidade') or '').strip()
    if not (len(ini) == 10 and local and cidade):
        return None
    if (fim or ini) < _hoje:
        return None
    if not (_EDITORIAS_PALCO & set([p.get('cat', '')] + p.get('cats', []))):
        return None
    nomes = _nomes_entre_aspas(p['title'])
    if len(nomes) >= 2:
        # dois espetáculos no título ('Puff' e 'Lavagem'): fica o que o
        # Serviço do corpo nomeia. Nomeando os dois ou nenhum, não há ficha,
        # porque o bloco evento é um só e não dá para saber de qual é.
        serv = _servico_de(p)
        nomes = [n for n in nomes if n.lower() in serv]
        if len(nomes) != 1:
            return None
    nome = nomes[0] if nomes else _nome_espetaculo(p)
    if not nome:
        return None
    tipo = next((_TIPO_EVENTO[c] for c in [p.get('cat', '')] + p.get('cats', []) if c in _TIPO_EVENTO), 'Event')
    end = {'@type': 'PostalAddress', 'addressLocality': cidade, 'addressCountry': 'BR'}
    if str(ev.get('uf') or ev.get('estado') or '').strip():
        end['addressRegion'] = str(ev.get('uf') or ev.get('estado')).strip()
    d = {'@context': 'https://schema.org', '@type': tipo, 'name': nome,
         'startDate': ini, **({'endDate': fim} if fim else {}),
         'eventStatus': 'https://schema.org/EventScheduled',
         'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
         'location': {'@type': 'Place', 'name': local, 'address': end},
         'image': [img],
         'description': p.get('linhaFina') or _desc_saida(p, 200) or p['title'],
         'url': f"{BASE}/post-{p['slug']}.html",
         'inLanguage': 'pt-BR'}
    if str(ev.get('organizador') or '').strip():
        d['organizer'] = {'@type': 'Organization', 'name': str(ev['organizador']).strip()}
    _ing = _link_ingresso(p)
    if _ing:
        d['offers'] = {'@type': 'Offer', 'url': _ing}
    _N_EVENTOS[0] += 1
    return d

def _metas_artigo(p):
    """Metas de artigo que WhatsApp, Facebook, LinkedIn e agregadores leem
    (12/10/2026): publicação, modificação, seção, autor e o texto alternativo
    da imagem. twitter:site fica de fora: a casa não tem conta no X registrada
    em fonte do repositório, e um @ inventado apontaria para outra pessoa."""
    e = lambda x: _html.escape(str(x or ''), quote=True)
    sec = 'Opinião' if _eh_opiniao(p) else (p.get('cat') or '')
    linhas = [f'<meta property="article:published_time" content="{e(_iso_cheio(p))}">',
              f'<meta property="article:modified_time" content="{e(_quando_mod(p))}">']
    if sec:
        linhas.append(f'<meta property="article:section" content="{e(sec)}">')
    for _nm in [x.strip() for x in str(p.get('author') or '').split(' e ') if x.strip()]:
        _pg = _pagina_de_quem_assina(_nm)
        linhas.append(f'<meta property="article:author" content="{e(BASE + "/" + _pg if _pg else _nm)}">')
    linhas.append(f'<meta property="og:image:alt" content="{e(p.get("legenda") or p["title"])}">')
    # a fonte do texto da matéria (Source Serif 4) só é usada aqui: o preload
    # fica só nas matérias, para a capa e as listas não baixarem 120 KB à toa
    linhas.append('<link rel="preload" href="fonts/SourceSerif4-var.woff2" as="font" type="font/woff2" crossorigin>')
    return '\n'.join(linhas) + '\n'

# ---- "Leia também" por afinidade (14/10/2026). Eram as 3 mais recentes da
# mesma editoria, o que ligava a crítica de uma peça à notícia de outra só
# porque as duas são "Teatro". Agora a ordem é por afinidade: pessoas em
# comum (o mapeamento pessoa -> matérias da Enciclopédia, já carregado em
# POR_MATERIA; quem aparece em poucas matérias pesa mais que um nome que
# está em centenas), espetáculo em comum (o nome entre aspas no título),
# editoria em comum, e a recência desempata. Fica de fora a própria matéria
# e, enquanto houver outra opção, a matéria de vídeo sem foto. Os índices
# invertidos são montados uma vez; por matéria só entram os candidatos com
# algo em comum e os 60 mais recentes de cada editoria dela, para a montagem
# não ficar mais lenta (medido em 14/10/2026: a montagem inteira foi de 7,3 s
# para 7,4 s, nas 1.918 matérias, sem contar rede).
import heapq as _heapq
_POS_MAT = {m['slug']: i for i, m in enumerate(MATERIAS)}   # MATERIAS já vem da mais nova para a mais antiga
_IDX_PESSOA, _IDX_SHOW, _IDX_CAT, _SHOW_DE = {}, {}, {}, {}
for _s, _l in POR_MATERIA.items():
    if _s not in _MAT_POR_SLUG:
        continue
    _aut = _autores_da(_s)
    for _sp in _l:
        if _sp not in _CO_FORA and _sp not in _aut:
            _IDX_PESSOA.setdefault(_sp, []).append(_s)
for _m in NOTICIAS:
    _k = _nome_espetaculo(_m, so_titulo=True).lower()
    if len(_k) >= 3:
        _SHOW_DE[_m['slug']] = _k
        _IDX_SHOW.setdefault(_k, []).append(_m['slug'])
    for _c in [_m['cat']] + _m.get('cats', []):
        if _c:
            _IDX_CAT.setdefault(_c, []).append(_m['slug'])
_UM_ANO_ATRAS = (datetime.now(timezone.utc) - __import__('datetime').timedelta(days=365)).strftime('%Y-%m-%d')

# Quem é assunto de cada matéria (revisão de 14/10/2026): as pessoas do
# mapeamento cujo nome está no título, na linha fina ou no começo do texto.
# A nota "Sobre o mesmo assunto" saía em 1.672 das 1.918 matérias, porque
# bastava um nome em comum, e um nome de listagem (programação de festival,
# elenco de serviço) ligava matérias sem assunto comum. Agora ela só sai com
# espetáculo em comum ou pessoa que é assunto das duas matérias; só nome em
# comum vira "Com nomes em comum"; sem nada em comum, "Mais de <editoria>".
def _texto_sem_acento(t):
    import unicodedata as _u3
    return _u3.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().lower()
_SUJEITOS = {}
for _s, _l in POR_MATERIA.items():
    _m = _MAT_POR_SLUG.get(_s)
    if not _m:
        continue
    _txt = _texto_sem_acento(' '.join([_m.get('title') or '', _m.get('linhaFina') or '', _m.get('desc') or '']))
    _SUJEITOS[_s] = set()
    for _sp in _l:
        _nm = _texto_sem_acento((PESSOAS.get(_sp) or {}).get('nome') or '')
        if len(_nm) >= 4 and _nm in _txt:
            _SUJEITOS[_s].add(_sp)

def _leia_tambem(p, n=3):
    """As n matérias mais afins a p (fora da Opinião) e o que a primeira delas
    tem em comum com p, que muda a nota do bloco: 'assunto' (espetáculo em
    comum ou pessoa que é assunto das duas), 'nomes' (só nome em comum) ou ''."""
    s = p['slug']
    pts, afins, elo, mesmo_show = {}, set(), {}, set()
    _aut = _autores_da(s)
    for sp in POR_MATERIA.get(s, []):
        if sp in _CO_FORA or sp in _aut:
            continue
        lst = _IDX_PESSOA.get(sp, [])
        peso = 1 + 2 * min(1.0, 12 / max(1, len(lst)))   # nome raro pesa 3; nome em centenas, pouco mais de 1
        for s2 in lst:
            pts[s2] = pts.get(s2, 0) + peso
            afins.add(s2)
            elo.setdefault(s2, set()).add(sp)
    k = _SHOW_DE.get(s)
    if k:
        for s2 in _IDX_SHOW.get(k, []):
            pts[s2] = pts.get(s2, 0) + 4
            afins.add(s2)
            mesmo_show.add(s2)
    cats = {c for c in [p['cat']] + p.get('cats', []) if c}
    for c in cats:
        for s2 in _IDX_CAT.get(c, [])[:60]:
            pts.setdefault(s2, 0)
    pts.pop(s, None)
    cand = []
    for s2, v in pts.items():
        m = _MAT_POR_SLUG.get(s2)
        if not m or _eh_opiniao(m):
            continue
        if m['cat'] in cats:
            v += 1
        elif any(c in cats for c in m.get('cats', [])):
            v += 0.5
        if (m.get('iso') or '') >= _UM_ANO_ATRAS:
            v += 0.5
        if m.get('imgDoVideo'):
            v -= 2
        cand.append((-v, _POS_MAT.get(s2, 10 ** 9), s2))
    rel = [_MAT_POR_SLUG[c[2]] for c in _heapq.nsmallest(n, cand)]
    if not rel:
        return rel, ''
    r0 = rel[0]['slug']
    if r0 in mesmo_show or (elo.get(r0, set()) & _SUJEITOS.get(s, set()) & _SUJEITOS.get(r0, set())):
        return rel, 'assunto'
    return rel, ('nomes' if r0 in afins else '')

for _i, _p in enumerate(MATERIAS):
    page('post-' + _p['slug'] + '.html', _p['title'] + ' — FOYER', _desc_saida(_p, 200), 'opiniao.html' if _eh_opiniao(_p) else 'noticias.html', post_page(_i, _p), quiet=True,
         og_img=_og_src(_p['img']) if _p['img'] else _og_tipo(_p), og_type='article', ld=_ld_materia(_p), extra=_metas_artigo(_p))
print(f'• {len(MATERIAS)} páginas de matéria' + (f' · {_N_EVENTOS[0]} com ficha de evento' if _N_EVENTOS[0] else ''))

for _asp, _aa in AUTORES.items():
    _amats = [_m for _m in MATERIAS
              if _aa['nome'] in [p.strip() for p in str(_m.get('author') or '').split(' e ')]]
    _cg = _aa['cargo'].strip()
    _adesc = f"{_aa['nome']}, {_cg[:1].lower() + _cg[1:]}" + ('' if 'foyer' in _cg.lower() else ' do FOYER') + '.'
    if (_aa.get('cobre') or '').strip():
        # 'cobre' vem da Coxia em minúscula ("estreias e temporadas..."): a frase
        # nova começa com maiúscula, como aparece no Google (12/10/2026)
        _cb = _aa['cobre'].strip().rstrip('.')
        _adesc += ' Cobre ' + _cb[:1].lower() + _cb[1:] + '.'
    elif _aa.get('colaborador') and _amats:
        _adesc = _adesc[:-1] + (f": {len(_amats)} textos assinados no acervo." if len(_amats) > 1 else ": um texto assinado no acervo.")
    page('autor-' + _asp + '.html', _aa['nome'] + ' — FOYER', _adesc,
         'sobre.html', autor_page(_asp, _aa, _amats), quiet=True, ld=_ld_autor(_asp, _aa), og_type='profile',
         og_img=(_aa.get('foto') or None))
print(f'• {len(AUTORES)} páginas de autor')

# Verbete juntado a outro (regras -> apelidos): a página antiga vira ponte
# para o verbete certo, porque ela já esteve no ar e no sitemap (vistoria de
# 06/10/2026). Fica fora do sitemap; o Google aprende o endereço novo pelo
# canonical e pelo redirecionamento.

_FORA_SITEMAP = set()
_n_pontes_enc = 0
for _apk, _apv in (_REGRAS_ENC.get('apelidos') or {}).items():
    _old, _new = _slug_enc(_apk), _slug_enc(_apv)
    if not _old or _old == _new or _old in PESSOAS or _new not in PESSOAS:
        continue
    _alvo = f'{BASE}/pessoa-{_new}.html'
    with open(os.path.join(ROOT, f'pessoa-{_old}.html'), 'w') as _fp:
        _fp.write('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
                  f'<title>{safe(PESSOAS[_new]["nome"])} — Enciclopédia FOYER</title>'
                  f'<link rel="canonical" href="{_alvo}"><meta name="robots" content="noindex">'
                  f'<meta http-equiv="refresh" content="0; url={_alvo}">'
                  f'<script>location.replace({_json.dumps(_alvo)});</script></head>'
                  f'<body><p>Este verbete fica em <a href="{_alvo}">{safe(PESSOAS[_new]["nome"])}</a>.</p></body></html>')
    _FORA_SITEMAP.add(f'pessoa-{_old}.html'); _n_pontes_enc += 1
if _n_pontes_enc:
    print(f'• {_n_pontes_enc} ponte(s) de verbete juntado')
# Verbete que saiu da Enciclopédia (limpeza, exclusão na Coxia) já esteve no
# ar: no lugar do 404, uma página que leva ao verbete que o absorveu ou à
# Enciclopédia, com canonical e noindex (auditoria de 12/10/2026: Aldir Blanc
# e mais 510 endereços davam 404).
_n_saidos = 0
for _old, _alvo_sp in (ENC.get('removidos') or {}).items():
    _arq = f'pessoa-{_old}.html'
    if not _re.fullmatch(r'[a-z0-9-]{1,80}', _old or '') or _old in PESSOAS or os.path.exists(os.path.join(ROOT, _arq)):
        continue
    if _alvo_sp and _alvo_sp in PESSOAS:
        _alvo = f'{BASE}/pessoa-{_alvo_sp}.html'
        _tit = f'{safe(PESSOAS[_alvo_sp]["nome"])} na Enciclopédia do FOYER'
        _txt = f'Este verbete agora fica em <a href="{_alvo}">{safe(PESSOAS[_alvo_sp]["nome"])}</a>.'
    else:
        _alvo, _tit = f'{BASE}/enciclopedia.html', 'Enciclopédia do FOYER'
        _txt = f'Este verbete saiu da Enciclopédia. Procure o nome na <a href="{_alvo}">Enciclopédia do FOYER</a>.'
    with open(os.path.join(ROOT, _arq), 'w') as _fp:
        _fp.write('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
                  f'<title>{_tit}</title>'
                  f'<link rel="canonical" href="{_alvo}"><meta name="robots" content="noindex">'
                  f'<meta http-equiv="refresh" content="0; url={_alvo}">'
                  f'<script>location.replace({_json.dumps(_alvo)});</script></head>'
                  f'<body><p>{_txt}</p></body></html>')
    _FORA_SITEMAP.add(_arq); _n_saidos += 1
if _n_saidos:
    print(f'• {_n_saidos} verbete(s) que saíram levam à Enciclopédia ou ao verbete certo')
for _sp, _pp in PESSOAS.items():
    # verbete só com nome e até dois links, sem bio, sem foto e sem episódio:
    # existe e é linkado, mas não vai ao Google nem ao sitemap até ganhar
    # corpo (bio ou foto na Coxia, ou uma aparição nova). Vistoria de 06/10/2026.
    # Episódio em que o nome só é mencionado na descrição conta como aparição
    # comum; só convidado e apresentador seguram o verbete no índice
    # (auditoria de 10/10/2026).
    #   Auditoria de 12/10/2026: verbete sem prova de que é gente (sem
    # 'confirmada': nem ofício no texto, nem Wikipédia, nem ajuste na Coxia)
    # também fica fora do Google e do sitemap. Eram 611 indexados, entre eles
    # "Piso Terraço", "Cota de Tela" e "Nova Zelândia". Segue no ar e linkado;
    # entra no índice quando a redação confirmar na Coxia.
    _magro = ((not _pp.get('bio') and not _pp.get('foto')
               and not any(a.get('tipo') == 'episodio' and a.get('papel') != 'mencionado'
                           for a in _pp.get('aparicoes', []))
               and len(_pp.get('aparicoes', [])) <= 2)
              or not _pp.get('confirmada')
              # auditoria de SEO de 21/11/2026: menos de duas matérias ou
              # programas de verdade (sem contar foto e citação no episódio)
              # ainda não é conteúdo próprio do FOYER; fica fora do Google
              # até ganhar a segunda aparição
              or len({a['url'] for a in _pp.get('aparicoes', [])
                      if a.get('papel') not in ('foto', 'mencionado')}) < 2)
    if _magro:
        _FORA_SITEMAP.add('pessoa-' + _sp + '.html')
    _d = _abertura_foyer(_pp) or (_pp.get('bio') or '').split('. ')[0]
    if len(_d) > 180:  # corta em palavra inteira e sem conectivo solto no fim ("a voz de Portugal e .")
        _d = _d[:180].rsplit(' ', 1)[0].rstrip(' ,;:')
        while _d.split(' ')[-1].lower() in ('e', 'de', 'da', 'do', 'das', 'dos', 'a', 'o', 'as', 'os', 'em', 'no', 'na', 'com', 'por', 'que', 'um', 'uma', 'ou', 'como', 'para', 'pelo', 'pela'):
            _d = _d.rsplit(' ', 1)[0].rstrip(' ,;:')
        _d += '…'
    elif _d and not _d.endswith('.'):
        _d += '.'
    page('pessoa-' + _sp + '.html', _pp['nome'] + (' — ' + _re.sub(r'\s*\([^)]*\d{4}[^)]*\)\s*$', '', _pp['funcao']) if _pp.get('funcao') else '') + ' — Enciclopédia FOYER',
         (_d + ' ' if _d else '') + f"{_pp['nome']} na Enciclopédia do FOYER: matérias, programas e com quem aparece.",
         'enciclopedia.html', pessoa_page(_sp, _pp), quiet=True,
         og_img=_foto_og(_pp),
         og_type='profile', ld=_ld_pessoa(_sp, _pp), robots=('noindex,follow' if _magro else ''))
print(f'• {len(PESSOAS)} verbetes de pessoa')
with open(os.path.join(ROOT, 'assets/pessoas-index.json'), 'w') as _f:
    # 'c' sem os créditos de foto e 'p' com a cópia local da foto quando há
    # (12/10/2026)
    _json.dump([{'n': _pp['nome'], 'u': 'pessoa-' + _sp + '.html', 'c': _n_cit(_pp),
                 'f': _pp.get('funcao', ''),
                 'p': (((_foto_local(_pp['foto']) or {}).get(120) or _foto_wm(_pp['foto'], 120)) if _pp['foto'].startswith('http')
                       else wiximg(_pp['foto'], 160, 160)) if _pp.get('foto') else '',
                 'd': _pp.get('primeira', ''), 'l': _pp.get('ultima', '')}
                for _sp, _pp in _top_pessoas], _f, ensure_ascii=False)

for _ed in ED_PUB:
    _cap = _ed.get('capa', {})
    page(f'revista-ed-{_ed.get("numero")}.html',
         f'A Revista do FOYER — Nº {_ed.get("numero")}',
         (_cap.get('manchete') or _ed.get('titulo', 'Edição da Revista do FOYER'))[:200],
         'revista.html', edicao_page(_ed), quiet=True,
         og_img=_cap.get('img') or None)
if ED_PUB:
    print(f'• {len(ED_PUB)} edição(ões) da revista no ar')

# prova de gráfica: edição ainda em rascunho ganha uma página escondida
# (noindex, fora do sitemap e da estante) para o chefe folhear ANTES de
# publicar, pelo botão "Folhear a edição" da Coxia. A prova mostra a última
# versão salva e some sozinha quando a edição é publicada.
_PROVA_SELO = ('<div style="position:fixed;left:14px;bottom:14px;z-index:9999;pointer-events:none;'
               'background:#8E1B10;color:#E9C46A;font:700 11px/1.4 ui-monospace,monospace;'
               'letter-spacing:.18em;text-transform:uppercase;padding:9px 14px;'
               'box-shadow:0 6px 18px rgba(0,0,0,.35)">Prova de gr&aacute;fica &middot; edi&ccedil;&atilde;o n&atilde;o publicada</div>')
for _ed in EDICOES:
    if _ed.get('status') == 'publicada' or not _ed.get('numero'):
        continue
    _pf = f'revista-prova-{_ed.get("numero")}.html'
    try:
        page(_pf, f'PROVA — Revista do FOYER Nº {_ed.get("numero")}',
             'Prova de gráfica: edição ainda não publicada.', 'revista.html',
             edicao_page(_ed), quiet=True)
        with open(os.path.join(ROOT, _pf)) as _f:
            _ph = _f.read()
        _ph = _ph.replace('</head>', '<meta name="robots" content="noindex,nofollow"></head>', 1)
        _ph = _ph.replace('</body>', _PROVA_SELO + '</body>', 1)
        with open(os.path.join(ROOT, _pf), 'w') as _f:
            _f.write(_ph)
        print(f'• prova de gráfica: revista-prova-{_ed.get("numero")}.html (rascunho)')
    except Exception as _exc:
        print(f'  AVISO: prova da edição {_ed.get("numero")} não gerada: {_exc}')
# some toda prova cuja edição não é mais rascunho: publicada OU apagada
_provas_validas = {f'revista-prova-{_e.get("numero")}.html'
                   for _e in EDICOES if _e.get('status') != 'publicada' and _e.get('numero')}
for _fn in os.listdir(ROOT):
    if _fn.startswith('revista-prova-') and _fn.endswith('.html') and _fn not in _provas_validas:
        os.remove(os.path.join(ROOT, _fn))

# coxia: página sem nav de seções (área restrita) — cabeçalho mínimo
coxia_html = (head('Coxia — FOYER', 'Área restrita da redação do Foyer.')
              .replace('</head>', '<meta name="robots" content="noindex,nofollow"></head>')
              .replace('href="manifest.webmanifest"', 'href="manifest-coxia.webmanifest"')
              .replace('rel="apple-touch-icon" href="assets/logo/pwa-192.png"',
                       'rel="apple-touch-icon" href="assets/logo/pwa-coxia-192.png"')
              + '\n' + coxia_body.replace('__TOTAL__', str(len(MATERIAS)))
                                  .replace('__VERSAO_COXIA__', _dtmod.datetime.now().strftime('%Y%m%d-%H%M%S'))
                                  .replace('__FOYER_CDN__', CDN) + '\n'
              + '<script src="assets/artes.js"></script>\n'
              + '<script src="assets/site.js"></script></body>\n</html>\n')
# a Coxia mora em /coxia/ (escopo próprio de aplicativo, separado do app do site);
# o <base href="../"> mantém todos os caminhos relativos funcionando
coxia_html = coxia_html.replace('<head>', '<head>\n<base href="../">', 1)
os.makedirs(os.path.join(ROOT, 'coxia'), exist_ok=True)
with open(os.path.join(ROOT, 'coxia/index.html'), 'w') as f:
    f.write(coxia_html)
# o endereço antigo segue vivo, redirecionando
with open(os.path.join(ROOT, 'coxia.html'), 'w') as f:
    f.write('<!DOCTYPE html>\n<html lang="pt-BR"><head><meta charset="UTF-8">'
            '<meta name="robots" content="noindex,nofollow">'
            '<meta http-equiv="refresh" content="0; url=coxia/">'
            '<script>location.replace("coxia/");</script>'
            '<title>Coxia — FOYER</title></head>'
            '<body><p><a href="coxia/">Entrar na Coxia</a></p></body></html>\n')
print('•', 'coxia/index.html', len(coxia_html)//1024, 'KB')

# ------------------------------------------------------------------ SALVA-VIDAS
# O ACERVO DO WIX ESTÁ NO GOOGLE E CONTINUA CHEGANDO GENTE POR ELE.
# As pontes logo abaixo cobrem as 1.531 matérias importadas. Mas o índice do
# Google guarda endereço que nós não temos: post apagado no Wix antes da
# migração, endereço cortado, variação de acento, link colado torto em rede
# social. Em 04/08/2026 o Pedro clicou num resultado antigo e caiu no 404 —
# leitor perdido e autoridade jogada fora.
#
# Então a página de erro deixou de ser um beco: ela procura sozinha. Pega o
# último pedaço do endereço, tira acento e pontuação e consulta o mapa
# assets/pontes.json. Se bater, leva direto para a matéria. Se não bater,
# mostra as matérias mais parecidas em vez de dar de ombros.
#
# O mapa é carregado SÓ aqui, quando alguém erra o caminho — não pesa em
# nenhuma outra página do site.
import unicodedata as _unicodedata
_pontes_lista, _pontes_mapa, _pontes_idx = [], {}, {}

def _chave_ponte(s):
    """Mesmo amassado que o JavaScript faz: sem acento, sem pontuação, minúsculo."""
    s = _uq.unquote(str(s or ''))
    s = _unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if _unicodedata.category(c) != 'Mn').lower()
    s = _re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s

for _m in MATERIAS:
    _arq = f'post-{_m["slug"]}.html'
    if _arq not in _pontes_idx:
        _pontes_idx[_arq] = len(_pontes_lista)
        _pontes_lista.append([_arq, _m.get('title') or ''])
    _i = _pontes_idx[_arq]
    _chaves = {_chave_ponte(_m['slug'])}
    _u = _m.get('url') or ''
    if '/post/' in _u:
        _chaves.add(_chave_ponte(_u.split('/post/')[1].strip('/')))
    for _c in _chaves:
        if _c:
            _pontes_mapa.setdefault(_c, _i)

os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
with open(os.path.join(ROOT, 'assets/pontes.json'), 'w') as _fp:
    _json.dump({'p': _pontes_lista, 'm': _pontes_mapa}, _fp,
               ensure_ascii=False, separators=(',', ':'))
print(f'• salva-vidas do 404: {len(_pontes_mapa)} endereços conhecidos '
      f'para {len(_pontes_lista)} matérias')

nf_body = band('Erro 404', 'Esta página saiu de cartaz', 'O endereço não existe — mas o espetáculo continua') + '''
<main id="conteudo" class="wrap" style="padding-bottom:40px">
  <div id="nf-busca" class="nf-busca" hidden>
    <p class="nf-status">Procurando esta matéria no acervo…</p>
    <div id="nf-lista"></div>
  </div>
  <form class="ency-search" role="search" aria-label="Buscar no acervo" action="/busca.html" style="border-top:var(--b); margin-top:28px">
    <input type="search" name="q" placeholder="Procure pelo título, artista ou teatro" aria-label="Buscar no acervo">
    <button type="submit">Buscar</button>
  </form>
  <div class="filters" style="padding-top:28px">
    <a href="/" class="on">← Voltar à capa</a>
    <a href="/noticias.html">Notícias</a>
    <a href="/busca.html">Buscar no acervo</a>
  </div>
</main>
<script>
(function(){
  var caixa = document.getElementById('nf-busca');
  var lista = document.getElementById('nf-lista');
  var status = caixa && caixa.querySelector('.nf-status');
  if(!caixa) return;

  function amassa(s){
    try{ s = decodeURIComponent(s); }catch(e){}
    return String(s || '').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')
      .toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'');
  }
  var pedacos = location.pathname.split('/').filter(Boolean);
  var alvo = amassa(pedacos[pedacos.length-1] || '').replace(/-?(html|htm|php|index)$/,'');
  if(!alvo || alvo.length < 4) return;

  caixa.hidden = false;
  fetch('/assets/pontes.json').then(function(r){ return r.json(); }).then(function(d){
    var i = d.m[alvo];
    if(i === undefined){
      // endereço cortado pela metade (acontece muito em link colado): tenta
      // achar uma chave que comece igual, desde que seja a única candidata
      var pref = Object.keys(d.m).filter(function(k){
        return k.indexOf(alvo) === 0 || alvo.indexOf(k) === 0; });
      if(pref.length === 1) i = d.m[pref[0]];
    }
    if(i !== undefined){
      status.textContent = 'Achei. Levando você para a matéria…';
      location.replace('/' + d.p[i][0]);
      return;
    }
    // não achou o endereço: oferece as matérias mais parecidas
    var termos = alvo.split('-').filter(function(t){ return t.length > 3; });
    if(!termos.length){ caixa.hidden = true; return; }
    var nota = {};
    for(var k in d.m){
      var n = 0;
      for(var j=0;j<termos.length;j++) if(k.indexOf(termos[j]) >= 0) n++;
      if(n){ var p = d.m[k]; if(!nota[p] || nota[p] < n) nota[p] = n; }
    }
    var top = Object.keys(nota).sort(function(a,b){ return nota[b]-nota[a]; }).slice(0,5);
    if(!top.length || nota[top[0]] < 2){ caixa.hidden = true; return; }
    status.textContent = 'Não achei esse endereço. Talvez seja uma destas:';
    lista.innerHTML = top.map(function(p){
      return '<a class="nf-item" href="/' + d.p[p][0] + '">' +
             d.p[p][1].replace(/[<>&]/g, function(c){
               return {'<':'&lt;','>':'&gt;','&':'&amp;'}[c]; }) + '</a>';
    }).join('');
  }).catch(function(){ caixa.hidden = true; });
})();
</script>
'''
page('404.html', 'Página não encontrada — FOYER', 'Página não encontrada no FOYER.', '', nf_body)

# O 404 é servido em QUALQUER endereço errado, inclusive fundo de pasta
# (/post/nome-da-materia/). Com caminho relativo, o navegador ia buscar o CSS
# em /post/nome-da-materia/assets/site.css e não achava nada: a página abria
# crua, sem estilo, com as imagens quebradas — foi exatamente o que o Pedro
# viu. Aqui todo caminho de dentro de casa vira absoluto, começando na raiz.
_nf_arq = os.path.join(ROOT, '404.html')
_nf = open(_nf_arq).read()
_nf = _re.sub(
    r'(\s(?:href|src)=")(?!https?:|//|/|#|mailto:|tel:|data:|javascript:)([^"]+)"',
    lambda m: m.group(1) + '/' + m.group(2) + '"', _nf)
open(_nf_arq, 'w').write(_nf)

import glob as _g

# Verbetes sem nenhum link de outra página (12/10/2026, auditoria): estavam no
# sitemap, mas o leitor e o Google só chegavam a eles pela busca em
# JavaScript. Depois de tudo gravado, o build procura quem ficou sem link e
# lista esses nomes no pé do índice da Enciclopédia, em ordem alfabética.
def _liga_verbetes_orfaos():
    _ref = _re.compile(r'href="pessoa-([a-z0-9-]+)\.html"')
    ligados = set()
    for _fn in _g.glob(os.path.join(ROOT, '*.html')):
        _b = os.path.basename(_fn)
        try:
            with open(_fn, encoding='utf-8') as _fh:
                for _sp in _ref.findall(_fh.read()):
                    if 'pessoa-' + _sp + '.html' != _b:
                        ligados.add(_sp)
        except OSError:
            pass
    orfaos = sorted((sp for sp in PESSOAS
                     if sp not in ligados and 'pessoa-' + sp + '.html' not in _FORA_SITEMAP
                     and os.path.exists(os.path.join(ROOT, 'pessoa-' + sp + '.html'))),
                    key=lambda sp: _slug_enc(PESSOAS[sp]['nome']))
    if not orfaos:
        return 0
    _arq = os.path.join(ROOT, 'enciclopedia.html')
    _h = open(_arq, encoding='utf-8').read()
    _bloco = ('<section style="padding:10px 0 34px"><div class="sec-head"><h2>Mais verbetes</h2>'
              '<span class="note">nomes que ainda não aparecem nas listas acima</span></div><p class="meta-l" style="display:block;line-height:2">'
              + ' · '.join(f'<a href="pessoa-{sp}.html">{_rvesc(PESSOAS[sp]["nome"])}</a>' for sp in orfaos)
              + '</p></section>\n')
    if '</main>' in _h:
        _h = _h.replace('</main>', _bloco + '</main>', 1)
        open(_arq, 'w', encoding='utf-8').write(_h)
        return len(orfaos)
    return 0
_n_orf = _liga_verbetes_orfaos()
if _n_orf:
    print(f'• {_n_orf} verbete(s) sem link ganharam lugar no índice da Enciclopédia')

urls = sorted(os.path.basename(f) for f in _g.glob(os.path.join(ROOT, '*.html'))
              # busca e descadastrar: ferramentas com noindex; cat-em-cartaz: o
              # filtro saiu do menu em 12/08/2026 e a página ficou sem link de
              # nenhuma outra (12/10/2026)
              if os.path.basename(f) not in ('coxia.html', '404.html', 'cat-artigo-de-opiniao.html', 'cat-artigo-de-opiniao-p2.html', 'assine.html', 'em-cartaz.html', 'midia-kit.html',
                                             'busca.html', 'descadastrar.html')
              and not os.path.basename(f).startswith('cat-em-cartaz')
              and os.path.basename(f) not in _FORA_SITEMAP
              and os.path.basename(f) not in _OP_VAZIAS
              and not os.path.basename(f).startswith('revista-prova-')
              # páginas 2, 3... das listas saem do sitemap (auditoria de SEO de
              # 21/11/2026): continuam no ar e o Google as acha pelos links
              and not _re.search(r'-p\d+\.html$', os.path.basename(f)))
# apelidos e grafias juntadas (regras -> apelidos) entram na busca: quem digita
# "Zé Celso" acha as matérias de José Celso Martinez Corrêa
_ALIAS_DE = {}
for _apk, _apv in (_REGRAS_ENC.get('apelidos') or {}).items():
    _ALIAS_DE.setdefault(_slug_enc(_apv), []).append(_apk)
_ALIAS_DE = {k: ', '.join(dict.fromkeys(v)) for k, v in _ALIAS_DE.items()}
with open(os.path.join(ROOT, 'assets/busca-index.json'), 'w') as f:
    # 'p': quem aparece na matéria (vistoria de 06/10/2026: "Zé Celso" só achava
    # a matéria com o nome no título). Seções fixas entram como entradas da busca.
    # 'd' (12/10/2026): a data da matéria, que a busca mostra no resultado
    _json.dump([dict({'t': _p['title'], 'c': _p.get('cat', ''), 'a': _p.get('author', ''),
                      'u': 'post-' + _p['slug'] + '.html', 'd': (_p.get('iso') or '')[:10]},
                     **({'p': ' · '.join(PESSOAS[_q]['nome'] + (f' ({_ALIAS_DE.get(_q)})' if _ALIAS_DE.get(_q) else '')
                                         for _q in POR_MATERIA.get(_p['slug'], []) if _q in PESSOAS)}
                        if POR_MATERIA.get(_p['slug']) else {}))
                for _p in MATERIAS]
               + [{'t': _pp['nome'], 'c': 'Enciclopédia', 'u': 'pessoa-' + _sp + '.html'}
                  for _sp, _pp in _top_pessoas]
               + [{'t': _t, 'c': 'Seção', 'u': _u} for _t, _u in (
                   ('Agenda', 'agenda.html'), ('Revista FOYER', 'revista.html'), ('Programas', 'programas.html'),
                   ('Enciclopédia', 'enciclopedia.html'), ('Opinião', 'opiniao.html'), ('Crítica', 'critica.html'),
                   ('Notícias', 'noticias.html'))], f, ensure_ascii=False)
print(f'busca: {len(MATERIAS)} matérias indexadas')

# dias de Brasília, como a data que a matéria mostra (auditoria de 10/10/2026)
_hoje_sm = _dia_brasilia(datetime.now(timezone.utc).isoformat())
_mod = {'post-' + p['slug'] + '.html': (_dia_brasilia(_quando_mod(p)) or _hoje_sm)
        for p in MATERIAS}
# Datas reais também para verbetes, autores, editorias e edições da revista
# (05/10/2026): tudo sem data ganhava a data de hoje a cada publicação, e o
# Google aprende a ignorar um lastmod que muda sempre.
for _sp, _pp in PESSOAS.items():
    if _pp.get('ultima'):
        _mod['pessoa-' + _sp + '.html'] = _pp['ultima'][:10]
for _asp, _aa in AUTORES.items():
    _ds = [m.get('iso', '') for m in MATERIAS if _aa['nome'] in [x.strip() for x in str(m.get('author') or '').split(' e ')]]
    if any(_ds):
        _mod['autor-' + _asp + '.html'] = max(d for d in _ds if d)[:10]
_por_cat = {}
for _m in MATERIAS:
    for _c in set([_m.get('cat', '')] + list(_m.get('cats') or [])):
        if _c and _m.get('iso') and _m['iso'] > _por_cat.get(_c, ''):
            _por_cat[_c] = _m['iso']
for _c, _d in _por_cat.items():
    _mod['cat-' + _cat_slug(_c) + '.html'] = _d[:10]
for _ed in ED_PUB:
    _de = str(_ed.get('dataEdicao') or '')
    if _re.match(r'^\d{4}-\d{2}-\d{2}', _de) and _ed.get('numero'):
        _mod[f"revista-ed-{_ed['numero']}.html"] = _de[:10]
with open(os.path.join(ROOT, 'sitemap.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        loc = BASE + '/' + ('' if u == 'index.html' else u)
        f.write(f'<url><loc>{loc}</loc><lastmod>{_mod.get(u, _hoje_sm)}</lastmod></url>\n')
    f.write('</urlset>\n')

# sitemap de notícias (Google News): matérias das últimas 48 HORAS de verdade.
# O corte era por DIA, e dia não é hora: uma matéria de anteontem às 7h da
# manhã tem 65 horas e entrava assim mesmo. O Google descarta o que passa de
# 48h, então cada uma dessas gastava uma linha à toa e sujava o arquivo.
# Quando há hora registrada (as da Coxia têm), a conta é feita com ela;
# quando só há a data (as do acervo antigo), vale a data.
_agora_utc = datetime.now(timezone.utc)
# sem hora registrada, o mais tarde que a matéria pode ser é meia-noite de
# ontem — 48h no pior caso. Usar anteontem deixaria passar até 72h.
# O dia é o de Brasília, o mesmo da data da matéria (auditoria de 10/10/2026).
_corte_dia = _dia_brasilia((_agora_utc - __import__('datetime').timedelta(days=1)).isoformat())

def _fresca(p):
    cheia = p.get('isoFull') or ''
    if cheia:
        try:
            d = datetime.fromisoformat(cheia)
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            return (_agora_utc - d).total_seconds() <= 48 * 3600
        except Exception:
            pass
    return (p.get('iso') or '') >= _corte_dia

_news = [p for p in MATERIAS if _fresca(p)]
with open(os.path.join(ROOT, 'sitemap-news.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n')
    for p in _news:
        f.write('<url><loc>' + BASE + '/post-' + p['slug'] + '.html</loc>'
                '<news:news><news:publication><news:name>FOYER</news:name>'
                '<news:language>pt</news:language></news:publication>'
                '<news:publication_date>' + (_iso_cheio(p) or _hoje_sm) + '</news:publication_date>'
                '<news:title>' + _html.escape(p['title']) + '</news:title></news:news></url>\n')
    f.write('</urlset>\n')
from email.utils import format_datetime as _fmt822
# O feed (12/10/2026): a data de quem só tem o dia segue a mesma convenção
# do JSON-LD (9h de Brasília; antes era 9h em UTC); o canal ganhou
# atom:link rel=self, lastBuildDate (a data da matéria mais nova, para o
# arquivo não mudar à toa) e a imagem da casa, que os leitores de RSS mostram.
_itens_feed, _datas_feed = [], []
for p in MATERIAS[:30]:
    try:
        _dt = datetime.fromisoformat(_iso_cheio(p))
        _pub = _fmt822(_dt)
        _datas_feed.append(_dt)
    except Exception:
        _pub = ''
    _itens_feed.append('<item><title>' + _html.escape(p['title']) + '</title>'
            '<link>' + BASE + '/post-' + p['slug'] + '.html</link>'
            '<guid>' + BASE + '/post-' + p['slug'] + '.html</guid>'
            '<description>' + _html.escape(_desc_saida(p, 220)) + '</description>'
            '<category>' + _html.escape('Opinião' if _eh_opiniao(p) else p.get('cat', '')) + '</category>'
            + (('<dc:creator>' + _html.escape(p['author']) + '</dc:creator>') if p.get('author') else '')
            + (f'<pubDate>{_pub}</pubDate>' if _pub else '')
            # a foto da matéria vai no feed (leitores de RSS, Google Discover) — 05/10/2026
            + (('<media:content url="' + _html.escape((lambda u: u if u.startswith('http') else BASE + '/' + u)(_og_src(p['img'])), quote=True) + '" medium="image"/>') if p.get('img') else '')
            + '</item>\n')

def _feed_xml(arquivo):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
            '<title>FOYER</title><link>' + BASE + '/</link>'
            '<description>Jornalismo de teatro, música e cultura</description>'
            '<language>pt-BR</language>'
            f'<atom:link href="{BASE}/{arquivo}" rel="self" type="application/rss+xml"/>'
            + (f'<lastBuildDate>{_fmt822(max(_datas_feed))}</lastBuildDate>' if _datas_feed else '')
            + f'<image><url>{BASE}/assets/logo/foyer-icon.png</url><title>FOYER</title><link>{BASE}/</link></image>\n'
            + ''.join(_itens_feed) + '</channel></rss>\n')

with open(os.path.join(ROOT, 'feed.xml'), 'w') as f:
    f.write(_feed_xml('feed.xml'))

# O site da Wix servia o mesmo feed em /blog-feed.xml, e é esse endereço que
# está guardado em quem assinou o RSS de lá. Depois da virada do domínio, ele
# precisa continuar respondendo — com as matérias de hoje, não com a cópia
# congelada de julho que estava parada aqui.
import shutil as _shutil
# (12/10/2026) o mesmo conteúdo, com o atom:link self apontando para ele mesmo
with open(os.path.join(ROOT, 'blog-feed.xml'), 'w') as f:
    f.write(_feed_xml('blog-feed.xml'))

# 12/10/2026 (auditoria, achado 2): import/corpo/ guarda só o miolo das
# matérias, sem cabeçalho nem canonical, para a Coxia abrir na edição. Não pode
# ser indexado como cópia da matéria. Não bloqueia /import/ inteiro porque o
# anuncie.html lê import/anuncios/site.json ao montar a página.
with open(os.path.join(ROOT, 'robots.txt'), 'w') as f:
    f.write(f'User-agent: *\nAllow: /\nDisallow: /coxia.html\nDisallow: /coxia/\nDisallow: /import/corpo/\n\n'
            f'Sitemap: {BASE}/sitemap.xml\nSitemap: {BASE}/sitemap-news.xml\n')
print(f'sitemap: {len(urls)} URLs · news: {len(_news)} matéria(s) recentes')

# ---------------------------------------------------------------- PONTES DO WIX
# Os endereços antigos (foyer.digital/post/<slug-com-acentos>) seguem indexados
# no Google e espalhados pela internet. Quando o domínio apontar para cá, cada
# um deles precisa levar o leitor (e o Google) à matéria nova: página-ponte com
# redirecionamento imediato + canonical.
#
# SEM noindex, de propósito. A ponte tinha as duas marcas ao mesmo tempo, e o
# próprio Google avisa para não misturar: o canonical diz "a página de valor é
# aquela ali", e o noindex diz "não indexe". Juntas, o noindex pode escorregar
# para o destino — e o destino são as 1.531 matérias que carregam toda a
# autoridade que o site juntou desde 2023. O canonical sozinho já impede a
# ponte de aparecer na busca, e o redirecionamento imediato faz o Google
# tratá-la como mudança de endereço, que é o que ela é.
# UMA PONTE PARA CADA GRAFIA, NÃO SÓ PARA A EXATA (Pedro, 04/08/2026).
# A primeira versão só criava a ponte do endereço tal como estava no Wix, com
# acento. Quem chegava por /post/...-sergio-cardoso (sem acento) batia num 404,
# e o site respondia ao Google "esta página não existe" — jogando fora a
# autoridade de um endereço que É nosso. Agora cada matéria ganha uma ponte
# para cada grafia previsível:
#   • o endereço do Wix como estava (com acento)
#   • o mesmo sem acento nem pontuação
#   • o endereço novo da matéria, caso alguém o cole depois de /post/
# Todas são páginas de verdade, com redirecionamento e canonical — para o
# Google isso é mudança de endereço, não erro. O salva-vidas em JavaScript
# continua na página de erro, mas agora só para o que não dá para prever:
# endereço cortado no meio, letra maiúscula, post que sumiu antes da migração.
import urllib.parse as _up
_n_pontes, _n_extra, _feitas = 0, 0, set()
for _m in MATERIAS:
    _alvo = f'{BASE}/post-{_m["slug"]}.html'
    _grafias = []
    _u = _m.get('url') or ''
    if '/post/' in _u:
        _ws = _up.unquote(_u.split('/post/')[1]).strip('/')
        if _ws and '/' not in _ws:
            _grafias.append(_ws)
    _grafias.append(_m['slug'])
    for _g_ in list(_grafias):
        _k = _chave_ponte(_g_)
        if _k and _k not in _grafias:
            _grafias.append(_k)
    for _i_, _ws in enumerate(_grafias):
        if not _ws or _ws in _feitas:
            continue
        _feitas.add(_ws)
        _dirp = os.path.join(ROOT, 'post', _ws)
        os.makedirs(_dirp, exist_ok=True)
        with open(os.path.join(_dirp, 'index.html'), 'w') as _fp:
            _fp.write(f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>{safe(_m['title'])} — FOYER</title>
<link rel="canonical" href="{_alvo}">
<meta http-equiv="refresh" content="0; url={_alvo}">
<script>location.replace({_json.dumps(_alvo)});</script>
</head>
<body>
<p>Esta matéria mudou de endereço: <a href="{_alvo}">{safe(_m['title'])}</a></p>
</body>
</html>
''')
        if _i_ == 0 and '/post/' in _u:
            _n_pontes += 1
        else:
            _n_extra += 1
print(f'• {_n_pontes} pontes dos endereços antigos do Wix em /post/ '
      f'(+ {_n_extra} grafias alternativas: sem acento e endereço novo)')

# ---- PONTES DAS SEÇÕES DO SITE ANTIGO (11/08/2026) -------------------------
# As pontes acima cobrem as matérias, mas o Google também guardou as PÁGINAS
# do site do Wix — /equipe, /quem-somos, /teatro… — e elas apareciam nos
# resultados levando direto ao 404 (foi o print do Pedro, com os atalhos da
# busca "foyer digital" todos quebrados). Cada endereço antigo ganha uma
# ponte para a página nova equivalente. Ponte a mais não faz mal; a menos, faz.
_SECOES_WIX = {
    # confirmadas no índice do Google
    'equipe': 'sobre.html',
    # prováveis páginas e apelidos do site antigo
    'quem-somos': 'sobre.html', 'quemsomos': 'sobre.html', 'sobre-1': 'sobre.html',
    'teatro': 'cat-teatro.html', 'teatro-musical': 'cat-teatro-musical.html',
    'musicais': 'cat-teatro-musical.html', 'cinema': 'cat-cinema.html',
    'musica': 'cat-musica.html', 'danca': 'cat-danca.html',
    'criticas': 'critica.html', 'resenhas': 'critica.html',
    'eventos': 'agenda.html', 'agenda-cultural': 'agenda.html',
    'blog': 'noticias.html', 'materias': 'noticias.html',
    'programa': 'programas.html', 'entrevista': 'entrevistas.html',
}
# o post institucional de boas-vindas do Wix não virou matéria do acervo,
# então não tem ponte automática; os jeitos prováveis de escrever entram à mão
for _bv in ('bem-vindo-a-ao-foyer', 'bem-vindoa-ao-foyer', 'bem-vindo-ao-foyer'):
    if _bv not in _feitas:
        _SECOES_WIX['post/' + _bv] = 'sobre.html'
# as categorias do blog do Wix (/blog/categories/<nome>) apontam para as
# páginas de editoria novas
for _cw, _dw in (('teatro', 'cat-teatro.html'), ('teatro-musical', 'cat-teatro-musical.html'),
                 ('cinema', 'cat-cinema.html'), ('musica', 'cat-musica.html'),
                 ('noticias', 'noticias.html'), ('critica', 'critica.html')):
    _SECOES_WIX['blog/categories/' + _cw] = _dw
_n_sec = 0
for _cam, _dest in _SECOES_WIX.items():
    if not os.path.exists(os.path.join(ROOT, _dest)):
        continue  # destino ainda não existe neste build: melhor sem ponte que ponte cega
    _alvo = f'{BASE}/{_dest}'
    _dirp = os.path.join(ROOT, _cam)
    os.makedirs(_dirp, exist_ok=True)
    with open(os.path.join(_dirp, 'index.html'), 'w') as _fp:
        _fp.write(f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>FOYER</title>
<link rel="canonical" href="{_alvo}">
<meta http-equiv="refresh" content="0; url={_alvo}">
<script>location.replace({_json.dumps(_alvo)});</script>
</head>
<body>
<p>Esta página mudou de endereço: <a href="{_alvo}">foyer.digital</a></p>
</body>
</html>
''')
    _n_sec += 1
print(f'• {_n_sec} pontes das seções do site antigo (/equipe, /teatro, /blog/categories/…)')
if _THUMB_FEITAS[0]:
    print(f'• {_THUMB_FEITAS[0]} miniatura(s) de foto geradas em assets/thumbs/')
# Faxina das miniaturas (15/10/2026): a pasta vem do cache do GitHub Actions
# de publicação em publicação. Quando a qualidade mudou (q75 -> q82), as
# antigas ficariam lá para sempre, e o site passaria de 1 GB, o limite do
# GitHub Pages. Sai toda miniatura de foto que esta montagem não usou; as
# subpastas (fotos dos verbetes) e os .json de cache não são tocados.
_thumbs_usadas = {os.path.basename(v) for v in _THUMB_CACHE.values() if str(v).startswith('assets/thumbs/')}
_thumbs_dir = os.path.join(ROOT, 'assets/thumbs')
_thumbs_fora = 0
if os.path.isdir(_thumbs_dir) and _thumbs_usadas:
    for _nm in os.listdir(_thumbs_dir):
        if _nm.endswith('.webp') and _nm not in _thumbs_usadas:
            try:
                os.remove(os.path.join(_thumbs_dir, _nm)); _thumbs_fora += 1
            except OSError:
                pass
if _thumbs_fora:
    print(f'• {_thumbs_fora} miniatura(s) que ninguém usa mais apagadas de assets/thumbs/')
print(f'• fotos dos verbetes: {_PESSOA_FOTO_BAIXADAS[0]} copiada(s) da Wikimedia nesta montagem, '
      f'{_PESSOA_FOTO_BAIXADAS[1]} falha(s); {sum(1 for v in _PESSOA_FOTO_CACHE.values() if v)} com cópia local')
# As fotos no endereço do R2 (20/10/2026): passa por toda página e feed
# gerados e troca as quatro pastas de fotos pelo endereço de FOYER_CDN. Nos
# arquivos, as referências vêm de três jeitos: relativa (assets/...), com
# ../ (páginas em subpastas), com / ou com o endereço completo do site (prévia
# de link e JSON-LD). A Coxia fica de fora: o JS dela usa 'assets/uploads/'
# como caminho de GRAVAÇÃO no repositório, e já recebe o CDN por __FOYER_CDN__.
def _fotos_para_cdn():
    import re as _r
    pad = _r.compile(r'(?<![\w/.\-])(?:' + _r.escape(BASE) + r'/|(?:\.\./)+|/)?assets/(uploads|acervo|thumbs|social)/')
    troca = CDN + r'/assets/\1/'
    fora = {'.git', 'tools', 'import', 'supabase', 'coxia', 'node_modules', '.github', 'assets'}
    arqs = trocas = 0
    for dp, ds, fs in os.walk(ROOT):
        ds[:] = [d for d in ds if d not in fora or dp != ROOT]
        for f in fs:
            if not f.endswith(('.html', '.xml')):
                continue
            cam = os.path.join(dp, f)
            try:
                with open(cam, encoding='utf-8') as fh:
                    txt = fh.read()
            except (UnicodeDecodeError, OSError):
                continue
            novo, n = pad.subn(troca, txt)
            if n:
                with open(cam, 'w', encoding='utf-8') as fh:
                    fh.write(novo)
                arqs += 1; trocas += n
    print(f'• fotos apontadas para {CDN}: {trocas} referência(s) em {arqs} arquivo(s)')
# Guia interativo (08/11/2026): página ESCONDIDA de conferência em /guia/
# (noindex, fora do sitemap e do menu). Dados e coletores em tools/guia/; ver
# tools/guia/BRIEFING.md. Se falhar, o resto do site sobe normalmente.
try:
    import subprocess as _sp_guia, sys as _sys_guia
    _sp_guia.run([_sys_guia.executable, os.path.join(ROOT, 'tools/guia/monta_pagina.py')], check=True)
except Exception as _e_guia:
    print('• guia: página não montada (' + str(_e_guia)[:120] + ')')
if CDN:
    _fotos_para_cdn()
print('pronto')
