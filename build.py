#!/usr/bin/env python3
"""초육공(초보 엄마아빠의 육아 공부) 정적 사이트 빌드.

data/config.json   사이트 설정·메뉴
data/diapers.json  기저귀 가격 (주 1회 갱신 작업이 이 파일만 고친다)
data/gear.json     단원별 국민템 (catinfo.unit 으로 놀이·외출·이유식 단원에 나뉜다)
data/lessons.json  단원 본문(기초·하는 법·준비물·자주 묻는 질문·출처)
src/assets/*       공통 CSS·JS (site/assets로 복사)
출력: site/   (Cloudflare Pages: 빌드 명령 없음, 출력 폴더 site)
"""
import json, os, shutil, html, hashlib, re
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, 'site')
J = lambda n: json.load(open(os.path.join(ROOT, 'data', n), encoding='utf-8'))
cfg, DIA, GEAR, SUB, LES = J('config.json'), J('diapers.json'), J('gear.json'), J('subsidy.json'), J('lessons.json')
D = cfg['domain'].rstrip('/')
MENU = {m['id']: m for m in cfg['menus']}
esc = html.escape


def _ver(m):
    p = os.path.join(ROOT, 'src', m.group(1).lstrip('/'))
    return f'{m.group(1)}?v={hashlib.md5(open(p, "rb").read()).hexdigest()[:8]}' if os.path.exists(p) else m.group(1)
ad = lambda n: f'<div class="ad-slot" data-slot="{n}">{cfg["AD"]}</div>'
emb = lambda i, o: f'<script type="application/json" id="{i}">{json.dumps(o, ensure_ascii=False).replace("</", "<\\/")}</script>'


AFF_NOTE = '<p class="aff">이 게시물은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>'


def pic(x, alt):
    """쿠팡 상품 사진이 있으면 사진+링크, 없으면 직접 그린 그림."""
    p = x.get('photo')
    if p:
        return (f'<a class="photo" href="{p["link"]}" target="_blank" rel="sponsored nofollow noopener" referrerpolicy="unsafe-url">'
                f'<img class="pic" src="{p["img2x"]}" onerror="this.onerror=null;this.src=\'{p["img"]}\'" alt="{esc(p["title"])}" width="492" height="492" loading="lazy">'
                f'<span class="ptag">쿠팡에서 보기</span></a><p class="pcap">사진: 쿠팡 판매 상품 · {esc(p["title"])}</p>')
    return f'<img class="pic ill" src="/assets/img/{x["img"]}.svg" alt="{esc(alt)} 그림" width="160" height="120" loading="lazy"><p class="pcap">그림: 품목 종류 일러스트 (쿠팡에서 같은 제품을 찾지 못함)</p>'


def page(path, title, desc, body, active='', js='', noindex=False):
    nav = ''.join(f'<a href="/{m["id"]}/"{" class=on" if m["id"] == active else ""}>{esc(m.get("short", m["name"]))}</a>' for m in cfg['menus'] if m['open'])
    sis = ''.join(f'<a href="{s["url"]}">{esc(s["name"])}</a>' for s in cfg['sister'])
    full = f'{title} | {cfg["name"]}' if path != '/' else f'{cfg["name"]} - {cfg["tagline"]}'
    out = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{D}{path}">{'<meta name="robots" content="noindex">' if noindex else ''}
<meta property="og:title" content="{esc(full)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{D}{path}"><meta property="og:type" content="website"><meta property="og:site_name" content="{esc(cfg["name"])}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/style.css">{cfg["HEAD_EXTRA"]}</head>
<body><header class="top"><div class="wrap top-in">
<a class="logo" href="/"><i>🍼</i><span>{esc(cfg["name"])}<small>{esc(cfg["tagline"])}</small></span></a>
<nav class="menu">{nav}</nav>
<button class="twin" id="twin" type="button" aria-pressed="false" title="켜면 계산 결과가 아이 2명 기준으로 바뀝니다">👶👶 <span>쌍둥이</span></button>
</div></header>
<div class="twinbar"><div class="wrap">쌍둥이 기준으로 계산하고 있습니다. 사용량과 비용이 2명분으로 나옵니다.</div></div>
<main class="wrap">{body}</main>
<footer class="foot"><div class="wrap"><p><a href="/about/">소개</a><a href="/contact/">문의</a><a href="/privacy/">개인정보처리방침</a>{sis}</p>
<p>가격과 사용 기준은 판매처·제조사 페이지에서 확인한 날짜 기준의 참고 정보입니다. 구매 전 상품 페이지의 최신 표기를 확인해 주세요.</p>
<p>© {date.today().year} {esc(cfg["name"])}</p></div></footer>
<script src="/assets/app.js"></script>{js}</body></html>'''
    d = os.path.join(SITE, path.strip('/'))
    os.makedirs(d, exist_ok=True)
    out = re.sub(r'(/assets/[\w./-]+\.(?:css|js|svg))(?=")', _ver, out)  # 파일이 바뀌면 주소도 바뀌어 예전 캐시가 쓰이지 않는다
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(out)
    return path


def src_links(src):
    return ' · '.join(f'<a href="{u}" rel="nofollow noopener" target="_blank">{esc(n)}</a>' for n, u in src)


def home():
    cards, k = '', 0
    for m in cfg['menus']:
        if m['id'] in ('leave', 'routine'):
            continue
        k += 1
        lab = f'{k}교시' if m['id'] != 'subsidy' else '알아 두기'
        tag = esc(m['cycle']) if m['open'] else '준비 중'
        cards += f'<a class="mcard unit{"" if m["open"] else " soon"}" href="/{m["id"]}/"><span class="no">{lab}</span><div class="e">{m["emoji"]}</div><h3>{esc(m["name"])}</h3><p>{esc(m["desc"])}</p><span class="tag">{tag}</span></a>'
    body = f'''<section class="hero"><h1>처음 하는 육아,<br><em>하나씩 배우면 됩니다</em></h1>
<p>기저귀 가는 법, 젖병 씻는 법, 카시트 고르는 법. 첫아이를 맞는 초보 엄마아빠가 단원별로 차근차근 공부하고, 그때 필요한 물건까지 한 번에 고를 수 있게 정리했습니다.</p>
<div class="chips"><span class="chip">📖 단원마다 하는 법 그림</span><span class="chip">✅ 준비물 체크리스트</span><span class="chip">🧾 기관 자료 출처 표시</span><span class="chip">👶👶 쌍둥이 모드</span></div></section>
<div class="grid">{cards}</div>{ad(1)}'''
    return page('/', cfg['name'], cfg['tagline'] + '. 기저귀·수유·놀이·외출·이유식을 단원별로 배우고, 필요한 육아용품과 우리 동네 지원금까지 확인합니다.', body)


def price_card(x, kind):
    unit, base = ('1장', 'count') if kind == 'd' else ('100g', 'grams')
    def per(price, qty):
        return price / qty if kind == 'd' else price / qty * 100
    d = x['danawa']
    rows = [(m, d['pack'], pr, per(pr, d[base]), None) for m, pr in d['malls']]
    cp = x.get('coupang')
    if cp:
        rows.append(('쿠팡', cp['pack'], cp['price'], per(cp['price'], cp['count']), cp['link']))
    rows.sort(key=lambda r: r[3])
    low = rows[0]
    trs = ''
    for k, r in enumerate(rows):
        name = f'<a href="{r[4]}" target="_blank" rel="sponsored nofollow noopener" referrerpolicy="unsafe-url">{esc(r[0])} →</a>' if r[4] else esc(r[0])
        trs += f'<tr class="{"best" if r[3] == low[3] else ""}"><td>{name}</td><td class="n">{r[2]:,}원<small>{esc(r[1])}</small></td><td class="n"><b>{round(r[3]):,}원</b></td></tr>'
    if cp:
        ph = cp['photo']
        img = (f'<a class="photo" href="{cp["link"]}" target="_blank" rel="sponsored nofollow noopener" referrerpolicy="unsafe-url">'
               f'<img class="pic" src="{ph["img2x"]}" onerror="this.onerror=null;this.src=\'{ph["img"]}\'" alt="{esc(x["name"])}" width="492" height="492" loading="lazy"><span class="ptag">쿠팡에서 보기</span></a>')
    else:
        img = f'<div class="can"><span>{esc(x["name"].split()[0])}</span><small>{esc(x["sub"])}</small></div>'
    return (f'<div class="g pc">{img}<span class="cat">맘맘 국민템 {x["rank"]}위 브랜드</span><h3>{esc(x["name"])}</h3><p class="sub">{esc(x["sub"])}</p>'
            f'<div class="low"><small>{unit}당 최저</small><b>{round(low[3]):,}원</b><span>{esc(low[0])}</span></div>'
            f'<table class="ptab"><thead><tr><th>판매처</th><th class="n">판매가</th><th class="n">{unit}당</th></tr></thead><tbody>{trs}</tbody></table>'
            f'<a class="more" href="https://prod.danawa.com/info/?pcode={d["pcode"]}" target="_blank" rel="nofollow noopener">다나와에서 판매처 전체 보기</a></div>')


def videos(vs):
    """유튜브 영상 띠. 작은 썸네일을 가로로 깔고, 누르면 화면 가운데 플레이어로 연다(app.js)."""
    return '<div class="vids">' + ''.join(
        f'<button class="vid yt" type="button" data-id="{v["id"]}" title="{esc(v["title"])} · {esc(v["by"])}">'
        f'<span class="th"><img src="https://i.ytimg.com/vi/{v["id"]}/mqdefault.jpg" alt="" width="320" height="180" loading="lazy"><i></i></span>'
        f'<span class="vt"><span class="vl">{esc(v["label"])}</span><b>{esc(v["title"])}</b><small>{esc(v["by"])}</small></span></button>'
        for v in vs) + '</div>'


def diaper():
    L = LES['diaper']
    prices = ''
    for st in DIA['stages']:
        n = st['n']
        cards = ''.join(price_card(x, 'd') for x in DIA['diapers'] if x['stage'] == n)
        prices += (f'<section class="stage" id="s{n}"><h3 class="sh">{n}단계 <small class="h2s">{esc(st["label"])} · {esc(st["kg"])} · {esc(st["months"])}</small></h3>'
                   + (f'<div class="cards">{cards}</div>' if cards else '<p class="meta">이 단계의 제품별 가격은 준비 중입니다.</p>') + '</section>')
    body = f'''<h1 class="pt sm"><span class="kicker">1교시</span>기저귀 공부</h1>
<p class="lead">{esc(L["lead"])}</p>
{videos(L["videos"])}
<h2 id="price" class="tight">단계별 기저귀</h2>
{AFF_NOTE}
{prices}
{ad(1)}
<p class="meta">가격 확인 {DIA["checked"]} · 쿠팡은 판매가, 나머지는 다나와에 올라온 판매처별 최저가입니다. 쿠폰·카드 할인과 일부 판매처의 배송비는 반영하지 않아 실제 결제 금액과 다를 수 있습니다. 묶음 구성이 판매처마다 달라 한 장 값으로 비교합니다. 브랜드 순위는 맘맘 국민템랭킹(2026년 12월) 기준입니다. 가격은 주 1회 갱신합니다.</p>
<p class="meta">단계 제목의 체중은 {esc(DIA["stage_basis"])} 기준이고, 같은 단계라도 브랜드마다 권장 체중이 다릅니다. 월령은 세계보건기구(WHO) 성장 기준의 월령별 체중 중간값으로 환산한 대략의 시기라서, 아이 몸무게를 먼저 보세요. 영상은 각 채널이 유튜브에 올린 것을 연결했습니다.</p>'''
    return page('/diaper/', '기저귀 공부 - 기저귀 가는 법 영상과 단계별 가격', '기저귀 가는 법, 남아·여아 닦는 법, 사이즈 고르는 법, 기저귀 발진을 병원·전문의 영상으로 보고, 하기스·팸퍼스·킨도 단계별 한 장 값을 비교합니다.', body, 'diaper')

def sell(x):
    out = f'<p class="best"><b>가장 큰 장점</b>{esc(x["best"])}</p>' if x.get('best') else ''
    rs = x.get('reviews') or []
    if rs:
        link = x['photo']['link'] if x.get('photo') else '#'
        out += '<div class="rv"><span class="rvh">구매자 후기</span>' + ''.join(f'<q>{esc(r)}</q>' for r in rs[:2]) + f'<a class="rvmore" href="{link}" target="_blank" rel="sponsored nofollow noopener" referrerpolicy="unsafe-url">후기 더 보기 →</a></div>'
    return out


def units():
    """놀이·외출·이유식 단원: 단원 쪽 + 종류마다 한 쪽. 쪽 주소 목록과 옛 주소 넘김을 돌려준다."""
    paths, redir = [], []
    for k, M in enumerate([m for m in cfg['menus'] if m.get('cats')], 3):
        cats = ''
        for c in M['cats']:
            info, items = GEAR['catinfo'][c], [g for g in GEAR['items'] if g['cat'] == c]
            url = f'/{M["id"]}/{info["slug"]}/'
            redir.append((f'/gear/{info["slug"]}/', url))
            ph = next(g['photo'] for g in items if g.get('photo'))   # 종류 대표 사진: 실린 제품 가운데 첫 제품
            cats += f'<a class="mcard cat" href="{url}"><img class="cph" src="{ph["img2x"]}" onerror="this.onerror=null;this.src=\'{ph["img"]}\'" alt="{esc(c)} 대표 제품 {esc(ph["title"])}" width="492" height="492" loading="lazy"><h3>{esc(c)}</h3><p>{esc(info["when"])}</p><span class="tag">제품 {len(items)}개</span></a>'
            cards = ''.join(f'<div class="g">{pic(g, c)}<span class="cat">{esc(g.get("play") or c)}</span><h3>{esc(g["name"])}</h3><span class="range">{esc(g["range"])}</span>{sell(g)}</div>' for g in items)
            body = f'''<p class="crumb"><a href="/{M["id"]}/">← {esc(M["name"])}</a></p>
<h1 class="pt">{esc(c)}, 언제부터 언제까지 쓸까</h1>
{AFF_NOTE}
<div class="box warm prose"><b>{esc(info["when"])}</b><p style="margin:6px 0 0">{esc(info["how"])}</p></div>
<h2>{esc(c)} 국민템 <small class="h2s">{len(items)}개</small></h2>
<div class="cards">{cards}</div>
<p class="meta">후기는 쿠팡 구매자 후기에서 일부를 그대로 옮겼습니다. 쿠팡에서 정품을 팔고 월령·체중 기준을 상품 정보나 제조사·출판사 자료에서 확인할 수 있는 제품만 실었습니다. 사용 범위는 제조사 기준이며, 가격은 쿠팡에서 확인해 주세요.</p>
{ad(1)}'''
            paths.append(page(url, f'{c} 사용 시기와 국민템 - 언제부터 언제까지', f'{c}: {info["when"]}. {info["how"]}', body, M['id']))
        calc = '''<h2>대여할까, 사서 되팔까</h2>
<div class="box calc"><div class="form"><div><label for="r-buy">구매가 (원)</label><input id="r-buy" inputmode="numeric" placeholder="예: 250000"></div>
<div><label for="r-sell">되팔 때 받을 값 (원)</label><input id="r-sell" inputmode="numeric" placeholder="예: 120000"></div>
<div><label for="r-rent">월 대여료 (원)</label><input id="r-rent" inputmode="numeric" placeholder="예: 30000"></div>
<div><label for="r-mo">쓸 개월 수</label><input id="r-mo" inputmode="numeric" placeholder="예: 4"></div></div>
<div class="res" id="r-res"></div>
<p class="meta" style="margin-bottom:0">구매가·중고 시세·대여료는 직접 알아본 값을 넣어 주세요. 쌍둥이 버튼을 켜면 2개 기준으로 계산됩니다.</p></div>''' if M['id'] == 'play' else ''
        body = f'''<p class="crumb"><a href="/">← 초육공 단원 목록</a></p>
<span class="kicker">{k}교시</span>
<h1 class="pt">{esc(M["name"])}</h1>
<p class="lead">{esc(M["desc"])} 종류를 누르면 언제 어떻게 쓰는지와 엄마아빠들이 많이 쓰는 국민템을 볼 수 있습니다.</p>
<div class="grid">{cats}</div>
{ad(1)}{calc}'''
        paths.insert(len(paths) - len(M['cats']), page(f'/{M["id"]}/', f'{M["name"]} - ' + '·'.join(M['cats']) + ' 사용 시기와 국민템', M['desc'], body, M['id'], '<script src="/assets/gear.js"></script>' if calc else ''))
    return paths, redir



def subsidy():
    paths = ''.join(f'<path class="rg" data-c="{r["code"]}" d="{r["d"]}" tabindex="0" role="button" aria-label="{esc(r["name"])}"><title>{esc(r["name"])}</title></path>' for r in SUB['regions'])
    labels = ''.join(f'<text x="{r["lx"]}" y="{r["ly"]}">{esc(r["short"])}</text>' for r in SUB['regions'])
    chips = ''.join(f'<button class="rchip" data-c="{r["code"]}" type="button">{esc(r["short"])}</button>' for r in sorted(SUB['regions'], key=lambda r: r['code']))
    body = f'''<h1 class="pt">지역별 출산·육아 지원금</h1>
<p class="lead">지도에서 시·도를 누르고, 사는 시·군·구를 고르면 그 지역에서 받을 수 있는 지원을 보여줍니다.</p>
<div class="subwrap"><div class="mapbox"><svg id="kmap" viewBox="{SUB["viewBox"]}" role="group" aria-label="대한민국 시도 지도">{paths}<g class="lb">{labels}</g></svg>
<div class="rchips">{chips}</div></div>
<div class="panel" id="panel"><div class="box"><p class="meta" style="margin:0">지도나 아래 이름 버튼에서 시·도를 눌러 주세요.</p></div></div></div>
<p class="meta">{esc(SUB["boundary_note"])}</p>
{ad(1)}{emb("d-sub", {k: SUB.get(k) for k in ("checked", "national", "links", "local", "local_src", "province", "national_note", "future")} | {"regions": [{k: r[k] for k in ("code", "name", "short", "subs")} for r in SUB["regions"]]})}'''
    return page('/subsidy/', '지역별 출산·육아 지원금 - 지도에서 우리 동네 찾기', '대한민국 지도에서 사는 시·도와 시·군·구를 눌러 출산·육아 지원 내용을 확인합니다.', body, 'subsidy', '<script src="/assets/subsidy.js"></script>')


def soon(m):
    body = f'''<h1 class="pt">{m["emoji"]} {esc(m["name"])}</h1><p class="lead">{esc(m["desc"])}</p>
<div class="box warm prose"><b>준비 중입니다.</b><p>이 메뉴는 금액이나 건강과 관련된 내용이라 {esc(m["source"])}만 근거로 만듭니다. 원문을 확인하는 대로 기준일과 원문 링크를 붙여 엽니다.</p><p class="meta">갱신 주기: {esc(m["cycle"])}</p></div>
<p><a href="/">← 지금 쓸 수 있는 메뉴 보기</a></p>'''
    return page(f'/{m["id"]}/', m['name'], m['desc'], body, noindex=True)


def static_pages():
    e = cfg['email']
    page('/about/', '소개', f'{cfg["name"]} 소개와 운영 원칙', f'''<h1 class="pt">소개</h1><div class="prose">
<p>{esc(cfg["name"])}({esc(cfg["tagline"])})은 {esc(cfg["operator"])}가 첫아이를 맞는 초보 엄마아빠를 위해 만든 육아 공부 사이트입니다. 기저귀 가는 법처럼 처음 해 보는 일을 단원별로 정리하고, 그때 필요한 물건을 함께 고를 수 있게 했습니다. 본업은 회사의 경영기획·총무이고, 기저귀를 두 배로 사고 용품을 두 개씩 들이면서 "한 장에 얼마인지", "이걸 몇 달 쓰는지"를 매번 계산하다가 사이트로 옮겼습니다.</p>
<h2>내용을 채우는 방법</h2><ul><li>하는 법·건강 관련 내용은 질병관리청, 대한소아청소년과학회, 미국소아과학회 같은 기관·병원 자료로 쓰고 단원마다 출처를 붙입니다.</li><li>가격은 판매처 상품 페이지, 사용 기준은 제조사 페이지에서 확인합니다.</li><li>SNS와 검색량은 무엇이 인기 있는지 찾는 데만 쓰고, 내용의 근거로는 쓰지 않습니다.</li><li>페이지마다 확인한 날짜와 원문 링크를 붙입니다. 확인하지 못한 수치는 싣지 않습니다.</li><li>가격은 주 1회, 지원금 같은 제도 정보는 월 1회 다시 확인합니다.</li></ul>
<h2>틀린 내용을 발견하셨다면</h2><p><a href="mailto:{e}">{e}</a>로 알려 주세요. 확인 후 고치고 확인일을 바꿉니다.</p></div>''')
    page('/contact/', '문의', f'{cfg["name"]} 문의', f'<h1 class="pt">문의</h1><div class="prose"><p>내용 오류, 추가했으면 하는 품목, 제휴 문의는 <a href="mailto:{e}">{e}</a>로 보내 주세요.</p></div>')
    page('/privacy/', '개인정보처리방침', f'{cfg["name"]} 개인정보처리방침', f'''<h1 class="pt">개인정보처리방침</h1><div class="prose">
<p>{esc(cfg["name"])}은 회원가입을 받지 않으며, 계산기에 넣은 숫자는 방문자의 브라우저 안에서만 계산되고 서버로 보내지 않습니다.</p>
<p>쌍둥이 전환 설정은 방문자 브라우저의 저장소(localStorage)에만 저장됩니다.</p>\n<p>영상은 유튜브(youtube-nocookie.com) 플레이어로 연결합니다. 재생 버튼을 누르기 전에는 유튜브 플레이어를 불러오지 않으며, 재생하면 유튜브의 개인정보처리방침이 적용됩니다.</p>
<p>광고나 방문 통계 도구를 붙이게 되면, 해당 도구가 쿠키를 사용할 수 있다는 내용과 거부 방법을 이 페이지에 먼저 적겠습니다.</p>
<p>문의: <a href="mailto:{e}">{e}</a> · 시행일 {cfg["updated"]}</p></div>''')


def main():
    if os.path.exists(SITE):
        shutil.rmtree(SITE)
    shutil.copytree(os.path.join(ROOT, 'src/assets'), os.path.join(SITE, 'assets'))
    upaths, redir = units()
    paths = [home(), diaper(), *upaths, subsidy()]
    for m in cfg['menus']:
        if not m['open']:
            soon(m)
    static_pages()
    paths += ['/about/', '/contact/', '/privacy/']
    sm = ''.join(f'<url><loc>{D}{p}</loc><lastmod>{cfg["updated"]}</lastmod></url>' for p in paths)
    open(os.path.join(SITE, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    old = [('/toys', '/play/'), ('/toys/', '/play/'), ('/gear', '/play/'), ('/gear/', '/play/')] + redir  # 예전 장난감·국민템 메뉴 주소
    open(os.path.join(SITE, '_redirects'), 'w').write(''.join(f'{a} {b} 301\n' for a, b in old))
    open(os.path.join(SITE, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {D}/sitemap.xml\n')
    # 데이터 점검: 단가 계산이 맞는지, 링크가 비어 있지 않은지
    for x in DIA['diapers']:
        assert x['danawa']['malls'] and all(pr > 0 for _, pr in x['danawa']['malls']), x['name']
        if x.get('coupang'):
            assert x['coupang']['link'].startswith('https://link.coupang.com/'), x['name']
    assert all(x['stage'] in {st['n'] for st in DIA['stages']} for x in DIA['diapers'])
    assert all(g['cat'] in GEAR['cats'] for g in GEAR['items']) and set(GEAR['catinfo']) == set(GEAR['cats'])
    assert {c for m in cfg['menus'] for c in m.get('cats', [])} == set(GEAR['cats'])
    assert all(re.fullmatch(r'[\w-]{11}', v['id']) for v in LES['diaper']['videos'])
    print(f'built {len(paths)} pages · diapers {len(DIA["diapers"])} · gear {len(GEAR["items"])}')


if __name__ == '__main__':
    main()
