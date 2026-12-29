(()=>{const D=window.KW;const W=D.words.filter(w=>w.e),KEY='kl-'+D.lang,IDS=D.words.map(w=>w.id);
const $=s=>document.querySelector(s),app=$('#la');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const get=(k,d)=>{try{const v=localStorage.getItem(k);return v===null?d:JSON.parse(v)}catch(_){return d}},put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}};
let rec=get(KEY,{})||{};const best=w=>rec[w.id]||0,perfect=w=>best(w)>=3,save=()=>put(KEY,rec);
let opt=Object.assign({ord:'lv'},get('kl-opt',{}));
/* 単語帳(クイズと同じ分け方。選択はこの端末に保存) */
const BOOKS=D.books||[],BK=KEY+'-book';const findB=id=>{for(const g of BOOKS)for(const b of g.b)if(b.id===id)return Object.assign({g:g.g,c:g.c},b);return null};
let book=null,WB=W;const setBook=(b,auto)=>{book=b;WB=b?b.ids.map(i=>D.words[i]).filter(w=>w&&w.e):W;try{if(!auto||K.bookParam())localStorage.setItem(BK,b?b.id:'all')}catch(_){}};
try{const s=localStorage.getItem(BK),b=findB(K.bookParam()||s)||(!s&&!Object.keys(rec).length?findB('x-first'):null);if(b)setBook(b,1)}catch(_){}
const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
/* 読み上げ(音量はクイズと共通) */
const NOVELTY=/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/i;
const pickVoice=(vs,lang)=>{const p=lang.slice(0,2).toLowerCase();let best=null,bs=-1;for(const v of vs){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(p))continue;let s=0;if(l===lang.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(NOVELTY.test(v.name))s-=10;if(s>bs){bs=s;best=v}}return bs>-5?best:null};
let VOL=1;const loadVol=()=>{try{const s=localStorage.getItem('kq-vol');if(s!==null)VOL=Math.min(1,Math.max(0,+s))}catch(_){}};loadVol();
const S=window.speechSynthesis;const say=(t,r)=>{if(!S||!t)return;S.cancel();const u=new SpeechSynthesisUtterance(t);u.lang=D.tts;const v=pickVoice(S.getVoices(),D.tts);if(v)u.voice=v;u.rate=r||.95;u.volume=VOL;S.speak(u)};
const setVol=v=>{VOL=v;try{localStorage.setItem('kq-vol',String(v))}catch(_){};document.querySelectorAll('.q-vol output').forEach(o=>{o.textContent=Math.round(v*100)})};
const volUI=()=>`<label class="q-vol"><span aria-hidden="true">🔈</span><input type="range" min="0" max="1" step="0.05" value="${VOL}" aria-label="音量"><span aria-hidden="true">🔊</span><output>${Math.round(VOL*100)}</output></label>`;
/* 文を単語に分ける。中国語は単語リストの語を長い順に当てて区切る */
const ZH=D.lang==='zh',HAN=/\p{Script=Han}/u,WRE=/[\p{L}\p{M}\p{N}]+(?:['’\-][\p{L}\p{M}\p{N}]+)*/gu;
const DICT=new Set();let ML=1;if(ZH)D.words.forEach(w=>[w.w,w.f].forEach(x=>{if(x&&x.length>1&&x.length<=6&&[...x].every(c=>HAN.test(c))){DICT.add(x);ML=Math.max(ML,x.length)}}));
const seg=s=>{const r=[];let i=0;while(i<s.length){let n=1;if(HAN.test(s[i]))for(let k=Math.min(ML,s.length-i);k>1;k--){if(DICT.has(s.substr(i,k))){n=k;break}}r.push([i,i+n]);i+=n}return r};
const SG=ZH&&window.Intl&&Intl.Segmenter?new Intl.Segmenter('zh-CN',{granularity:'word'}):null,cut=s=>{if(!SG)return seg(s);const a=[...SG.segment(s)].map(x=>[x.index,x.index+x.segment.length]),r=[];
 for(let i=0;i<a.length;){let k=Math.min(a.length,i+4);for(;k>i+1;k--)if(DICT.has(s.slice(a[i][0],a[k-1][1])))break;r.push([a[i][0],a[k-1][1]]);i=k}return r};   /* ブラウザの区切りに、単語リストの語(冲浪板など)をつなぎ直す */
const TK=new Map();
function toks(w){if(TK.has(w.id))return TK.get(w.id);const s=w.e,out=[];let p=0;const push=(a,b,x)=>{if(b>a)out.push({t:s.slice(a,b),a,b,w:x})};
 for(const m of s.matchAll(WRE)){const a=m.index,b=a+m[0].length;push(p,a,false);if(ZH&&HAN.test(m[0]))cut(m[0]).forEach(([x,y])=>push(a+x,a+y,true));else push(a,b,true);p=b}
 push(p,s.length,false);TK.set(w.id,out);return out}
const CJK=/^(ko|zh)$/.test(D.lang),ex_=x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const re_=w=>w.f?new RegExp(CJK?ex_(w.f):'(?<!\\p{L})'+ex_(w.f)+'(?!\\p{L})','iu'):new RegExp('(?<!\\p{L})'+ex_(w.w)+'\\p{L}*','iu');
const low=s=>s.toLocaleLowerCase();
/* 文のはじめの語は、大文字のままだと答えが分かってしまう。ほかの文の途中で小文字で出てくる語なら、小文字にする */
let LOWS=null;const lead=t=>{if(ZH||t===low(t)||/^I\b/.test(t)&&D.lang==='en')return t;if(!LOWS){LOWS=new Set();W.forEach(w=>(w.e.match(WRE)||[]).slice(1).forEach(x=>{if(x===low(x))LOWS.add(x)}))}return LOWS.has(low(t))?low(t):t};
/* 1問をつくる: 文の単語はすべて穴に。カードは文の単語 + ほかの文の単語2つ */
function make(w){const tk=toks(w),wi=tk.map((t,j)=>t.w?j:-1).filter(j=>j>=0);
 const blanks=wi,have=new Set(tk.filter(t=>t.w).map(t=>low(t.t))),dis=[];
 for(let g=0;dis.length<2&&g<60;g++){const o=W[Math.random()*W.length|0];if(o===w)continue;const ot=toks(o).filter(t=>t.w&&(ZH||t.t.length>1));if(!ot.length)continue;const c=ot[Math.random()*ot.length|0].t;if(have.has(low(c))||dis.some(d=>low(d)===low(c)))continue;dis.push(lead(c))}
 return {w,tk,blanks,fill:{},miss:{},at:0,chips:shuf([...blanks.map((j,n)=>({t:n?tk[j].t:lead(tk[j].t),u:0})),...dis.map(t=>({t,u:0}))]),done:!blanks.length,stars:blanks.length?0:3}}
const ORDS=[['lv','やさしい順'],['rnd','ランダム'],['seq','単語帳の順']];
const segUI=(k,items)=>`<div class="fc-seg" data-k="${k}">${items.map(([v,t])=>`<button type="button" data-v="${v}" class="${opt[k]===v?'on':''}" aria-pressed="${opt[k]===v}">${t}</button>`).join('')}</div>`;
const top_=()=>scrollTo({top:app.getBoundingClientRect().top+scrollY-80});
const starS=n=>'★'.repeat(n)+'☆'.repeat(3-n);
let st={on:false},last=null;
function home(){st.on=false;const n=WB.filter(perfect).length,todo=WB.length-n;
app.innerHTML=`<div class="q-card q-home fc-home">
${last&&last.n?`<p class="q-sync-ok">さっきは ${last.n}文を聞き取りました${last.ok>0?`(全部聞き取れた文 ${last.ok})`:''}</p>`:''}
${BOOKS.length?`<button type="button" class="q-book" id="bk" style="--bc:${book?book.c:'#5A6178'}"><span class="q-book-l">単語帳</span><b>${esc(book?book.t:'すべての単語')}</b>${book&&book.s?`<small>${esc(book.s)}</small>`:''}<span class="q-book-c">変更 ›</span></button>`:''}
<p class="q-stat">全部聞き取れた文 <b>${n}</b> / ${WB.length}<span class="q-bar"><i style="width:${WB.length?n/WB.length*100:0}%"></i></span></p>
${todo?`<button class="q-go" type="button" id="go">はじめる<small>まだ聞き取れていない${todo}文を、続けて出します</small></button>`:'<p class="fc-all">この単語帳の文は、すべて聞き取れました！</p>'}
${n?`<button class="q-go fc-go2" type="button" id="rv">聞き取れた文をもう一度<small>${n}文</small></button>`:''}
<p class="q-how">例文が読み上げられます。聞こえた単語を、文の頭から順番に下のカードから選んでください。文に出てこない単語も2つまぎれています。同じところで2回まちがえると、そこの答えが出ます。パソコンでは スペースでもう一度聞く・↓でゆっくり・←で前へ・→で次へ。</p>
<p class="q-lbl">出す順番</p>${segUI('ord',ORDS)}
<p class="q-lbl">読み上げの音量</p>${volUI()}
<p class="fc-quiz"><a href="/apps/flash-${D.lang}/">単語をフラッシュカードで覚える →</a></p>
${window.kqSync?kqSync.panel():''}
${n||Object.keys(rec).length?'<button class="q-reset" type="button" id="rs">記録を消す</button>':''}</div>`;
const bk=$('#bk');if(bk)bk.onclick=books;
app.querySelectorAll('.fc-seg button').forEach(b=>b.onclick=()=>{opt[b.parentNode.dataset.k]=b.dataset.v;put('kl-opt',opt);b.parentNode.querySelectorAll('button').forEach(x=>{const on=x===b;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)})});
app.querySelectorAll('.q-vol input').forEach(r=>{r.oninput=()=>setVol(+r.value);r.onchange=()=>say(WB[0]&&WB[0].w)});
const unlock=()=>{if(S){const u=new SpeechSynthesisUtterance(' ');u.lang=D.tts;u.volume=0;S.speak(u)}};
const go=$('#go');if(go)go.onclick=()=>{unlock();start('new')};const rv=$('#rv');if(rv)rv.onclick=()=>{unlock();start('rev')};
if(window.kqSync)kqSync.bind(IDS,syncAsk);
const r=$('#rs');if(r)r.onclick=()=>{if(r.dataset.ok){rec={};save();last=null;home()}else{r.dataset.ok=1;r.textContent='もう一度押すと消えます'}}}
function syncAsk(d){kqSync.ask(app,d,()=>{rec=get(KEY,{})||{};loadVol();home()},home);top_()}
function books(){const cur=book?book.id:'';const row=(b,g)=>{const ws=b?b.ids.map(i=>D.words[i]).filter(w=>w&&w.e):W,d=ws.filter(perfect).length,on=cur===(b?b.id:''),k=b?b.k:'全';
 return `<button type="button" class="bk2-r${on?' on':''}" style="--bc:${g?g.c:'#4A5468'}" data-b="${b?esc(b.id):''}" aria-pressed="${on}"><span class="bk2-k${k.length>3?' sm':''}">${esc(k)}</span><span class="bk2-m"><span class="bk2-t">${esc(b?b.t:'すべての単語')}${on?'<em>学習中</em>':''}</span>${b&&b.s?`<span class="bk2-s">${esc(b.s)}</span>`:''}<span class="bk2-bar"><i style="width:${ws.length?d/ws.length*100:0}%"></i></span></span><span class="bk2-c"><b>${d}</b>/${ws.length}文</span></button>`};
app.innerHTML=`<div class="bk2"><div class="bk-top"><button type="button" class="qz-back">‹ 戻る</button><p>単語帳を選ぶ</p></div>
<div class="bk2-list">${row(null,null)}</div>
${BOOKS.map(g=>`<section class="bk2-sec" style="--bc:${g.c}"><h3 class="bk2-h">${esc(g.g)}<small>${g.b.length}冊</small></h3><div class="bk2-list">${g.b.map(b=>row(b,g)).join('')}</div></section>`).join('')}
<p class="small bk-note">試験別の単語帳は、CEFR(A1〜C1)をもとにした難しさの目安で分けたもので、各試験の公式の単語リストではありません。be動詞・代名詞・前置詞のような絵にしにくい語は入っていません。<a href="/apps/phrases-${D.lang}/#kihon">骨組みのことば</a>にまとめてあります。</p></div>`;
app.querySelector('.qz-back').onclick=home;
app.querySelectorAll('.bk2-r').forEach(c=>c.onclick=()=>{setBook(c.dataset.b?findB(c.dataset.b):null);home();top_()});top_()}
/* 問題数は決めずに続けて出す。前の問題にも戻れる */
function start(mode){try{if(book&&!localStorage.getItem(BK))localStorage.setItem(BK,book.id)}catch(_){}let ws=mode==='rev'?shuf(WB.filter(perfect)):WB.filter(w=>!perfect(w));if(mode!=='rev'&&opt.ord!=='seq')ws=shuf(ws);if(mode!=='rev'&&opt.ord==='lv'){const z=w=>w.l*100+Math.min(99,ZH?w.e.length:w.e.split(' ').length*3);ws.sort((a,b)=>z(a)-z(b))}
 if(!ws.length)return home();st={on:true,mode,pool:ws,pz:[],i:0,total:ws.length};last={n:0,ok:0};show(true);top_()}
const pz=()=>st.pz[st.i]||(st.pz[st.i]=make(st.pool[st.i]));
function sent(p){const cur=p.done?-1:p.blanks[p.at];return p.tk.map((t,j)=>{if(!p.blanks.includes(j))return esc(t.t);
 if(p.fill[j])return `<span class="ls-f ${p.fill[j]}">${esc(t.t)}</span>`;return `<span class="ls-b${j===cur?' cur':''}" role="img" aria-label="空欄"><span aria-hidden="true">${esc(t.t)}</span></span>`}).join('')}
function res(p){const w=p.w;return `<p class="ls-st s${p.stars}"><span aria-label="星${p.stars}つ">${starS(p.stars)}</span>${p.stars===3?'全部聞き取れました':p.stars===2?'聞き取れました':'赤いところを聞き直そう'}</p>
<p class="ls-t">${esc(w.t||'')}</p><p class="ls-w"><b lang="${D.tts}">${esc(w.w)}</b>${esc(w.m)}</p>`}
function show(first){const p=pz(),w=p.w;
 if(first||!app.querySelector('.ls')){app.innerHTML=`<div class="fc ls"><div class="qz-top"><button type="button" class="qz-back">‹ 戻る</button><div class="fc-head"></div></div>
<div class="qz-prog"><i></i></div><div class="ls-card"><img class="ls-pic" alt="" width="400" height="300"><div class="ls-play"><button type="button" class="ls-say" data-r=".95">▶ もう一度</button><button type="button" class="ls-say ls-slow" data-r=".6">ゆっくり</button></div>
<p class="ls-sent" lang="${D.tts}" dir="auto"></p></div><div class="ls-bot"><div class="ls-chips" dir="auto"></div><div class="ls-res"></div></div><div class="fc-acts"></div></div>`;
 app.querySelector('.qz-back').onclick=home;app.querySelectorAll('.ls-say').forEach(b=>b.onclick=()=>say(pz().w.e,+b.dataset.r))}
 const ok=st.pool.filter(perfect).length;app.querySelector('.fc-head').innerHTML=`<p class="fc-cnt"><span class="fc-ok-n">全部聞き取れた <b>${ok}</b></span><span>のこり <b>${st.total-st.i}</b>文</span></p>`;
 app.querySelector('.qz-prog i').style.width=(st.i/st.total*100)+'%';
 const im=app.querySelector('.ls-pic');if(w.xi){im.src=w.xi;im.hidden=false}else im.hidden=true;
 const c=app.querySelector('.ls-card');c.classList.remove('in');void c.offsetWidth;c.classList.add('in');draw();say(w.e);
 st.pool.slice(st.i+1,st.i+4).forEach(x=>{if(x.xi){const i=new Image();i.src=x.xi}})}
function draw(){const p=pz(),ls=app.querySelector('.ls');ls.classList.toggle('done',p.done);
 ls.querySelector('.ls-sent').innerHTML=sent(p);ls.querySelector('.ls-res').innerHTML=p.done?res(p):'';
 const ch=ls.querySelector('.ls-chips');ch.innerHTML=p.done?'':p.chips.map((c,i)=>`<button type="button" class="ls-c" data-i="${i}"${c.u?' disabled':''} lang="${D.tts}">${esc(c.t)}</button>`).join('');
 ch.querySelectorAll('.ls-c').forEach(b=>b.onclick=()=>tap(+b.dataset.i,b));
 ls.querySelector('.fc-acts').innerHTML=`<button type="button" class="fc-pv"${st.i>0?'':' disabled'}>‹ 前へ<small>←</small></button>${p.done?'<button type="button" class="q-go fc-nx" id="nx">次へ ›<small>→</small></button>':'<button type="button" class="fc-pv ls-ans" id="an">答えを見る</button>'}`;
 ls.querySelector('.fc-pv').onclick=prev;const nx=ls.querySelector('#nx');if(nx)nx.onclick=next;const an=ls.querySelector('#an');if(an)an.onclick=reveal}
function tap(i,b){const p=pz();if(p.done||!st.on)return;const c=p.chips[i];if(c.u)return;const j=p.blanks[p.at];
 if(low(c.t)===low(p.tk[j].t)){c.u=1;p.fill[j]=p.miss[j]?'late':'ok';adv(p);return}
 p.miss[j]=(p.miss[j]||0)+1;if(p.miss[j]>=2){use(p,j);p.fill[j]='miss';adv(p);return}
 b.classList.remove('ng');void b.offsetWidth;b.classList.add('ng')}
const use=(p,j)=>{const c=p.chips.find(c=>!c.u&&low(c.t)===low(p.tk[j].t));if(c)c.u=1};
function adv(p){p.at++;if(p.at>=p.blanks.length)fin(p);else draw()}
function reveal(){const p=pz();if(p.done)return;while(p.at<p.blanks.length){const j=p.blanks[p.at];use(p,j);p.fill[j]='miss';p.at++}fin(p)}
function fin(p){p.done=true;const v=Object.values(p.fill);p.stars=v.includes('miss')?1:v.includes('late')?2:3;
 const was=best(p.w);K.log(D.lang,2);if(p.stars>was){rec[p.w.id]=p.stars;save()}last.n=Math.max(last.n,st.i+1);if(p.stars===3&&was<3)last.ok++;
 draw();app.querySelector('.fc-head').innerHTML=`<p class="fc-cnt"><span class="fc-ok-n">全部聞き取れた <b>${st.pool.filter(perfect).length}</b></span><span>のこり <b>${st.total-st.i-1}</b>文</span></p>`;say(p.w.e)}
function next(){if(!st.on||!pz().done)return;st.i++;if(st.i>=st.total)return finish();show()}
function prev(){if(!st.on||st.i<1)return;st.i--;show()}
function finish(){st.on=false;const ok=st.pool.filter(perfect).length;app.innerHTML=`<div class="q-card q-res"><p class="q-score"><b>${st.total}</b>文</p><p class="q-msg">${st.mode==='rev'?'聞き取れた文を、ひととおり聞き直しました！':'この単語帳の文を、ひととおり聞き取りました！'}</p>
<p class="small">全部聞き取れた文は${ok}文です。まだの文は、次の「はじめる」でもう一度出ます。</p>
<button class="q-go" type="button" id="back">最初の画面へ</button><p class="fc-quiz"><a href="/apps/words-${D.lang}/">四択クイズで単語を確かめる →</a></p></div>`;last=null;$('#back').onclick=home;top_()}
document.addEventListener('keydown',e=>{if(!st.on||e.altKey||e.ctrlKey||e.metaKey)return;const t=e.target;if(t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'))return;
 if(e.key===' '&&!(t&&t.tagName==='BUTTON')){e.preventDefault();pz().done?next():say(pz().w.e)}else if(e.key==='ArrowDown'){e.preventDefault();say(pz().w.e,.6)}
 else if(e.key==='ArrowRight'||e.key==='Enter'&&!(t&&t.tagName==='BUTTON')){e.preventDefault();next()}else if(e.key==='ArrowLeft'){e.preventDefault();prev()}});
if(!W.length){app.innerHTML='<p class="small">問題がありません。</p>';return}
const chk=async()=>{const d=window.kqSync?await kqSync.fromHash(IDS):null;if(d){syncAsk(d);return true}return false};
window.addEventListener('hashchange',()=>chk());
chk().then(ok=>{if(!ok)home()})})();
