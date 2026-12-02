// 육아사전 공통 스크립트: 쌍둥이 전환, 숫자 표시, 데이터 읽기
const B={
  $:s=>document.querySelector(s),$$:s=>[...document.querySelectorAll(s)],
  won:n=>isFinite(n)?Math.round(n).toLocaleString('ko-KR')+'원':'-',
  num:v=>{const n=parseFloat(String(v).replace(/,/g,''));return isFinite(n)?n:NaN},
  data:id=>JSON.parse(document.getElementById(id).textContent),
  kids:1,subs:[],
  onKids(f){this.subs.push(f);f(this.kids)},
  setKids(k){this.kids=k;document.body.classList.toggle('twin-on',k>1);
    const b=this.$('#twin');if(b){b.setAttribute('aria-pressed',k>1);b.querySelector('span').textContent=k>1?'쌍둥이 켜짐':'쌍둥이'}
    try{localStorage.setItem('kids',k)}catch(e){}
    this.subs.forEach(f=>f(k))}
};
document.addEventListener('DOMContentLoaded',()=>{
  let k=1;try{k=parseInt(localStorage.getItem('kids'))||1}catch(e){}
  B.setKids(k>1?2:1);
  const b=B.$('#twin');if(b)b.addEventListener('click',()=>B.setKids(B.kids>1?1:2));
});
// 유튜브 영상: 누르면 화면 가운데에 플레이어를 띄운다. 바깥이나 닫기를 누르면 닫힌다
document.addEventListener('click',e=>{const b=e.target.closest('.yt');if(!b)return;const m=document.createElement('div');m.className='ytm';m.innerHTML='<div><button type="button">닫기 ✕</button><iframe allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>';const f=m.querySelector('iframe');f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.id+'?autoplay=1&rel=0';f.title=b.title;m.addEventListener('click',ev=>{if(ev.target===m||ev.target.tagName==='BUTTON')m.remove()});document.body.appendChild(m)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){const m=document.querySelector('.ytm');if(m)m.remove()}});
