#!/usr/bin/env python3
"""육아노트 정적 사이트 빌드.

data/config.json   사이트 설정·메뉴
data/diapers.json  기저귀 가격 (주 1회 갱신 작업이 이 파일만 고친다)
data/gear.json     육아용품 사용 기간 사전
data/toys.json     월령별 장난감
src/assets/*       공통 CSS·JS (site/assets로 복사)
출력: site/   (Cloudflare Pages: 빌드 명령 없음, 출력 폴더 site)
"""
import json, os, shutil, html, hashlib, re
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, 'site')
J = lambda n: json.load(open(os.path.join(ROOT, 'data', n), encoding='utf-8'))
cfg, DIA, GEAR, TOYS, SUB = J('config.json'), J('diapers.json'), J('gear.json'), J('toys.json'), J('subsidy.json')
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
    nav = ''.join(f'<a href="/{m["id"]}/"{" class=on" if m["id"] == active else ""}>{esc(m["name"])}</a>' for m in cfg['menus'] if m['open'])
    sis = ''.join(f'<a href="{s["url"]}">{esc(s["name"])}</a>' for s in cfg['sister'])
    full = f'{title} | {cfg["name"]}' if path != '/' else f'{cfg["name"]} - {cfg["tagline"]}'
    out = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{D}{path}">{'<meta name="robots" content="noindex">' if noindex else ''}
<meta property="og:title" content="{esc(full)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{D}{path}"><meta property="og:type" content="website"><meta property="og:site_name" content="{esc(cfg["name"])}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/style.css">{cfg["HEAD_EXTRA"]}</head>
<body><header class="top"><div class="wrap top-in">
<a class="logo" href="/"><i>🍼</i>{esc(cfg["name"])}</a>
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
    cards = ''
    for m in cfg['menus']:
        if m['open']:
            cards += f'<a class="mcard" href="/{m["id"]}/"><div class="e">{m["emoji"]}</div><h3>{esc(m["name"])}</h3><p>{esc(m["desc"])}</p><span class="tag">{esc(m["cycle"])}</span></a>'
        else:
            cards += f'<a class="mcard soon" href="/{m["id"]}/"><div class="e">{m["emoji"]}</div><h3>{esc(m["name"])}</h3><p>{esc(m["desc"])}</p><span class="tag">준비 중</span></a>'
    body = f'''<section class="hero"><h1>육아에 드는 <em>돈·물건·시간</em>,<br>계산해 보고 고르세요</h1>
<p>기저귀 한 장 값부터 바운서를 언제까지 쓰는지까지. 판매처와 제조사 페이지에서 직접 확인한 숫자만 싣고, 확인한 날짜와 원문 링크를 함께 붙입니다.</p>
<div class="chips"><span class="chip">👶👶 쌍둥이 전환 버튼</span><span class="chip">📌 확인일·출처 표시</span><span class="chip">🧮 설치 없이 바로 계산</span></div></section>
<div class="grid">{cards}</div>{ad(1)}'''
    return page('/', cfg['name'], cfg['tagline'] + '. 기저귀 단가, 육아용품 사용 기간, 월령별 장난감을 확인한 날짜와 출처와 함께 봅니다.', body)


def diaper():
    body = f'''<h1 class="pt">기저귀·분유 단가 비교</h1>
{'<p class="aff">이 게시물은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>' if cfg["aff"] else ''}
<p class="lead">묶음 값이 아니라 한 장 값으로, 같은 제품을 판매처별로 비교합니다.</p>
<h2>기저귀 장당 가격표</h2>
<div class="tw"><table id="dtable"><thead><tr><th>제품</th>{"".join(f'<th style="text-align:right">{esc(s["name"])}</th>' for s in DIA["stores"])}</tr></thead><tbody></tbody></table></div>
<p class="meta">같은 제품·같은 단계를 판매처별 1장당 가격으로 비교합니다. 칸마다 아래 줄은 묶음 구성과 판매가이고, 누르면 판매처 페이지로 갑니다. 가장 싼 곳은 색으로 표시합니다. 최근 확인일 {DIA["checked"]} · 쿠팡은 검색 결과에 표시된 판매가이며 와우 쿠폰·카드 할인은 반영하지 않았습니다. 쿠팡 칸의 링크는 쿠팡 파트너스 링크이며 해당 제품의 쿠팡 검색 결과로 이동합니다. 코스트코는 온라인몰 판매금액(배송비 포함)이고 회원제입니다. "확인 전"은 아직 가격을 직접 확인하지 못한 칸입니다.</p>
{ad(1)}
<h2>내가 본 가격으로 계산하기</h2>
<div class="box calc"><div class="form"><div><label for="c-price">묶음 가격 (원)</label><input id="c-price" inputmode="numeric" placeholder="59900"></div>
<div><label for="c-count">총 매수</label><input id="c-count" inputmode="numeric" placeholder="144"></div>
<div><label for="c-day">하루 사용량 (1명, 장)</label><input id="c-day" inputmode="numeric" value="8"></div></div>
<div class="res" id="c-res"></div>
<p class="meta" style="margin-bottom:0">하루 8장은 계산을 위한 예시값입니다. 우리 아이가 실제로 쓰는 장수로 바꿔 주세요. 팸퍼스는 신생아가 하루 최대 10장까지 쓸 수 있다고 안내합니다(<a href="https://www.pampers.com/en-us/baby/diapering/article/diaper-size-and-weight-chart" rel="nofollow noopener" target="_blank">Pampers</a>). 위쪽 쌍둥이 버튼을 켜면 2명분으로 계산됩니다.</p></div>
<h2>분유 100g당 가격 계산</h2>
<div class="box calc"><div class="form"><div><label for="f-price">가격 (원, 묶음 전체)</label><input id="f-price" inputmode="numeric" placeholder="예: 73900"></div>
<div><label for="f-g">총 용량 (g)</label><input id="f-g" inputmode="numeric" placeholder="예: 2400"></div>
<div><label for="f-days">이 양을 먹는 데 걸리는 날 (1명)</label><input id="f-days" inputmode="numeric" placeholder="예: 24"></div></div>
<div class="res" id="f-res"></div>
<p class="meta" style="margin-bottom:0">800g 3캔이면 용량에 2400을 넣습니다. 분유 가격표는 판매처 가격을 직접 확인한 뒤 다음 갱신 때 추가합니다. 지금은 내가 본 가격으로 계산만 할 수 있습니다.</p></div>
{emb("d-diapers", DIA)}'''
    return page('/diaper/', '기저귀 장당 가격 비교·분유 100g당 가격 계산', '같은 기저귀를 쿠팡·네이버·코스트코 장당 가격으로 비교합니다. 한 달 비용과 쌍둥이 기준 비용도 바로 계산합니다.', body, 'diaper', '<script src="/assets/diaper.js"></script>')


def sell(x):
    out = f'<p class="best"><b>가장 큰 장점</b>{esc(x["best"])}</p>' if x.get('best') else ''
    rs = x.get('reviews') or []
    if rs:
        link = x['photo']['link'] if x.get('photo') else '#'
        out += '<div class="rv"><span class="rvh">구매자 후기</span>' + ''.join(f'<q>{esc(r)}</q>' for r in rs[:2]) + f'<a class="rvmore" href="{link}" target="_blank" rel="sponsored nofollow noopener" referrerpolicy="unsafe-url">후기 더 보기 →</a></div>'
    return out


def gear():
    cards = ''
    for g in GEAR['items']:
        bar = ''
        if g['from'] is not None:
            l, w = g['from'] / 48 * 100, (min(g['to'] if g['to'] is not None else 48, 48) - g['from']) / 48 * 100
            bar = f'<div class="bar" title="0~48개월 눈금"><i style="left:{l:.1f}%;width:{w:.1f}%"></i><u style="display:none"></u></div>'
        cards += f'<div class="g" id="g-{g["id"]}">{pic(g, g["cat"])}<span class="cat">{esc(g["cat"])}</span><span class="now">지금 사용 범위</span><h3>{esc(g["name"])}</h3><span class="range">{esc(g["range"])}</span>{sell(g)}</div>'
    body = f'''<h1 class="pt">육아용품 사용 기간 사전</h1>
{AFF_NOTE}
<p class="lead">사기 전에 "이걸 몇 달 쓰나"부터 봅니다. 제조사가 밝힌 몸무게·키·월령 기준을 그대로 옮겼습니다.</p>
<div class="box"><div class="form"><div><label for="mo">아이 개월 수</label><input id="mo" inputmode="numeric" placeholder="예: 9"></div></div><p class="meta" id="momsg" style="margin:10px 0 0"></p></div>
<div class="cards">{cards}</div>
<p class="meta">품목 {len(GEAR["items"])}개 · 매주 품목을 추가합니다. 후기는 쿠팡 구매자 후기에서 일부를 그대로 옮겼습니다. 고른 기준: 맘맘 국민템랭킹에 오른 제품이거나 품목 대표 제품 가운데 쿠팡에서 정품을 파는 것만 실었습니다. 사진은 쿠팡에서 판매 중인 같은 제품의 상품 사진입니다. 가격은 쿠팡에서 확인해 주세요.</p>
{ad(1)}
<h2>대여할까, 사서 되팔까</h2>
<div class="box calc"><div class="form"><div><label for="r-buy">구매가 (원)</label><input id="r-buy" inputmode="numeric" placeholder="예: 250000"></div>
<div><label for="r-sell">되팔 때 받을 값 (원)</label><input id="r-sell" inputmode="numeric" placeholder="예: 120000"></div>
<div><label for="r-rent">월 대여료 (원)</label><input id="r-rent" inputmode="numeric" placeholder="예: 30000"></div>
<div><label for="r-mo">쓸 개월 수</label><input id="r-mo" inputmode="numeric" placeholder="예: 4"></div></div>
<div class="res" id="r-res"></div>
<p class="meta" style="margin-bottom:0">구매가·중고 시세·대여료는 직접 알아본 값을 넣어 주세요. 쌍둥이 버튼을 켜면 2개 기준으로 계산됩니다. 쓸 개월 수는 위 사전의 범위를 참고하세요.</p></div>
{emb("d-gear", GEAR)}'''
    return page('/gear/', '육아용품 사용 기간 사전 - 바운서·아기띠·카시트 언제까지', '바운서, 점퍼루, 아기띠, 하이체어, 카시트를 몇 개월부터 언제까지 쓰는지 제조사 기준으로 정리하고 대여와 구매를 비교합니다.', body, 'gear', '<script src="/assets/gear.js"></script>')


def toys():
    cards = ''
    for i, t in enumerate(TOYS['items']):
        cards += f'<div class="g" id="t-{i}">{pic(t, t["play"])}<span class="cat">{esc(t["play"])}</span><span class="now">지금 월령</span><h3>{esc(t["name"])}</h3><span class="range">권장 {esc(t["age"])}</span>{sell(t)}</div>'
    body = f'''<h1 class="pt">월령별 장난감</h1>
{AFF_NOTE}
<p class="lead">아이 개월 수를 넣으면 제조사 권장 월령에 들어가는 장난감만 남깁니다.</p>
<div class="box"><div class="form"><div><label for="mo">아이 개월 수</label><input id="mo" inputmode="numeric" placeholder="예: 9"></div></div><p class="meta" id="momsg" style="margin:10px 0 0"></p></div>
<div class="cards">{cards}</div>
<p class="meta">후기는 쿠팡 구매자 후기에서 일부를 그대로 옮겼습니다. 고른 기준: <a href="{TOYS["signal_url"]}" rel="nofollow noopener" target="_blank">{esc(TOYS["signal"])}</a>에 오른 이른바 국민템 가운데 쿠팡에서 정품을 팔고, 권장 월령을 상품 정보나 제조사·출판사 자료에서 확인할 수 있는 것만 실었습니다. 피셔프라이스 수달 인형과 아기체육관은 랭킹 밖이지만 쿠팡 판매와 월령이 확인돼 남겨 두었습니다. 사진은 쿠팡에서 판매 중인 같은 제품의 상품 사진입니다.</p>
<div class="box warm prose"><b>권장 월령은 "이때부터 안전하게 쓸 수 있다"는 제조사 기준입니다.</b> 아이가 흥미를 보이는 시기는 저마다 다르니, 범위 안에서 아이 반응을 보고 꺼내 주세요.</div>
{ad(1)}{emb("d-toys", TOYS)}'''
    return page('/toys/', '월령별 장난감 - 개월 수에 맞는 장난감 찾기', '아이 개월 수를 넣으면 제조사 권장 월령에 맞는 장난감만 보여줍니다. 권장 월령과 원문 링크를 함께 표시합니다.', body, 'toys', '<script src="/assets/toys.js"></script>')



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
    page('/about/', '소개', '육아노트 소개와 운영 원칙', f'''<h1 class="pt">소개</h1><div class="prose">
<p>{esc(cfg["name"])}는 {esc(cfg["operator"])}가 직접 필요해서 만든 계산 도구 모음입니다. 본업은 회사의 경영기획·총무이고, 기저귀를 두 배로 사고 용품을 두 개씩 들이면서 "한 장에 얼마인지", "이걸 몇 달 쓰는지"를 매번 계산하다가 사이트로 옮겼습니다.</p>
<h2>내용을 채우는 방법</h2><ul><li>가격은 판매처 상품 페이지, 사용 기준은 제조사 페이지에서 확인합니다.</li><li>SNS와 검색량은 무엇이 인기 있는지 찾는 데만 쓰고, 내용의 근거로는 쓰지 않습니다.</li><li>페이지마다 확인한 날짜와 원문 링크를 붙입니다. 확인하지 못한 수치는 싣지 않습니다.</li><li>가격은 주 1회, 지원금 같은 제도 정보는 월 1회 다시 확인합니다.</li></ul>
<h2>틀린 내용을 발견하셨다면</h2><p><a href="mailto:{e}">{e}</a>로 알려 주세요. 확인 후 고치고 확인일을 바꿉니다.</p></div>''')
    page('/contact/', '문의', '육아노트 문의', f'<h1 class="pt">문의</h1><div class="prose"><p>내용 오류, 추가했으면 하는 품목, 제휴 문의는 <a href="mailto:{e}">{e}</a>로 보내 주세요.</p></div>')
    page('/privacy/', '개인정보처리방침', '육아노트 개인정보처리방침', f'''<h1 class="pt">개인정보처리방침</h1><div class="prose">
<p>{esc(cfg["name"])}는 회원가입을 받지 않으며, 계산기에 넣은 숫자는 방문자의 브라우저 안에서만 계산되고 서버로 보내지 않습니다.</p>
<p>쌍둥이 전환 설정은 방문자 브라우저의 저장소(localStorage)에만 저장됩니다.</p>
<p>광고나 방문 통계 도구를 붙이게 되면, 해당 도구가 쿠키를 사용할 수 있다는 내용과 거부 방법을 이 페이지에 먼저 적겠습니다.</p>
<p>문의: <a href="mailto:{e}">{e}</a> · 시행일 {cfg["updated"]}</p></div>''')


def main():
    if os.path.exists(SITE):
        shutil.rmtree(SITE)
    shutil.copytree(os.path.join(ROOT, 'src/assets'), os.path.join(SITE, 'assets'))
    paths = [home(), diaper(), gear(), toys(), subsidy()]
    for m in cfg['menus']:
        if not m['open']:
            soon(m)
    static_pages()
    paths += ['/about/', '/contact/', '/privacy/']
    sm = ''.join(f'<url><loc>{D}{p}</loc><lastmod>{cfg["updated"]}</lastmod></url>' for p in paths)
    open(os.path.join(SITE, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    open(os.path.join(SITE, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {D}/sitemap.xml\n')
    # 데이터 점검: 단가 계산이 맞는지, 링크가 비어 있지 않은지
    for x in DIA['models']:
        for o in x['offers'].values():
            assert o['count'] > 0 and o['price'] > 0 and o['url'].startswith('https://'), x['name']
    print(f'built {len(paths)+3} pages · diapers {len(DIA["models"])} · gear {len(GEAR["items"])} · toys {len(TOYS["items"])}')


if __name__ == '__main__':
    main()
