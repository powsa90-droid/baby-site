// 지원금: 시도 지도 → 시군구 → 내용. 주소 뒤 #시도/시군구 로 바로 열 수 있다.
document.addEventListener('DOMContentLoaded',()=>{
  const D=B.data('d-sub'),R=Object.fromEntries(D.regions.map(r=>[r.code,r])),panel=B.$('#panel');
  const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  function show(code,sub){
    const r=R[code];if(!r)return;
    B.$$('.rg,.rchip').forEach(e=>e.classList.toggle('on',e.dataset.c===code));
    if(sub&&!r.subs.includes(sub))sub=null;
    if(!sub&&r.subs.length===1)sub=r.subs[0];
    let h=`<div class="box"><h2>${esc(r.name)}</h2><p class="meta" style="margin:0 0 10px">사는 시·군·구를 골라 주세요.</p><div class="schips">`+
      r.subs.map(s=>`<button class="schip${s===sub?' on':''}" type="button" data-s="${esc(s)}">${esc(s)}</button>`).join('')+'</div>';
    if(sub){
      const loc=(D.local[code]||{})[sub];
      h+=`<h3>${esc(r.short)} ${esc(sub)}에서 추가로 받는 지원</h3>`+(loc&&loc.length?'<ul class="nat">'+loc.map(x=>`<li><b>${esc(x.name)}</b> ${esc(x.amount||'')}<small>${esc(x.desc||'')} ${x.url?`<a href="${x.url}" rel="nofollow noopener" target="_blank">원문</a>`:''}</small></li>`).join('')+'</ul>'
        :'<p class="meta">이 지역의 출산·육아 지원금은 지자체 공고 원문을 확인하는 중입니다. 확인한 금액만 기준일·원문 링크와 함께 올립니다.</p>')+
      '<h3>전국 공통으로 받는 지원</h3><ul class="nat">'+D.national.map(n=>`<li><b>${esc(n.name)}</b><small>${esc(n.desc)}</small></li>`).join('')+'</ul>'+
      '<p class="meta">금액과 대상은 해마다 바뀌어, 정부 원문을 확인한 뒤 숫자를 올립니다. 지금은 '+D.links.map(l=>`<a href="${l[1]}" rel="noopener" target="_blank">${l[0]}</a>`).join(', ')+'에서 확인해 주세요.</p>';
    }
    panel.innerHTML=h+'</div>';
    panel.querySelectorAll('.schip').forEach(b=>b.addEventListener('click',()=>go(code,b.dataset.s)));
  }
  function go(code,sub){const r=R[code];history.replaceState(null,'','#'+encodeURIComponent(r.short)+(sub?'/'+encodeURIComponent(sub):''));show(code,sub);
    if(matchMedia('(max-width:760px)').matches)panel.scrollIntoView({behavior:'smooth',block:'start'})}
  B.$$('.rg,.rchip').forEach(e=>{e.addEventListener('click',()=>go(e.dataset.c));e.addEventListener('keydown',k=>{if(k.key==='Enter'||k.key===' '){k.preventDefault();go(e.dataset.c)}})});
  const h=decodeURIComponent(location.hash.slice(1)).split('/');
  if(h[0]){const r=D.regions.find(r=>r.short===h[0]);if(r)show(r.code,h[1])}
});
