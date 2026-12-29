/* 言語ページの「道すじ」: 端末の記録から進み具合を出す */
(()=>{const sec=document.querySelector('.pts');if(!sec)return;const lg=sec.dataset.lang,q=K.get('kq-'+lg,{}),a=K.get('ka-'+lg,{}),p=K.get('kp-'+lg,{}),l=K.get('kl-'+lg,{});let next=null,any=false;
sec.querySelectorAll('.pt').forEach(li=>{const d=JSON.parse(li.dataset.p),g=li.querySelector('.pt-g');let n=0,m=d.n||d.ids.length;
 if(d.k==='letters')n=Object.values(a).filter(v=>v>=2).length;else if(d.k==='phr')n=d.ids.filter(i=>p[i]).length;else if(d.k==='words')n=d.ids.filter(i=>(q[i]||0)>=2).length;else if(d.k==='listen')n=d.ids.filter(i=>(l[i]||0)>=1).length;else n=Object.values(q).filter(v=>v>=2).length;
 const r=Math.min(1,n/m);if(n){any=true;g.hidden=false;g.innerHTML=`<b>${n}</b><small>${d.k==='all'?'語':' / '+m}</small><span class="q-bar"><i style="width:${r*100}%"></i></span>`}
 li.classList.toggle('done',r>=.9);if(!next&&r<.9)next=li});
if(any&&next)next.classList.add('now');
const n=K.due(lg).length,b=sec.querySelector('.pt-due');if(n){b.hidden=false;b.innerHTML=`<a href="/apps/words-${lg}/?review=1">きょうの復習 <b>${n}</b>語 →</a>`}})();
