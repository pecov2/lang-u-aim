/* トップ: 前に使ったことのある人に、きょうの復習とつづきを出す */
(()=>{const el=document.getElementById('wb');if(!el)return;const N=JSON.parse(el.dataset.l),ls=K.langs();if(!ls.length)return;const sk=K.streak(),kd=K.get('kd',{});
const last={};Object.keys(kd).map(Number).sort((a,b)=>a-b).forEach(d=>{for(const l in kd[d])last[l]=d});
const r=ls.filter(l=>N[l]).map(l=>({l,d:K.due(l).length,w:K.learned(l),t:last[l]||0})).sort((a,b)=>b.d-a.d||b.t-a.t||b.w-a.w),due=r.reduce((a,x)=>a+x.d,0);if(!r.length)return;
el.innerHTML=`<div class="in"><p class="wb-t"><b>おかえりなさい。</b>${due?`きょうの復習は <b class="wb-n">${due}</b> 語です。`:'きょうの復習はありません。新しい単語に進めます。'}${sk.n>1?`<span>${sk.n}日つづいています</span>`:''}</p><p class="wb-l">${r.slice(0,3).map(x=>`<a href="/apps/words-${x.l}/${x.d?'?review=1':''}" style="--c:${N[x.l][1]}">${N[x.l][0]}${x.d?` ${x.d}語を復習`:'のつづき'} →</a>`).join('')}<a class="wb-m" href="/note/">学習ノート</a></p></div>`;el.hidden=false})();
