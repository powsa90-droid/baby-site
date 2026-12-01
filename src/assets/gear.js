// 국민템 사용 시기: 대여·구매 비교
document.addEventListener('DOMContentLoaded',()=>{
  function calc(k){
    const buy=B.num(B.$('#r-buy').value),sell=B.num(B.$('#r-sell').value)||0,rent=B.num(B.$('#r-rent').value),mo=B.num(B.$('#r-mo').value);
    if(!isFinite(buy)||!isFinite(rent)||!isFinite(mo)){B.$('#r-res').innerHTML='<p class="meta">구매가, 월 대여료, 쓸 개월 수를 넣어 주세요.</p>';return}
    const b=(buy-sell)*k,r=rent*mo*k,even=rent>0?(buy-sell)/rent:NaN;
    B.$('#r-res').innerHTML=`<div class="stat ${b<=r?'hot':''}"><small>사서 쓰고 되팔기 (${k}개)</small><b>${B.won(b)}</b></div>
    <div class="stat ${r<b?'hot':''}"><small>${mo}개월 대여 (${k}개)</small><b>${B.won(r)}</b></div>
    <div class="stat"><small>차이</small><b>${B.won(Math.abs(b-r))}</b></div>
    <div class="stat"><small>대여가 유리한 기간</small><b>${isFinite(even)?even.toFixed(1)+'개월 미만':'-'}</b></div>`;
  }
  B.$$('.calc input').forEach(i=>i.addEventListener('input',()=>calc(B.kids)));B.onKids(calc);
});
