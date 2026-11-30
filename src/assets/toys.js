document.addEventListener('DOMContentLoaded',()=>{
  const T=B.data('d-toys').items;
  function draw(){
    const m=B.num(B.$('#mo').value);let n=0;
    T.forEach((t,i)=>{const el=document.getElementById('t-'+i);el.classList.remove('on','off');if(!isFinite(m))return;
      const ok=m>=t.from&&(t.to===null||m<=t.to);el.classList.add(ok?'on':'off');if(ok)n++});
    B.$('#momsg').textContent=isFinite(m)?`${m}개월이 제조사 권장 월령에 들어가는 장난감은 ${n}개입니다.`:'';
  }
  B.$('#mo').addEventListener('input',draw);draw();
});
