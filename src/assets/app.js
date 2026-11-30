// 육아노트 공통 스크립트: 쌍둥이 전환, 숫자 표시, 데이터 읽기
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
