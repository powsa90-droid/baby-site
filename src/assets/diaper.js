// 기저귀·분유 단가: 표는 data/diapers.json, 계산은 브라우저에서
document.addEventListener('DOMContentLoaded',()=>{
  const D=B.data('d-diapers');
  B.$('#dtable tbody').innerHTML=D.models.map(m=>{
    const us=D.stores.map(s=>m.offers[s.id]?m.offers[s.id].price/m.offers[s.id].count:Infinity),min=Math.min(...us),n=us.filter(isFinite).length;
    return `<tr><td><b>${m.brand} ${m.name}</b> <span class="badge ${m.type==='팬티'?'p':''}">${m.type}</span>${m.kg?`<small>${m.kg[0]}~${m.kg[1]}kg</small>`:''}</td>`+
    D.stores.map((s,i)=>{const o=m.offers[s.id];return o?`<td class="n ${n>1&&us[i]===min?'best':''}"><a href="${o.url}" rel="${o.aff?'sponsored ':''}nofollow noopener" target="_blank">${B.won(us[i])}<small>${o.pack} · ${B.won(o.price)}</small></a></td>`:'<td class="n none">확인 전</td>'}).join('')+'</tr>'}).join('');

  function calc(k){
    const p=B.num(B.$('#c-price').value),c=B.num(B.$('#c-count').value),d=B.num(B.$('#c-day').value);
    const u=p/c,m=u*d*30*k;
    B.$('#c-res').innerHTML=(isFinite(u)&&c>0)?`<div class="stat hot"><small>1장당</small><b>${B.won(u)}</b></div>
    <div class="stat"><small>한 달 사용량 (${k}명)</small><b>${isFinite(d)?Math.round(d*30*k).toLocaleString()+'장':'-'}</b></div>
    <div class="stat"><small>한 달 비용 (${k}명)</small><b>${isFinite(m)?B.won(m):'-'}</b></div>
    <div class="stat"><small>이 묶음으로 버티는 날</small><b>${isFinite(d)&&d>0?(c/(d*k)).toFixed(1)+'일':'-'}</b></div>`:'<p class="meta">가격과 매수를 넣어 주세요.</p>';
    const fp=B.num(B.$('#f-price').value),fg=B.num(B.$('#f-g').value),fd=B.num(B.$('#f-days').value);
    const f100=fp/fg*100;
    B.$('#f-res').innerHTML=(isFinite(f100)&&fg>0)?`<div class="stat hot"><small>100g당</small><b>${B.won(f100)}</b></div>
    <div class="stat"><small>한 달 비용 (${k}명)</small><b>${isFinite(fd)&&fd>0?B.won(fp/fd*30*k):'-'}</b></div>
    <div class="stat"><small>한 달 필요한 양 (${k}명)</small><b>${isFinite(fd)&&fd>0?(fg/fd*30*k/1000).toFixed(1)+'kg':'-'}</b></div>`:'<p class="meta">가격과 용량을 넣어 주세요.</p>';
  }
  B.$$('.calc input').forEach(i=>i.addEventListener('input',()=>calc(B.kids)));
  B.onKids(calc);
});
