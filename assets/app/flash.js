(()=>{const D=window.KW;const W=D.words.filter(w=>w.xi),KEY='kf-'+D.lang,IDS=D.words.map(w=>w.id);
const $=s=>document.querySelector(s),app=$('#fa');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const get=(k,d)=>{try{const v=localStorage.getItem(k);return v===null?d:JSON.parse(v)}catch(_){return d}},put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}};
if(window.kqLink)kqLink.unify(D.lang);let mem=get(KEY,{})||{};const known=w=>(mem[w.id]||0)>=1,save=()=>{put(KEY,mem);if(window.kqLink)kqLink.fromF(D.lang,mem)};
let opt=Object.assign({ord:'lv'},get('kf-opt',{}));
/* 単語帳(クイズと同じ分け方。選択はこの端末に保存) */
const BOOKS=D.books||[],BK=KEY+'-book';const findB=id=>{for(const g of BOOKS)for(const b of g.b)if(b.id===id)return Object.assign({g:g.g,c:g.c},b);return null};
let book=null,WB=W;const setBook=(b,auto)=>{book=b;WB=b?b.ids.map(i=>D.words[i]).filter(w=>w&&w.xi):W;try{if(!auto||K.bookParam())localStorage.setItem(BK,b?b.id:'all')}catch(_){}};
try{const s=localStorage.getItem(BK),b=findB(K.bookParam()||s)||(!s&&!Object.keys(get(KEY,{})||{}).length?findB('x-first'):null);if(b)setBook(b,1)}catch(_){}
const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
/* 読み上げ(音量はクイズと共通) */
const NOVELTY=/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/i;
const pickVoice=(vs,lang)=>{const p=lang.slice(0,2).toLowerCase();let best=null,bs=-1;for(const v of vs){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(p))continue;let s=0;if(l===lang.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(NOVELTY.test(v.name))s-=10;if(s>bs){bs=s;best=v}}return bs>-5?best:null};
let VOL=1;const loadVol=()=>{try{const s=localStorage.getItem('kq-vol');if(s!==null)VOL=Math.min(1,Math.max(0,+s))}catch(_){}};loadVol();
const S=window.speechSynthesis;const say=t=>{if(!S||!t)return;S.cancel();const u=new SpeechSynthesisUtterance(K.bare(t));u.lang=D.tts;const v=pickVoice(S.getVoices(),D.tts);if(v)u.voice=v;u.rate=.95;u.volume=VOL;S.speak(u)};
const setVol=v=>{VOL=v;try{localStorage.setItem('kq-vol',String(v))}catch(_){};document.querySelectorAll('.q-vol output').forEach(o=>{o.textContent=Math.round(v*100)})};
const volUI=()=>`<label class="q-vol"><span aria-hidden="true">🔈</span><input type="range" min="0" max="1" step="0.05" value="${VOL}" aria-label="音量"><span aria-hidden="true">🔊</span><output>${Math.round(VOL*100)}</output></label>`;
const CJK=/^(ko|zh)$/.test(D.lang),ex_=x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const re_=w=>w.f?new RegExp(CJK?ex_(w.f):'(?<!\\p{L})'+ex_(w.f)+'(?!\\p{L})','giu'):new RegExp('(?<!\\p{L})'+ex_(w.w)+'\\p{L}*','giu');
const hl=w=>esc(w.e).replace(re_(w),m=>`<b class="qz-hl">${m}</b>`);
const pre=new Set(),preload=w=>{if(!w||pre.has(w.xi))return;pre.add(w.xi);const im=new Image();im.src=w.xi};
const ORDS=[['lv','やさしい順'],['rnd','ランダム'],['seq','単語帳の順']];
const seg=(k,items)=>`<div class="fc-seg" data-k="${k}">${items.map(([v,t])=>`<button type="button" data-v="${v}" class="${opt[k]===v?'on':''}" aria-pressed="${opt[k]===v}">${t}</button>`).join('')}</div>`;
const top_=()=>scrollTo({top:app.getBoundingClientRect().top+scrollY-80});
let st={on:false},last=null;
function home(){st.on=false;const n=WB.filter(known).length,todo=WB.length-n;
app.innerHTML=`<div class="q-card q-home fc-home">
${last&&last.n?`<p class="q-sync-ok">さっきは ${last.n}枚めくりました${last.ok>0?`(「覚えた」${last.ok}枚)`:''}</p>`:''}
${BOOKS.length?`<button type="button" class="q-book" id="bk" style="--bc:${book?book.c:'#5A6178'}"><span class="q-book-l">単語帳</span><b>${esc(book?book.t:'すべての単語')}</b>${book&&book.s?`<small>${esc(book.s)}</small>`:''}<span class="q-book-c">変更 ›</span></button>`:''}
<p class="q-stat">覚えたカード <b>${n}</b> / ${WB.length}枚<span class="q-bar"><i style="width:${WB.length?n/WB.length*100:0}%"></i></span></p>
${todo?`<button class="q-go" type="button" id="go">はじめる<small>まだ覚えていない${todo}枚を、続けてめくります</small></button>`:'<p class="fc-all">この単語帳のカードは、すべて覚えました！</p>'}
${n?`<button class="q-go fc-go2" type="button" id="rv">覚えたカードを見直す<small>${n}枚</small></button>`:''}
<p class="q-how">絵が出ると単語を読み上げます。タップするたびに 絵 → 答え → 次の絵 と進むので、止まらずに次々めくれます(左にスワイプで次へ、右にスワイプか「‹ 前へ」で戻る)。覚えたカードは「覚えた」を押しておくと、次からは出なくなります。押さなくても、そのまま次へ進めます。やめたいときは「‹ 戻る」。パソコンでは スペースか → で進む・← で戻る・↑ で覚えた。</p>
<p class="q-lbl">出す順番</p>${seg('ord',ORDS)}
<p class="q-lbl">読み上げの音量</p>${volUI()}
<p class="fc-quiz"><a href="/apps/words-${D.lang}/">覚えたら、四択クイズで確かめる →</a></p>
${window.kqSync?kqSync.panel():''}
${n?'<button class="q-reset" type="button" id="rs">記録を消す</button>':''}</div>`;
const bk=$('#bk');if(bk)bk.onclick=books;
app.querySelectorAll('.fc-seg button').forEach(b=>b.onclick=()=>{opt[b.parentNode.dataset.k]=b.dataset.v;put('kf-opt',opt);app.querySelectorAll('.fc-seg button').forEach(x=>{const on=x===b;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)})});
app.querySelectorAll('.q-vol input').forEach(r=>{r.oninput=()=>setVol(+r.value);r.onchange=()=>say(WB[0]&&WB[0].w)});
const unlock=()=>{if(S){const u=new SpeechSynthesisUtterance(' ');u.lang=D.tts;u.volume=0;S.speak(u)}};
const go=$('#go');if(go)go.onclick=()=>{unlock();start('new')};const rv=$('#rv');if(rv)rv.onclick=()=>{unlock();start('rev')};
if(window.kqSync)kqSync.bind(IDS,syncAsk);
const r=$('#rs');if(r)r.onclick=()=>{if(r.dataset.ok){mem={};save();last=null;home()}else{r.dataset.ok=1;r.textContent='もう一度押すと消えます'}}}
function syncAsk(d){kqSync.ask(app,d,()=>{mem=get(KEY,{})||{};loadVol();home()},home);top_()}
function books(){const cur=book?book.id:'';const row=(b,g)=>{const ws=b?b.ids.map(i=>D.words[i]).filter(w=>w&&w.xi):W,d=ws.filter(known).length,on=cur===(b?b.id:''),k=b?b.k:'全';
 return `<button type="button" class="bk2-r${on?' on':''}" style="--bc:${g?g.c:'#4A5468'}" data-b="${b?esc(b.id):''}" aria-pressed="${on}"><span class="bk2-k${k.length>3?' sm':''}">${esc(k)}</span><span class="bk2-m"><span class="bk2-t">${esc(b?b.t:'すべての単語')}${on?'<em>学習中</em>':''}</span>${b&&b.s?`<span class="bk2-s">${esc(b.s)}</span>`:''}<span class="bk2-bar"><i style="width:${ws.length?d/ws.length*100:0}%"></i></span></span><span class="bk2-c"><b>${d}</b>/${ws.length}枚</span></button>`};
app.innerHTML=`<div class="bk2"><div class="bk-top"><button type="button" class="qz-back">‹ 戻る</button><p>単語帳を選ぶ</p></div>
<div class="bk2-list">${row(null,null)}</div>
${BOOKS.map(g=>`<section class="bk2-sec" style="--bc:${g.c}"><h3 class="bk2-h">${esc(g.g)}<small>${g.b.length}冊</small></h3><div class="bk2-list">${g.b.map(b=>row(b,g)).join('')}</div></section>`).join('')}
<p class="small bk-note">試験別の単語帳は、CEFR(A1〜C1)をもとにした難しさの目安で分けたもので、各試験の公式の単語リストではありません。be動詞・代名詞・前置詞のような絵にしにくい語は入っていません。<a href="/apps/phrases-${D.lang}/#kihon">骨組みのことば</a>にまとめてあります。</p></div>`;
app.querySelector('.qz-back').onclick=home;
app.querySelectorAll('.bk2-r').forEach(c=>c.onclick=()=>{setBook(c.dataset.b?findB(c.dataset.b):null);home();top_()});top_()}
/* 枚数は決めずに、山札から続けてめくる。タップで 絵→答え→次へ。「覚えた」は流れを止めない別ボタン */
function start(mode){try{if(book&&!localStorage.getItem(BK))localStorage.setItem(BK,book.id)}catch(_){}const ks=mode==='rev'?K.ensure(D.lang):{},dd=w=>ks[w.id]?ks[w.id][1]:0;let ws=mode==='rev'?shuf(WB.filter(known)).sort((a,b)=>dd(a)-dd(b)):WB.filter(w=>!known(w));if(mode!=='rev'&&opt.ord!=='seq')ws=shuf(ws);if(mode!=='rev'&&opt.ord==='lv')ws.sort((a,b)=>a.l-b.l);
 if(!ws.length)return home();st={on:true,mode,pool:ws,i:0,ok:0,total:ws.length,flip:false,busy:false};last={n:0,ok:0};card(true);top_()}
function front(w){return `<div class="fc-face fc-f"><img class="fc-img" src="${w.xi}" alt="" width="400" height="300"><button class="say fc-say" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="もう一度聞く">▶</button></div>`}
function back(w){return `<div class="fc-face fc-b"><div class="fc-bd">
<p class="wc-w"><b lang="${D.tts}">${esc(w.w)}</b><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="単語を読み上げる">▶</button></p>
${w.ipa?`<p class="wc-ipa">${esc(w.ipa)}</p>`:''}<p class="wc-m"><span>${D.ps[w.p]}</span>${esc(w.m)}</p>
${w.e?`<div class="wc-ex"><p lang="${D.tts}"><span>${hl(w)}</span><button class="say sm" type="button" data-say="${esc(w.e)}" data-lang="${D.tts}" aria-label="例文を読み上げる">▶</button></p><p class="wc-t">${esc(w.t)}</p></div>`:''}</div></div>`}
const cur=()=>st.pool[st.i];
function acts(){const a=app.querySelector('.fc-acts');if(!a)return;const on=known(cur());
 const can=st.flip||st.i>0;
 a.innerHTML=`<button type="button" class="fc-pv"${can?'':' disabled'} aria-label="前へ">‹ 前へ<small>←</small></button><button type="button" class="fc-mk${on?' on':''}" aria-pressed="${on}">${on?'✓ 覚えた':'覚えた'}<small>↑</small></button><button type="button" class="q-go fc-nx">${st.flip?'次へ ›':'めくる'}<small>${st.flip?'→':'スペース'}</small></button>`;
 a.querySelector('.fc-pv').onclick=prev;a.querySelector('.fc-mk').onclick=mark;a.querySelector('.fc-nx').onclick=step}
function head(){st.ok=st.pool.filter(known).length;return `<p class="fc-cnt"><span class="fc-ok-n">覚えた <b>${st.ok}</b></span><span>のこり <b>${st.total-st.i}</b>枚</span></p>`}
function card(first,face,from){const w=cur();st.flip=!!face;st.busy=false;
if(first||!app.querySelector('.fc')){app.innerHTML=`<div class="fc"><div class="qz-top"><button type="button" class="qz-back">‹ 戻る</button><div class="fc-head"></div></div>
<div class="qz-prog"><i></i></div><div class="fc-stage"><div class="fc-card" tabindex="0" role="button"></div></div><div class="fc-acts"></div></div>`;
 app.querySelector('.qz-back').onclick=home;bindCard()}
app.querySelector('.fc-head').innerHTML=head();app.querySelector('.qz-prog i').style.width=(st.i/st.total*100)+'%';
const c=app.querySelector('.fc-card');c.style.transition='none';c.style.transform='';c.style.opacity='';c.className='fc-card '+(from?'inl':'in');
c.setAttribute('aria-label',st.flip?'次のカードへ':'カードをめくる');c.innerHTML=st.flip?back(w):front(w);
void c.offsetWidth;c.style.transition='';acts();
st.pool.slice(st.i+1,st.i+5).forEach(preload);if(!st.flip)say(w.w);
try{c.focus({preventScroll:true})}catch(_){}}
function bindCard(){const c=app.querySelector('.fc-card');
let sx=null,sy=0,dx=0,drag=false;
c.onpointerdown=e=>{if(st.busy||e.target.closest('button')||e.button>0)return;sx=e.clientX;sy=e.clientY;dx=0;drag=false};
c.onpointermove=e=>{if(sx===null)return;dx=e.clientX-sx;if(!drag&&Math.abs(dx)>10&&Math.abs(dx)>Math.abs(e.clientY-sy)){drag=true;try{c.setPointerCapture(e.pointerId)}catch(_){}}
 if(drag){c.style.transition='none';c.style.transform=`translateX(${dx}px) rotate(${dx/18}deg)`}};
c.onpointerup=()=>{if(sx===null)return;const was=drag;sx=null;c.style.transition='';
 if(!was){step();return}if(dx<-70)next(-1);else if(dx>70&&(st.flip||st.i>0))prev();else c.style.transform=''};
c.onpointercancel=()=>{sx=null;c.style.transition='';c.style.transform=''};
c.onkeydown=e=>{if(e.target===c&&e.key==='Enter'){e.preventDefault();step()}}}
/* タップ1回ごとに進む: 表なら裏へ、裏なら次の絵へ */
function step(){if(st.busy||!st.on)return;st.flip?next(-1):flip()}
function flip(to){if(to===undefined)to=true;if(st.busy||!st.on||st.flip===to)return;const c=app.querySelector('.fc-card');if(!c)return;const w=cur();st.busy=true;c.classList.remove('in','inl');c.classList.add('turn');
 setTimeout(()=>{st.flip=to;c.innerHTML=to?back(w):front(w);c.setAttribute('aria-label',to?'次のカードへ':'カードをめくる');
  c.classList.remove('turn');c.classList.add('turn2');acts();st.busy=false;if(!to)say(w.w)},70);
 setTimeout(()=>c.classList.remove('turn2'),160)}
function next(dir){if(st.busy||!st.on)return;st.busy=true;const c=app.querySelector('.fc-card');
 c.style.transition='transform .12s ease-in,opacity .12s';c.style.transform=`translateX(${dir>0?120:-120}%) rotate(${dir>0?12:-12}deg)`;c.style.opacity='0';
 st.i++;last.n=Math.max(last.n,st.i);if(st.i>(st.far||0)){st.far=st.i;K.log(D.lang,1)}setTimeout(()=>st.i<st.total?card():finish(),120)}
/* 戻る: 裏なら表へ、表なら前のカードの答えへ */
function prev(){if(st.busy||!st.on)return;if(st.flip){flip(false);return}if(st.i<1){const c=app.querySelector('.fc-card');if(c)c.style.transform='';return}
 st.busy=true;const c=app.querySelector('.fc-card');c.style.transition='transform .12s ease-in,opacity .12s';c.style.transform='translateX(120%) rotate(12deg)';c.style.opacity='0';
 st.i--;setTimeout(()=>card(false,true,1),120)}
/* 「覚えた」はいつでも付け外しできる。押しても次へは進まない */
function mark(){if(!st.on)return;const w=cur();if(known(w)){mem[w.id]=0;last.ok--}else{mem[w.id]=Math.max(1,mem[w.id]||0);last.ok++}save();acts();app.querySelector('.fc-head').innerHTML=head();
 const b=app.querySelector('.fc-mk');if(b){b.classList.add('pop');setTimeout(()=>b.classList.remove('pop'),180)}}
function finish(){st.on=false;app.innerHTML=`<div class="q-card q-res"><p class="q-score"><b>${st.total}</b>枚</p><p class="q-msg">${st.mode==='rev'?'覚えたカードを、ひととおり見直しました！':'この単語帳のカードを、ひととおりめくりました！'}</p>
<p class="small">「覚えた」が付いているカードは${st.pool.filter(known).length}枚です。覚えたカードは、いつでも「覚えたカードを見直す」で復習できます。</p>
<button class="q-go" type="button" id="back">最初の画面へ</button><p class="fc-quiz"><a href="/apps/words-${D.lang}/">四択クイズで確かめる →</a></p></div>`;last=null;$('#back').onclick=home;top_()}
document.addEventListener('keydown',e=>{if(!st.on||e.altKey||e.ctrlKey||e.metaKey)return;const t=e.target;if(t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'))return;
 if((e.key===' '&&!(t&&t.tagName==='BUTTON'))||e.key==='ArrowRight'){e.preventDefault();step()}else if(e.key==='ArrowLeft'){e.preventDefault();prev()}else if(e.key==='ArrowUp'){e.preventDefault();mark()}});
if(!W.length){app.innerHTML='<p class="small">カードがありません。</p>';return}
const chk=async()=>{const d=window.kqSync?await kqSync.fromHash(IDS):null;if(d){syncAsk(d);return true}return false};
window.addEventListener('hashchange',()=>chk());
chk().then(ok=>{if(!ok)home()})})();
