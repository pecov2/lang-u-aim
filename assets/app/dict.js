/* 11言語ことばくらべ: 日本語・英語・外国語から1語を探し、絵1枚と11言語をならべて聞く。データは /apps/data/x/ */
(()=>{const C=JSON.parse(document.getElementById('kbd').textContent),L=C.langs,X='/apps/data/x/',V='?v='+C.v;
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const inp=$('#kq'),box=$('#kr'),card=$('#kc');
const S=window.speechSynthesis;const pick=l=>{let b=null,bs=-1;if(S)for(const v of S.getVoices()){const c=v.lang.replace('_','-').toLowerCase();if(!c.startsWith(l.slice(0,2).toLowerCase()))continue;let s=1;if(c===l.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/i.test(v.name))s-=10;if(s>bs){bs=s;b=v}}return b};
let seq=0;const clean=t=>t.replace(/\s*[（(][^）)]*[）)]/g,'');
const say=(t,l,end)=>{if(!S)return end&&end();S.cancel();const u=new SpeechSynthesisUtterance(clean(t));u.lang=l;const v=pick(l);if(v)u.voice=v;u.rate=.85;u.volume=+K.get('kq-vol',1);if(end){u.onend=end;u.onerror=end}S.speak(u)};
/* 文字をそろえる: 全角半角・大文字小文字・カタカナ・アクセント記号 */
const hira=s=>s.replace(/[ァ-ヶ]/g,c=>String.fromCharCode(c.charCodeAt(0)-96));
const norm=s=>hira(s.normalize('NFKC').toLowerCase()).trim(),flat=s=>s.normalize('NFD').replace(/[\u0300-\u036f\u064b-\u0652ʾʿ'’]/g,'').normalize('NFC').toLowerCase().replace(/[أإآ]/g,'ا').replace(/ё/g,'е').trim();
const strip=s=>s.replace(/^(el|la|los|las|le|les|il|lo|i|gli|der|die|das|o|a|os|as|un|une|una|the|an) (?=\S)/,'').replace(/^(l|un)['’]/,'').replace(/^ال(?=..)/,'');
let W=null,at={},forms=null,list=[],cur=-1,limit=60;const parts={};
const j=u=>fetch(X+u+V).then(r=>{if(!r.ok)throw r.status;return r.json()});
const ready=j('index.json').then(d=>{W=d.words.map((a,i)=>{const w={i,id:a[0],en:a[1]||a[0],m:a[2],l:a[5],th:a[6],p:a[7]};w.a=a[2].replace(/[(（][^)）]*[)）]/g,'').split(/[・、,／/]/).map(norm).filter(Boolean);w.b=(a[3]+' '+a[4]).split(' ').map(norm).filter(Boolean);w.e=flat(w.en);at[w.id]=i;return w})}).catch(()=>{box.innerHTML='<p class="q-load">単語を読み込めませんでした。通信を確かめて、もう一度開いてください。</p>'});
const isJa=q=>/[\u3041-\u30ff\u4e00-\u9fff々]/.test(q);
function find(q){const n=norm(q),e=strip(flat(q)),ja=isJa(q);const r=[];
 for(const w of W){let s=0;if(ja){if(w.a.includes(n))s=100;else if(w.b.includes(n))s=88;else if(w.a.some(t=>t.startsWith(n)))s=60;else if(w.b.some(t=>t.startsWith(n)))s=50;else if(n.length>1&&w.a.some(t=>t.includes(n)))s=40;else if(n.length>1&&w.b.some(t=>t.includes(n)))s=25}
  else{if(w.e===e)s=100;else if(w.e.startsWith(e))s=60;else if(e.length>1&&w.e.split(' ').some(t=>t.startsWith(e)))s=45;else if(e.length>2&&w.e.includes(e))s=20}
  if(s)r.push([s-w.l*3-Math.min(9,w.m.length/3),w.i])}
 return r}
function findF(q){const e=strip(flat(q)),r=[];for(const k in forms)forms[k].forEach((t,i)=>{if(!t)return;let s=0;for(const x of t.f)if(x===e){s=96;break}else if(e.length>1&&x.startsWith(e))s=Math.max(s,42);if(s)r.push([s-W[i].l*3,i,k])});return r}
function merge(r){const m=new Map();r.sort((a,b)=>b[0]-a[0]).forEach(x=>{const o=m.get(x[1]);if(!o)m.set(x[1],{i:x[1],ks:x[2]?[x[2]]:[]});else if(x[2])o.ks.push(x[2])});return [...m.values()]}
async function loadForms(){if(forms)return;const d=await j('forms.json');forms={};for(const k in d)forms[k]=d[k].map(t=>{if(!t)return null;const v=new Set();v.add(strip(flat(t)));const b=t.replace(/[（(][^）)]*[）)]/g,'');if('ko zh ru hi ar'.includes(k)){const m=/^([^\u0020-\u024f\u1e00-\u1eff]+(?: [^\u0020-\u024f\u1e00-\u1eff]+)*)\s*(.*)$/.exec(b);if(m){v.add(strip(flat(m[1])));if(m[2]){v.add(flat(m[2]));v.add(flat(m[2]).replace(/ /g,''))}}}else{v.add(strip(flat(b)));b.split(/[,/]/).forEach(x=>v.add(strip(flat(x))))}return {f:[...v].filter(Boolean)}})}
let tk=0,theme='',label='';
async function search(q){q=q.trim();const me=++tk;await ready;if(!W||me!==tk)return;limit=60;if(!q){browse(theme||'first');return}
 let r=find(q);if(!r.length){const q2=q.replace(/^[おご御](?=.)/,'').replace(/(さん|さま|ちゃん|する|な|の|です|ます)$/,'');if(q2&&q2!==q)r=find(q2)}const ja=isJa(q),han=/^[\u4e00-\u9fff]+$/.test(q);list=merge(r);label=`「${q}」`;draw(!ja);
 if(!ja||(!list.length&&han)){try{await loadForms()}catch(_){return}if(me!==tk)return;list=merge([...r,...findF(q)]);draw()}}
function browse(t){theme=t;list=(t==='first'?C.first.map(id=>at[id]):W.filter(w=>w.th===t).sort((a,b)=>a.l-b.l||a.i-b.i).map(w=>w.i)).map(i=>({i,ks:[]}));label=t==='first'?'はじめの100語':(C.themes[t]||'');$$('#kt button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.t===t&&!inp.value.trim()));draw()}
function draw(wait){if(inp.value.trim())$$('#kt button').forEach(b=>b.setAttribute('aria-pressed',false));const n=list.length;
 box.innerHTML=`<p class="kb-n" aria-live="polite">${esc(label)} <b>${n}</b>語${wait?'<span>・ほかの言語も探しています…</span>':''}</p>`+(n?`<ul class="kb-g">${list.slice(0,limit).map((o,j)=>{const w=W[o.i];return `<li><button type="button" data-j="${j}"${cur===o.i?' class="on"':''}>${w.th==='ph'?'<em class="kb-ph" aria-hidden="true">“ ”</em>':`<img src="/img/words/ex/${K.slug(w.id)}.svg" alt="" loading="lazy" width="120" height="90">`}<b>${esc(w.m)}</b><span lang="en">${esc(w.en)}</span>${o.ks.length?`<i>${o.ks.slice(0,3).map(k=>L.find(x=>x[0]===k)[1]).join('・')}で一致</i>`:''}</button></li>`}).join('')}</ul>${n>limit?`<button type="button" class="q-sub kb-m">つづきを見る(あと${n-limit}語)</button>`:''}`:wait?'':`<p class="kb-e">見つかりませんでした。別の言い方(「医者」→「医師」など)や、短い形でも試してみてください。</p>`);
 $$('.kb-g button',box).forEach(b=>b.onclick=()=>open(list[+b.dataset.j].i,true));const m=$('.kb-m',box);if(m)m.onclick=()=>{limit+=60;draw()}}
const load=n=>parts[n]||(parts[n]=j(n+'.json').catch(e=>{delete parts[n];throw e}));
let hide=new Set(K.get('k-dl',[]));
async function open(i,push){cur=i;seq++;if(S)S.cancel();const w=W[i];const id='#'+encodeURIComponent(w.id);if(push&&location.hash!==id)history.pushState(null,'',id);let d;try{d=(await load(i/50|0))[i%50]}catch(_){card.innerHTML='<p class="q-load">読み込めませんでした。もう一度押してください。</p>';card.hidden=false;return}if(cur!==i)return;
 const on=L.map((l,j)=>[l,d[j]]).filter(x=>x[1]),pos=list.findIndex(o=>o.i===i);card.hidden=false;
 card.innerHTML=`<div class="kb-l">${w.th==='ph'?'<em class="kb-ph" aria-hidden="true">“ ”</em>':`<img src="/img/words/ex/${K.slug(w.id)}.svg" alt="${esc(w.m)}" width="320" height="240">`}<h2>${esc(w.m)}</h2><p class="kb-p">${esc(C.pos[w.p]||'')}<span>${esc(C.themes[w.th]||'')}</span></p>
<button type="button" class="q-go kb-all">▶ 続けて聞く<small>${on.length-on.filter(x=>hide.has(x[0][0])).length}言語</small></button>
<div class="kb-nv"><button type="button" class="p"${pos>0?'':' disabled'}>← 前</button><button type="button" class="x">とじる</button><button type="button" class="n"${pos>=0&&pos<list.length-1?'':' disabled'}>次 →</button></div></div>
<div class="kb-r"><ul class="kb-w">${on.map(([l,r])=>{const st=(K.get('kq-'+l[0],{})[w.id]||0)>=2;return `<li data-l="${l[0]}" style="--c:${l[3]}"${hide.has(l[0])?' hidden':''}><button type="button" class="kb-s" aria-label="${esc(l[1])}で聞く"><span class="kb-k">${esc(l[1])}</span><span class="kb-t"><b lang="${l[2]}"${l[0]==='ar'?' dir="rtl"':''}>${esc(r[0])}</b><small>${esc(r[1])}${r[2]!==w.m?`<em>${esc(r[2])}</em>`:''}</small></span>${st?'<i class="kb-ok" title="習得済み">✓</i>':''}<i class="kb-pl">▶</i></button>${r[3]?`<details><summary>例文</summary><p><button type="button" class="say sm" data-say="${esc(r[3])}" aria-label="例文を聞く">▶</button><span><b lang="${l[2]}"${l[0]==='ar'?' dir="rtl"':''}>${esc(r[3])}</b><small>${esc(r[4])}</small></span></p><a href="/apps/words-${l[0]}/">${esc(l[1])}の単語クイズへ →</a></details>`:w.th==='ph'?`<a class="kb-pg" href="/apps/phrases-${l[0]}/#${w.id}">くわしく</a>`:''}</li>`}).join('')}</ul>
<details class="kb-f"><summary>表示する言語をえらぶ</summary><p>${L.map(l=>`<label><input type="checkbox" value="${l[0]}"${hide.has(l[0])?'':' checked'}>${esc(l[1])}</label>`).join('')}</p></details></div>`;
 const row=k=>$(`[data-l="${k}"]`,card);
 on.forEach(([l,r])=>{const e=row(l[0]);$('.kb-s',e).onclick=()=>{seq++;mark();say(r[0],l[2])};const ex=$('.say',e);if(ex)ex.onclick=()=>{seq++;mark();say(r[3],l[2])}});
 const mark=k=>$$('.kb-w li',card).forEach(e=>e.classList.toggle('now',e.dataset.l===k));
 $('.kb-all',card).onclick=()=>{const me=++seq;const q=on.filter(x=>!hide.has(x[0][0]));let n=0;const go=()=>{if(me!==seq)return;if(n>=q.length){mark();return}const [l,r]=q[n++];mark(l[0]);let ok=0;const nx=()=>{if(!ok&&me===seq){ok=1;setTimeout(go,350)}};say(r[0],l[2],nx);setTimeout(nx,5000)};go()};
 $('.p',card).onclick=()=>open(list[pos-1].i,true);$('.n',card).onclick=()=>open(list[pos+1].i,true);$('.x',card).onclick=()=>{seq++;if(S)S.cancel();card.hidden=true;cur=-1;history.pushState(null,'',location.pathname);$$('.kb-g .on',box).forEach(b=>b.classList.remove('on'))};
 $$('.kb-f input',card).forEach(c=>c.onchange=()=>{const v=$$('.kb-f input',card).filter(x=>!x.checked).map(x=>x.value);if(v.length===L.length){c.checked=true;return}hide=new Set(v);K.put('k-dl',v);on.forEach(([l])=>row(l[0]).hidden=hide.has(l[0]));$('.kb-all small',card).textContent=on.filter(x=>!hide.has(x[0][0])).length+'言語'});
 $$('.kb-g button',box).forEach(b=>b.classList.toggle('on',list[+b.dataset.j].i===i));
 const y=card.getBoundingClientRect().top;if(y<0||y>innerHeight*.45)card.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
let deb;inp.oninput=()=>{clearTimeout(deb);deb=setTimeout(()=>search(inp.value),140)};$('#kf').onsubmit=e=>{e.preventDefault();clearTimeout(deb);search(inp.value).then(()=>{if(list[0]){inp.blur();open(list[0].i,true)}})};
$$('#kt button').forEach(b=>b.onclick=async()=>{inp.value='';await ready;limit=60;browse(b.dataset.t)});
$('#kx').onclick=async()=>{await ready;const p=W.filter(w=>w.l<=2&&w.th!=='ph');open(p[Math.random()*p.length|0].i,true)};
$$('[data-w]').forEach(b=>b.onclick=async e=>{e.preventDefault();await ready;open(at[b.dataset.w],true)});
const byHash=async()=>{await ready;if(!W)return;let id='';try{id=decodeURIComponent(location.hash.slice(1))}catch(_){}if(id in at)open(at[id]);else if(!id)card.hidden=true};
window.addEventListener('popstate',byHash);window.addEventListener('hashchange',byHash);
ready.then(()=>{if(!W)return;const q=new URLSearchParams(location.search).get('q');if(q){inp.value=q;search(q)}else browse('first');byHash()});
})();
