// 지원금: 시도 지도 → 시군구 → 내용. 주소 뒤 #시도/시군구 로 바로 열 수 있다.
document.addEventListener('DOMContentLoaded',()=>{
  const D=B.data('d-sub'),R=Object.fromEntries(D.regions.map(r=>[r.code,r])),panel=B.$('#panel');
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const lk=(u,t)=>u?` <a href="${u}" rel="nofollow noopener" target="_blank">${t||'원문'}</a>`:'';
  const ORD=['첫째','둘째','셋째','넷째','다섯째 이상'];
  const amt=v=>v==='?'?'<span class="meta">원문 확인</span>':v==='-'?'<span class="meta">없음</span>':`<b>${esc(v.replace(/ \(.*/,''))}</b>만원${/\(/.test(v)?'<br><small>'+esc(v.replace(/^[^(]*/,''))+'</small>':''}`;
  function cmpTable(code){
    const L=(D.local||{})[code];if(!L)return'';
    const cell=v=>v==='-'?'-':v==='?'?'?':esc(v.replace(/ \(.*/,''));
    const rows=R[code].subs.filter(s=>L[s]).map(s=>{const e=L[s];let tds;
      if(e.none)tds='<td colspan="3" class="meta">자체 현금 지원 확인 안 됨</td>';
      else if(!e.main.orders)tds='<td colspan="3" class="meta">금액 원문 확인</td>';
      else tds=e.main.orders.slice(0,3).map(v=>`<td>${cell(v)}</td>`).join('');
      return `<tr class="c" data-s="${esc(s)}"><td class="k">${esc(s)}</td>${tds}</tr>`}).join('');
    const src=(D.local_src||{})[code];
    return `<h3>시·군·구별 출산지원금 한눈에 보기 (만원)</h3><div class="tw"><table class="cmp"><thead><tr><th>시·군·구</th><th>첫째</th><th>둘째</th><th>셋째</th></tr></thead><tbody>${rows}</tbody></table></div>`+
      (src?`<p class="src">출처: ${lk(src.url,esc(src.name))}. 넷째 이상과 분할 지급 방식은 시·군을 누르면 보입니다.</p>`:'');
  }
  function cityBlock(code,r,sub){
    const L=((D.local||{})[code]||{})[sub];
    if(!L)return `<h3>${esc(r.short)} ${esc(sub)} 지원</h3><p class="meta">이 지역은 아직 확인 중입니다. 확인한 금액만 기준일·원문 링크와 함께 올립니다.</p>`;
    const src=(D.local_src||{})[code];
    if(L.none){let h=`<h3>${esc(r.short)} ${esc(sub)} 지원</h3><p class="meta">정부24(보조금24)에 ${esc(sub)} 자체 현금 출산지원금이 등록돼 있지 않습니다. 아래 시·도 공통·전국 공통 지원은 받을 수 있습니다. 새로 생긴 지원이 있을 수 있으니 주민센터에서 한 번 더 확인해 주세요.</p>`+(L.note?`<p class="note">${esc(L.note)}</p>`:'');
      if((L.extra||[]).length)h+='<h3>이 지역의 다른 지원</h3><ul class="nat">'+L.extra.map(x=>`<li><b>${esc(x.name)}</b><small>${esc(x.text)}${lk(x.url)}</small></li>`).join('')+'</ul>';
      return h}
    const m=L.main;
    let h=`<h3>${esc(r.short)} ${esc(sub)} ${esc(m.name)}</h3>`+(m.orders?`<div class="tw"><table class="otable"><thead><tr>${ORD.map(o=>`<th>${o}</th>`).join('')}</tr></thead><tbody><tr>${m.orders.map(v=>`<td>${amt(v)}</td>`).join('')}</tr></tbody></table></div>`:`<p class="note">${esc(m.text||'')}</p>`)+
      `<p class="kv"><b>받는 조건</b> ${esc(m.resid)}<br><b>지급 방식</b> ${esc(m.pay)}`+(L.dept?`<br><b>문의</b> ${esc(r.short)} ${esc(sub)} ${esc(L.dept)}`:'')+(m.url?`<br>${lk(m.url,'원문 보기')}`:'')+'</p>';
    if((L.extra||[]).length)h+='<h3>이 지역의 다른 지원</h3><ul class="nat">'+L.extra.map(x=>`<li><b>${esc(x.name)}</b><small>${esc(x.text)}${lk(x.url)}</small></li>`).join('')+'</ul>';
    if(src)h+=`<p class="src">출처: ${lk(src.url,esc(src.name))}. 시·군이 이후에 바꾼 내용은 반영되지 않았을 수 있으니, 신청 전 문의처에서 확인해 주세요.</p>`;
    return h;
  }
  function show(code,sub){
    const r=R[code];if(!r)return;
    B.$$('.rg,.rchip').forEach(e=>e.classList.toggle('on',e.dataset.c===code));
    if(sub&&!r.subs.includes(sub))sub=null;
    if(!sub&&r.subs.length===1)sub=r.subs[0];
    let h=`<div class="box"><h2>${esc(r.name)}</h2><p class="meta" style="margin:0 0 10px">사는 시·군·구를 골라 주세요.</p><div class="schips">`+
      r.subs.map(s=>`<button class="schip${s===sub?' on':''}" type="button" data-s="${esc(s)}">${esc(s)}</button>`).join('')+'</div>';
    if(sub){
      h+=cityBlock(code,r,sub);
      const pv=(D.province||{})[code]||[];
      if(pv.length)h+=`<h3>${esc(r.short)} 전체 공통</h3><ul class="nat">`+pv.map(x=>`<li><b>${esc(x.name)}</b><small>${esc(x.text)}${lk(x.url)}</small></li>`).join('')+'</ul>';
      h+='<h3>전국 공통으로 받는 지원 (2026년)</h3><ul class="nat">'+D.national.map(n=>`<li><b>${esc(n.name)}</b><small>${esc(n.text||n.desc)}${lk(n.url)}</small></li>`).join('')+'</ul>';
      const nn=((D.national_note||{})[code]||{})[sub];if(nn)h+=`<p class="note">${esc(nn)}</p>`;
      if(D.future)h+=`<p class="src">${esc(D.future.text)}${lk(D.future.url,'관련 소식')}</p>`;
    } else h+=cmpTable(code);
    panel.innerHTML=h+'</div>';
    panel.querySelectorAll('.schip,.cmp tr.c').forEach(b=>b.addEventListener('click',()=>go(code,b.dataset.s)));
  }
  function go(code,sub){const r=R[code];history.replaceState(null,'','#'+encodeURIComponent(r.short)+(sub?'/'+encodeURIComponent(sub):''));show(code,sub);
    if(matchMedia('(max-width:760px)').matches)panel.scrollIntoView({behavior:'smooth',block:'start'})}
  B.$$('.rg,.rchip').forEach(e=>{e.addEventListener('click',()=>go(e.dataset.c));e.addEventListener('keydown',k=>{if(k.key==='Enter'||k.key===' '){k.preventDefault();go(e.dataset.c)}})});
  const fromHash=()=>{const h=decodeURIComponent(location.hash.slice(1)).split('/');if(h[0]){const r=D.regions.find(r=>r.short===h[0]);if(r)show(r.code,h[1])}};
  fromHash();addEventListener('hashchange',fromHash);
});
