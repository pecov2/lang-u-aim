(()=>{const D=window.KW;const W=D.words,KEY='kq-'+D.lang;
const $=s=>document.querySelector(s),app=$('#qa');let st={};
const load=()=>{try{return JSON.parse(localStorage.getItem(KEY))||{}}catch(_){return{}}},save=m=>{try{localStorage.setItem(KEY,JSON.stringify(m))}catch(_){}if(window.kqLink)kqLink.fromQ(D.lang,m)};
if(window.kqLink)kqLink.unify(D.lang);let mem=load();const RK='krun-'+D.lang;const isDone=w=>(mem[w.id]||0)>=2;
/* 単語帳: 選んだ単語帳の単語だけを出題・一覧表示する(選択はこの端末に保存) */
const BOOKS=D.books||[],BK='kq-'+D.lang+'-book';const findB=id=>{for(const g of BOOKS)for(const b of g.b)if(b.id===id)return Object.assign({g:g.g,c:g.c},b);return null};
let book=null,WB=W;const setBook=(b,auto)=>{book=b;WB=b?b.ids.map(i=>W[i]).filter(Boolean):W;try{if(!auto||K.bookParam())localStorage.setItem(BK,b?b.id:'all')}catch(_){}};
/* 段階を変える(習得済みにしたら復習の予定を付け、外したら予定も消す) */
const setMem=(w,v)=>{mem[w.id]=v;save(mem);if(v>=2)K.fresh(D.lang,[w.id]);else K.ensure(D.lang)};
const dueW=()=>{const ix=new Map(W.map(w=>[w.id,w]));return K.due(D.lang).map(id=>ix.get(id)).filter(Boolean)};
/* 一覧やカードの ✓ は、押しまちがえても、もう一度押せば復習の予定ごと元に戻る */
const prv={},shot=w=>({v:mem[w.id],s:K.get('ks-'+D.lang,{})[w.id]}),back_=(w,o)=>{const id=w.id;if(o.v===undefined)delete mem[id];else mem[id]=o.v;save(mem);const s=K.get('ks-'+D.lang,{});if(o.s)s[id]=o.s;else delete s[id];K.put('ks-'+D.lang,s)};
const flip=w=>{const id=w.id,now=shot(w),o=prv[id];if(o&&o.after===mem[id])back_(w,o);else setMem(w,isDone(w)?0:2);prv[id]=Object.assign({},now,{after:mem[id]});return()=>{back_(w,now);delete prv[id]}};
/* きょう出せる練習中の語: 前の日までに1回できた語と、まちがえた語。「つづきから」に入っている語はのぞく */
const chk_=()=>{const ks=K.get('ks-'+D.lang,{}),t=K.day();const r=K.get(RK,null),x=new Set(r&&r.w||[]);return W.filter(w=>!isDone(w)&&ks[w.id]&&ks[w.id][0]<1&&ks[w.id][1]<=t&&!x.has(w.id)).sort((a,b)=>(mem[b.id]||0)-(mem[a.id]||0))};
const learned=()=>WB.filter(isDone).length;
const SK='kq-'+D.lang+'-seen';let seen=new Set();try{seen=new Set(JSON.parse(localStorage.getItem(SK)||'[]'))}catch(_){}
Object.keys(mem).forEach(id=>seen.add(id));const saveSeen=()=>{try{localStorage.setItem(SK,JSON.stringify([...seen]))}catch(_){}};
try{const s=localStorage.getItem(BK),b=findB(K.bookParam()||s)||(!s&&!seen.size?findB('x-first'):null);if(b)setBook(b,1)}catch(_){}
const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const NOVELTY=/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/i;
const pickVoice=(vs,lang)=>{const p=lang.slice(0,2).toLowerCase();let best=null,bs=-1;for(const v of vs){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(p))continue;let s=0;if(l===lang.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(NOVELTY.test(v.name))s-=10;if(s>bs){bs=s;best=v}}return bs>-5?best:null};
let VOL=1;try{const s=localStorage.getItem('kq-vol');if(s!==null)VOL=Math.min(1,Math.max(0,+s))}catch(_){}
const setVol=v=>{VOL=v;try{localStorage.setItem('kq-vol',String(v))}catch(_){};document.querySelectorAll('.q-vol input').forEach(r=>{r.value=v});document.querySelectorAll('.q-vol output').forEach(o=>{o.textContent=Math.round(v*100)})};
const volUI=()=>`<label class="q-vol"><span aria-hidden="true">${ic.spk}</span><input type="range" min="0" max="1" step="0.05" value="${VOL}" aria-label="音量"><output>${Math.round(VOL*100)}</output></label>`;
const bindVol=root=>root.querySelectorAll('.q-vol input').forEach(r=>{r.oninput=()=>setVol(+r.value);r.onchange=()=>say(D.words[0].w)});
const S=window.speechSynthesis;const say=(t,slow)=>{if(!S)return;S.cancel();const u=new SpeechSynthesisUtterance(K.bare(t));u.lang=D.tts;const v=pickVoice(S.getVoices(),D.tts);if(v)u.voice=v;u.rate=slow?.55:.9;u.volume=VOL;S.speak(u)};
const hasVoice=()=>{const vs=S?S.getVoices():[];return !vs.length||vs.some(v=>v.lang.replace('_','-').toLowerCase().startsWith(D.tts.slice(0,2)))};
const voiceNote=()=>{if(!S||hasVoice()||document.querySelector('.q-voice'))return;const iOS=/iP(hone|ad|od)/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
app.insertAdjacentHTML('beforebegin',`<p class="q-voice">この端末には${esc(D.name)}の読み上げの声が入っていないため、音声が出ません。${iOS?'iPhone・iPad は「設定」→「アクセシビリティ」→「読み上げコンテンツ」→「声」から'+esc(D.name)+'の声を追加すると聞けるようになります。':'端末やブラウザの設定で'+esc(D.name)+'の音声(読み上げ)を追加するか、Chrome などほかのブラウザでお試しください。'}</p>`)};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
/* 絵を読み込めなかったときは、こわれた印を出さずに、意味の文字にかえる */
document.addEventListener('error',e=>{const i=e.target;if(!i||i.tagName!=='IMG'||!i.closest('#qa,.qx,.wc,#qlist'))return;const o=i.closest('.qz-o'),w=o&&!o.querySelector('.qz-cap')&&W.find(x=>x.id===o.dataset.w);if(w){const s=document.createElement('span');s.className='qz-alt';s.textContent=w.m;i.replaceWith(s)}else i.classList.add('ng-img')},true);
/* esc を使うので、esc より後に置く(その言語の声だけ無い端末で、ここで止まっていた) */
if(S){voiceNote();S.addEventListener&&S.addEventListener('voiceschanged',voiceNote)}
/* 発音記号の終わりの / だけが次の行に落ちないように */
const ipa_=t=>esc(t).replace(/\/$/,'\u2060/');
const CJK=/^(ko|zh)$/.test(D.lang),ex_=x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const re_=w=>w.f?new RegExp(CJK?ex_(w.f):'(?<!\\p{L})'+ex_(w.f)+'(?!\\p{L})','giu'):new RegExp('(?<!\\p{L})'+ex_(w.w)+'\\p{L}*','giu');
const hl=w=>esc(w.e).replace(re_(w),m=>`<b class="qz-hl">${m}</b>`);
const ic={x:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>',
ok:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
hint:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1 2V16h5.2v-.2c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
vol:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8h4M4 16h4M12 8h8M12 16h8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="10" cy="8" r="2.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="10" cy="16" r="2.2" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
q:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.6 9a3.5 3.5 0 1 1 5 3.2c-1.1.6-1.6 1.2-1.6 2.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="12" cy="18.4" r="1.3" fill="currentColor"/></svg>',
spk:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'};
/* 絵の先読みは、いま出ている問題と次の2問のぶんだけ(全単語を一度に読むとサーバーの制限にかかる) */
const pre=new Set(),preload=u=>{if(!u||pre.has(u))return;pre.add(u);const im=new Image();im.src=u};
const optsOf=c=>{if(c.opts)return c.opts;const w=c.w,k=c.k;
const ok_=x=>x.id!==w.id&&x.w.toLowerCase()!==w.w.toLowerCase()&&x.m!==w.m&&(k==='txt'||k==='ear'||x.xi);const same=W.filter(x=>x.p===w.p&&ok_(x));const near=same.filter(x=>Math.abs(x.l-w.l)<=1),pool=near.length>=12?near:same.length>=3?same:W.filter(ok_);
return c.opts=shuf([w,...shuf(pool).slice(0,3)])};
const warm=c=>{if(!c)return;preload(c.w.xi);if(c.k==='pic'||c.k==='ex')optsOf(c).forEach(o=>preload(o.xi))};
const ROUNDS=['pic','txt','ex'];
/* ---- 設定(この端末に保存) ---- */
const CF=Object.assign({auto:1,pace:'mid',sfx:0,set:10},K.get('kset',{})),setCF=(k,v)=>{CF[k]=v;K.put('kset',CF)};if(CF.set!==5)CF.set=10;
const trap=(el,e)=>{if(e.key!=='Tab')return;const f=[...el.querySelectorAll('button:not([disabled]),a[href],input,textarea,summary')].filter(x=>x.offsetParent!==null||x===document.activeElement);if(!f.length)return;const a=f[0],z=f[f.length-1],c=document.activeElement;if(e.shiftKey?(c===a||!el.contains(c)):(c===z||!el.contains(c))){e.preventDefault();(e.shiftKey?z:a).focus()}};
let cfEl=null;
/* 重ねて開く画面(設定・単語カード・単語帳えらび)は、端末の「戻る」で1枚ずつ閉じる */
const push_=()=>{if(!ov&&!(history.state&&history.state.lx))try{history.pushState({lx:1},'')}catch(_){}},pop_=()=>{if(!ov&&!app.querySelector('.bk2')&&history.state&&history.state.lx)history.back()};
const cont_=()=>{if(ov&&st.done&&st.tapNext&&st.go)st.go()};
function settings(){if(cfEl)return;const back=document.activeElement;cfEl=document.createElement('div');cfEl.className='qs';cfEl.setAttribute('role','dialog');cfEl.setAttribute('aria-modal','true');cfEl.setAttribute('aria-label','クイズの設定');cfEl.style.setProperty('--c',C_());
const seg=(k,t,o,note)=>`<div class="qs-r" role="group" aria-label="${t}"><p>${t}</p><div class="qs-seg">${o.map(([v,l])=>`<button type="button" data-k="${k}" data-v="${v}" aria-pressed="${String(CF[k])===String(v)}">${l}</button>`).join('')}</div>${note?`<small>${note}</small>`:''}</div>`;
cfEl.innerHTML=`<div class="qs-bg"></div><div class="qs-c"><div class="qs-h"><h2>設定</h2><button type="button" class="qs-x" aria-label="設定を閉じる">${ic.x}</button></div>
<div class="qs-r"><p>読み上げの音量</p>${volUI()}</div>
${seg('auto','問題が出たら自動で読み上げる',[[1,'読み上げる'],[0,'読み上げない']])}
${seg('pace','正解したあと',[['fast','すぐ次へ'],['mid','ひと呼吸'],['self','自分で進む']],'はじめての単語は、正解しても説明を見てから進みます(「すぐ次へ」なら、そのまま進みます)。待たずに進みたいときは、画面のどこかをタップします。まちがえたときは、説明を読んでから自分で進みます。')}
${seg('set','1回に覚える語数',[[5,'5語・3分くらい'],[10,'10語・5分くらい']],'次に始める回から変わります。')}
${seg('sfx','正解・まちがいの効果音',[[0,'なし'],[1,'あり']])}
<div class="qs-f"><button type="button" class="q-go qs-ok">閉じる</button></div></div>`;
document.body.appendChild(cfEl);bindVol(cfEl);push_();
const shut=()=>{cfEl.remove();cfEl=null;pop_();cont_();document.removeEventListener('keydown',key,true);if(document.querySelector('.q-home')&&!ov)home();if(back&&back.isConnected&&!back.disabled&&back!==document.body)try{back.focus({preventScroll:true})}catch(_){}else if(ov)focusQ();else{const c=$('#cfg');if(c)c.focus({preventScroll:true})}};
const key=e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();shut()}else trap(cfEl,e)};document.addEventListener('keydown',key,true);
cfEl.querySelector('.qs-bg').onclick=shut;cfEl.querySelector('.qs-x').onclick=shut;cfEl.querySelector('.qs-ok').onclick=shut;
cfEl.querySelectorAll('.qs-seg button').forEach(b=>b.onclick=()=>{const v=b.dataset.v;setCF(b.dataset.k,/^\d+$/.test(v)?+v:v);b.parentNode.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));if(b.dataset.k==='sfx'&&CF.sfx)beep(true)});
cfEl.querySelector('.qs-x').focus({preventScroll:true})}
/* 効果音(設定で「あり」のときだけ) */
let AC=null;const beep=good=>{if(!CF.sfx)return;try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();if(AC.state==='suspended')AC.resume();const t=AC.currentTime;(good?[[784,0],[1175,.08]]:[[220,0]]).forEach(([f,d])=>{const o=AC.createOscillator(),g=AC.createGain();o.type=good?'sine':'triangle';o.frequency.value=f;g.gain.setValueAtTime(.0001,t+d);g.gain.exponentialRampToValueAtTime(.12*Math.max(.05,VOL),t+d+.012);g.gain.exponentialRampToValueAtTime(.0001,t+d+.22);o.connect(g).connect(AC.destination);o.start(t+d);o.stop(t+d+.25)});if(!good&&navigator.vibrate)navigator.vibrate(30)}catch(_){}};
/* 画面の下に短く出す知らせ */
let tsT=0;function toast(t,btn,fn){const o=document.querySelector('.q-toast');if(o)o.remove();clearTimeout(tsT);if(!t)return;const el=document.createElement('div');el.className='q-toast';el.setAttribute('role','status');el.innerHTML=`<span>${esc(t)}</span>${btn?`<button type="button">${esc(btn)}</button>`:''}`;(ov||document.body).appendChild(el);if(btn)el.querySelector('button').onclick=()=>{toast();fn()};tsT=setTimeout(()=>el.remove(),btn?7000:4000);if(!btn)setTimeout(()=>addEventListener('pointerdown',()=>el.remove(),{once:true,capture:true}),50)}

/* ---- 出題の画面(画面いっぱいに開く) ---- */
let ov=null,adT=0;const C_=()=>getComputedStyle(app).getPropertyValue('--c').trim()||'#2F5BD3';
const under=()=>document.querySelectorAll('header.site,main,footer,.skip');
/* 画面の端に固定される広告に、ボタンが隠れないようにする */
const adPad=()=>{if(!ov)return;let t=0,b=0;document.querySelectorAll('ins.adsbygoogle').forEach(x=>{const s=getComputedStyle(x);if(s.position!=='fixed'||s.display==='none'||s.visibility==='hidden')return;const r=x.getBoundingClientRect();if(r.height<20||r.height>innerHeight*.4||r.width<innerWidth*.4)return;if(r.bottom>=innerHeight-4&&r.top<innerHeight-20)b=Math.max(b,innerHeight-r.top);else if(r.top<=4&&r.bottom>20)t=Math.max(t,r.bottom)});ov.style.paddingTop=t?t+'px':'';ov.style.paddingBottom=b?b+'px':''};
/* 押しまちがい防止: 前の画面で押したのと同じ場所を続けて押したときだけ、受けつけない(ほかの場所はすぐ効く) */
let pA=null,pB=null;const press_=e=>{pA=pB;pB={x:e.clientX,y:e.clientY,t:Date.now()}};
const echo_=()=>{const d=Date.now();if(d-st.t0<150||(!Object.keys(st.ans).length&&pB&&d-pB.t<400&&d-st.t0<480))return true;if(!pA||!pB||d-pB.t>400)return false;const r=(pA.t<st.t0+60||pA.ig)&&pB.t-pA.t<(pA.ig?380:550)&&Math.hypot(pB.x-pA.x,pB.y-pA.y)<80;if(r)pB.ig=1;return r};
const FIT='.qz-word,.qz-aw b,.qz-sent,.qz-ae,.q-steps i,.qr-x b,.ql-w b,.wc-w b,.qz-you b';
function fit_(root){if(!root)return;const L=[...root.querySelectorAll(FIT)];L.forEach(e=>{e.style.fontSize='';e.style.overflowWrap='normal';e.style.minWidth='0'});
const m=L.map(e=>{const p=getComputedStyle(e).display==='inline'?e.parentNode:e;return [p.clientWidth,p.scrollWidth,parseFloat(getComputedStyle(e).fontSize)]});
L.forEach((e,i)=>{const [c,w,f]=m[i];if(c>20&&w>c+1){const A=e.closest('.qz-ans');if(A&&c/w<.8&&!A.classList.contains('lw')){A.classList.add('lw');return fit_(root)}const z=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--z'))||1;e.style.fontSize=Math.max(c/w*.97*f,11)/(ov&&parseFloat(ov.style.getPropertyValue('--z'))||z)+'px';if(c/w*f<11)e.style.overflowWrap=''}})}
addEventListener('resize',()=>{fit_(ov);fit_(document.getElementById('qa'))});
const zoom_=()=>{if(!ov)return;const m=x=>{const e=document.createElement('span');e.textContent='あいうえおかきくけこ';e.style.cssText='position:absolute;visibility:hidden;white-space:nowrap;font:20px/1 sans-serif;'+x;ov.appendChild(e);const w=e.offsetWidth;e.remove();return w},z=m('')/(m('-webkit-text-size-adjust:none!important;text-size-adjust:none!important')||1);ov.style.setProperty('--z',z>1.06?Math.min(2.4,z).toFixed(2):1);ov.classList.toggle('big',Math.max(z,parseFloat(getComputedStyle(document.documentElement).fontSize)/16)>=1.45)};addEventListener('resize',zoom_);
function openQ(){if(ov)return;app.style.minHeight=app.offsetHeight+'px';app.innerHTML='';ov=document.createElement('div');ov.className='qx google-anno-skip';ov.setAttribute('role','dialog');ov.setAttribute('aria-modal','true');ov.setAttribute('aria-label',D.name+'の単語4択クイズ');ov.style.setProperty('--c',C_());/* 赤い色の言語では、進みぐあいが「まちがい」に見えないように墨色にする */ov.style.setProperty('--pg',/^(ko|zh|pt|es|hi)$/.test(D.lang)?'var(--ink)':'var(--c)');/* 花の色。ドイツ語の色は黒に近いので金色に */ov.style.setProperty('--fl',D.lang==='de'?'#E3A92B':'var(--c)');toast();document.body.appendChild(ov);document.documentElement.classList.add('qx-on');under().forEach(x=>{x.inert=true});
try{history.pushState({qx:1},'')}catch(_){}document.addEventListener('keydown',keys);ov.addEventListener('pointerdown',press_,true);pA=pB=null;zoom_();adPad();adT=setInterval(adPad,700)}
function closeQ(){if(!ov)return;const un=st.un,only=st.words&&!st.words.length,mid=st.qs&&!st.kept,n=mid?Object.keys(st.ans).length:0;clearTimeout(st.tm);if(S)S.cancel();keep();st={};toast();if(cfEl)cfEl.querySelector('.qs-x').click();wcClose();ov.remove();ov=null;clearInterval(adT);document.documentElement.classList.remove('qx-on');under().forEach(x=>{x.inert=false});document.removeEventListener('keydown',keys);renderList();home();app.style.minHeight='';top_();
const f=$('#cont')||$('#rv')||$('#go');if(f)try{f.focus({preventScroll:true})}catch(_){}
if(un)toast(...un);else if(mid&&n)toast(only?'ここまでの復習を記録しました':'ここまでの答えは記録しました。「つづきから」で再開できます')}
/* 端末の「戻る」でも閉じる */
const leave=()=>{if(history.state&&history.state.qx)history.back();else closeQ()};
addEventListener('popstate',()=>{const h=history.state||{};if(ov){if(h.qx)return;if(cfEl||wcEl){try{history.pushState({qx:1},'')}catch(_){}if(cfEl)cfEl.querySelector('.qs-x').click();else wcClose();return}closeQ();return}
if(h.qx||h.lx){try{history.replaceState(null,'')}catch(_){}return}
if(cfEl)cfEl.querySelector('.qs-x').click();else if(wcEl)wcClose();else if(app.querySelector('.bk2')){home();$('#bk').focus({preventScroll:true});top_()}});
try{if(history.state&&(history.state.qx||history.state.lx))history.replaceState(null,'')}catch(_){}
const focusQ=()=>{const c=ov&&(ov.querySelector('.qz-fb .q-go')||ov.querySelector('.qz-card')||ov.querySelector('.qr-h'));if(c)try{c.focus({preventScroll:true})}catch(_){}};
/* 最初の画面: どこにもカーソルがないときの Enter で、いちばん上のボタンを押す */
document.addEventListener('keydown',e=>{if(e.key!=='Enter'||e.repeat||ov||cfEl||wcEl||e.isComposing||e.ctrlKey||e.metaKey||(document.activeElement&&document.activeElement!==document.body))return;const b=$('.q-home #cont')||$('.q-home #rv')||$('.q-home #go');if(b){e.preventDefault();b.click()}});
/* キーボード: 1〜4 えらぶ / Enter・スペース 次へ / S 音声 / H ヒント / 0 わからない / K 覚えた / Esc やめる */
function keys(e){if(cfEl||wcEl||e.ctrlKey||e.metaKey||e.altKey||e.isComposing)return;const k=e.key;if(k==='Escape'){e.preventDefault();leave();return}if(k==='Tab'){const h=document.activeElement;if(st.kept&&!e.shiftKey&&h&&h.classList.contains('qr-h')){e.preventDefault();ov.querySelector('.qr-f .q-go').focus()}else trap(ov,e);return}const onBtn=e.target.closest&&e.target.closest('button,a,input');if(st.kept&&k==='Enter'&&!onBtn&&!e.repeat){const b=ov.querySelector('.qr-f .q-go');if(b){e.preventDefault();b.click()}return}
if(!st.qs||st.kept)return;
if(st.done){if((k==='Enter'||k===' ')&&!onBtn&&!e.repeat){e.preventDefault();st.nx&&st.nx()}else if(/^[sSrR]$/.test(k))say(st.cur.w.w);return}
const os=[...ov.querySelectorAll('.qz-o')];if(/^[1-4]$/.test(k)){const o=os[k-1];if(o&&!o.disabled&&!e.repeat)o.click();return}
if(/^Arrow/.test(k)){const g=os[0].parentNode.classList.contains('grid'),i=os.indexOf(document.activeElement),d={ArrowRight:g?1:0,ArrowLeft:g?-1:0,ArrowDown:g?2:1,ArrowUp:g?-2:-1}[k];if(!d)return;e.preventDefault();const j=i<0?0:Math.min(os.length-1,Math.max(0,i+d));os[j].focus({preventScroll:true});return}
const a=/^[sSrR]$/.test(k)||(k===' '&&!onBtn)?'spk':/^h$/i.test(k)?'hint':/^k$/i.test(k)?'know':k==='0'?'dunno':'';if(a){e.preventDefault();ov.querySelector(`.qz-b[data-a=${a}]`).click()}}
/* 途中でやめた回の控え(RK は上で決めている)。12時間以内で、そのあと記録が変わっていなければ「つづきから」で開ける */
const clearRun=()=>{try{localStorage.removeItem(RK)}catch(_){}};
/* 復習だけの回は控えない(思い出せた語は予定が先に進むので、もう一度「きょうの復習」を押せば残りから始まる) */
function saveRun(){if(!st.qs||st.kept||!st.words.length)return;const i=st.i+(st.done?1:0);if(!Object.keys(st.ans).length)return;/* 1問も答えないうちは、前の回の控えを残す */if(i>=st.qs.length)return clearRun();const all=[...st.words,...st.rev];
K.put(RK,{t:Date.now(),w:st.words.map(w=>w.id),r:st.rev.map(w=>w.id),b:st.base,q:st.qs.map(x=>[x.w.id,x.k,x.rev?1:0]),i,q0:st.q0,ok:st.ok,miss:st.miss,ans:st.ans,kn:st.kn,ups:st.ups,fx:st.fx||{},hl:st.hl||{},fw:st.fw||{},rb:st.revBack.map(w=>w.id),n0:st.n0,l0:st.l0,o:st.o,p:st.prev?[st.prev.w.id,st.prev.ok]:0,m:Object.fromEntries(all.map(w=>[w.id,mem[w.id]===undefined?-1:mem[w.id]]))})}
function loadRun(){const r=K.get(RK,null);if(!r)return null;const ix=new Map(W.map(w=>[w.id,w]));if(Date.now()-r.t>432e5||!r.q||r.i>=r.q.length||r.q.some(x=>!ix.has(x[0]))||Object.keys(r.m).some(id=>(mem[id]===undefined?-1:mem[id])!==r.m[id])){clearRun();return null}
return Object.assign(r,{g:id=>ix.get(id)})}
function resume(){const r=loadRun();if(!r)return home();st={q0:r.q0||r.q.length,kn:r.kn||{},words:r.w.map(r.g),rev:r.r.map(r.g),base:r.b,ans:r.ans,ups:r.ups,fx:r.fx||{},hl:r.hl||{},fw:r.fw||{},qs:r.q.map(x=>Object.assign({w:r.g(x[0]),k:x[1]},x[2]?{rev:1}:{})),i:r.i,ok:r.ok,miss:r.miss,revBack:r.rb.map(r.g),n0:r.n0,l0:r.l0,o:r.o||r.w.concat(r.r),done:false,prev:r.p?{w:r.g(r.p[0]),ok:r.p[1]}:null,run:0};openQ();shell();q()}

function home(){document.documentElement.classList.toggle('kr',seen.size>0);const n=learned(),dw=dueW(),pl=K.plan(D.lang,8),sk=K.streak(),inP=WB.filter(w=>!isDone(w)&&seen.has(w.id)).length,run=loadRun(),ck=chk_(),td=dw.length+ck.length,ck1=ck.filter(w=>mem[w.id]===1).length,ck0=ck.length-ck1,c1=Math.min(ck.length,CF.set),d1=Math.min(dw.length,c1?Math.max(0,20-c1*2):20),fresh=!n&&!inP,tm=K.plan(D.lang,2,1)[1];
const uns=WB.filter(w=>!isDone(w)&&!seen.has(w.id)).length,all_=book&&n===WB.length;
const nd=pl.map((x,i)=>[i,x+(i===1?tm:0)]).filter(([i,x])=>i&&x).slice(0,2),pct=x=>WB.length?x/WB.length*100:0,s=(run?1:0)+(td?1:0),sub=s?' q-go2':'';
const x=fresh?(WB.find(w=>w.xi&&w.e&&w.e.length<44&&w.p==='n')||WB[0]):null,y=x?WB.filter(w=>w!==x&&w.xi).slice(3,6):[];
app.innerHTML=`<div class="q-card q-home">
<button type="button" class="q-book" id="bk" style="--bc:${book?book.c:'#5A6178'}"><span class="q-book-l">単語帳</span><b>${esc(book?book.t:'すべての単語')}</b><span class="q-book-c">変更 ›</span><span class="q-bar"><i class="p" style="width:${pct(n+inP)}%"></i><i style="width:${pct(n)}%"></i></span><span class="q-stat">習得済み <b>${n.toLocaleString()}</b> / ${WB.length.toLocaleString()}語${inP?`<span class="q-inp">練習中 ${inP}語</span>`:''}</span></button>
${run?`<button class="q-go q-ct" type="button" id="cont"><span>つづきから</span><small>のこり${run.q.length-run.i}問${run.w.length?'':'の復習'}</small></button>`:''}
${td?`<button class="q-go q-rv${run?' q-go2':''}" type="button" id="rv"><span>きょうの復習</span><b>${c1+d1}<small>語</small></b><small>${(dw.length?1:0)+(ck1?1:0)+(ck0?1:0)>1?'忘れかけたころの語と、途中の語':ck1?'もう一度できると習得済みになります':ck0?'まちがえた語や途中の語を、もう一度':'まだ覚えているか、確かめます'}<br>${c1?'約':''}${ck.slice(0,c1).reduce((a,w)=>a+(mem[w.id]===1?2:3),d1)}問${c1+d1<td?`・のこり${td-c1-d1}語は、そのあとに`:''}</small></button>`:''}
${all_?`<p class="q-fin"><b>「${esc(book.t)}」を、ぜんぶ習得しました！</b></p><button class="q-go${sub}" type="button" id="nb"><span>次の単語帳を選ぶ</span></button>`:''}<button class="q-go${all_?' q-go2':sub}" type="button" id="go">${all_?'この単語帳をもう一度':fresh?'はじめる':uns?'新しい単語を覚える':'練習中の単語を仕上げる'}<small>${CF.set}語・${CF.set*3}〜${CF.set*4}問・${CF.set>5?5:3}分くらい${run?'(つづきは終わりにします)':''}</small></button>
<div class="q-set" role="group" aria-label="1回に覚える語数"><span>1回の語数</span>${[5,10].map(v=>`<button type="button" data-v="${v}" aria-pressed="${CF.set===v}">${v}語</button>`).join('')}</div>
${!td&&!run&&(n||inP)?`<p class="q-next">きょうの復習は終わっています。${nd.length?`次は${nd.map(([i,x])=>`${i===1?'あした':i+'日後'}に${x}語`).join('、')}。`:''}</p>`:''}
${sk.today?`<p class="q-next">きょうは${sk.today}問${sk.n>1?`・${sk.n}日連続`:''} <a href="/note/">学習ノート →</a></p>`:''}
${x&&x.xi&&y.length===3?`<div class="q-steps"><p>1つの単語を、3つの形で覚えます</p><ol><li><b>絵で選ぶ</b><span class="q-s1"><i lang="${D.tts}">${esc(x.w)}</i><span>${[y[0],x,y[1],y[2]].map(w=>`<img src="${w.xi}" alt="" width="400" height="300"${w===x?' class="on"':''}>`).join('')}</span></span></li><li><b>意味を選ぶ</b><span class="q-s2"><i lang="${D.tts}">${esc(x.w)}</i><span><em class="on">${esc(x.m)}</em><em>${esc(y[0].m)}</em></span></span></li><li><b>例文で選ぶ</b><span class="q-s3"><i lang="${D.tts}">${hl(x)}</i><img src="${x.xi}" alt="" width="400" height="300" class="on"></span></li></ol><p class="q-s0">はじめて見る単語は、勘で答えて大丈夫です。まちがいには数えません。</p></div>`:''}
<details class="q-help"><summary>復習のしくみ</summary><ul><li>まちがえた問題は、少しあとにもう一度出ます。</li><li>まちがえずにできた単語は、次の日以降にもう一度出て、それもできると習得済みになります。</li><li>習得済みの単語は 3日後 → 1週間後 → 16日後 → 1か月後…と、忘れかけたころに復習で出ます。(<a href="/posts/study-spacing/">なぜ間をあけるの？</a>)</li><li>出題中の上の棒は、1マスが1語です。黄色は見た語で、正解するたびに色がのび、3つの形にぜんぶ正解すると1マスがうまります。</li><li>途中でやめても、答えたところまで記録されます。同じ日のうちなら「つづきから」で再開できます。</li><li>「すべての単語」では、やさしい単語から順に出ます。</li></ul></details>
<button type="button" class="q-cfg" id="cfg">${ic.vol}<span>設定</span><small>音量・テンポ・1回の語数</small></button>
${window.kqSync?kqSync.panel():''}
${n||inP?'<button class="q-reset" type="button" id="rs">記録を消す</button>':''}</div>`;
fit_(app);const bk=$('#bk'),nb=$('#nb'),ct=$('#cont');{const b=ct||$('#rv')||$('#nb')||$('#go'),t=b.querySelector('span');(t||b.querySelector('small')).insertAdjacentHTML(t?'beforeend':'beforebegin',kbd('Enter'))}if(BOOKS.length)bk.onclick=books;if(nb)nb.onclick=books;$('#cfg').onclick=settings;bindSync();
const unlock=()=>{if(S){const u=new SpeechSynthesisUtterance(' ');u.lang=D.tts;u.volume=0;S.speak(u)}};
if(ct)ct.onclick=()=>{unlock();resume()};
$('#go').onclick=()=>{unlock();pickSet(true)};app.querySelectorAll('.q-set button').forEach(b=>b.onclick=()=>{setCF('set',+b.dataset.v);home();const c=app.querySelector(`.q-set [data-v="${b.dataset.v}"]`);if(c)c.focus({preventScroll:true})});const rv=$('#rv');if(rv)rv.onclick=()=>{unlock();review()};
const r=$('#rs');if(r)r.onclick=()=>{if(r.dataset.ok){if(Date.now()-r.dataset.ok<700)return;const m0=mem,s0=K.get('ks-'+D.lang,{});mem={};save(mem);K.put('ks-'+D.lang,{});clearRun();home();renderList();toast('習得済みの記録を消しました','元に戻す',()=>{mem=m0;save(mem);K.put('ks-'+D.lang,s0);home();renderList()})}else{r.dataset.ok=Date.now();r.textContent=`もう一度押すと、${D.name}の記録が消えます(習得済み${learned0()}語・練習中${W.filter(w=>!isDone(w)&&seen.has(w.id)).length.toLocaleString()}語)`;setTimeout(()=>{if(r.isConnected){delete r.dataset.ok;r.textContent='記録を消す'}},5000)}}}
const learned0=()=>W.filter(isDone).length.toLocaleString();
function books(){const cur=book?book.id:'';const row=(b,g)=>{const ws=b?b.ids.map(i=>W[i]).filter(Boolean):W,d=ws.filter(isDone).length,on=cur===(b?b.id:''),k=b?b.k:'全';
 return `<button type="button" class="bk2-r${on?' on':''}" style="--bc:${g?g.c:'#4A5468'}" data-b="${b?esc(b.id):''}" aria-pressed="${on}"><span class="bk2-k${k.length>3?' sm':''}">${esc(k)}</span><span class="bk2-m"><span class="bk2-t">${esc(b?b.t:'すべての単語')}${on?'<em>学習中</em>':''}</span>${b&&b.s?`<span class="bk2-s">${esc(b.s)}</span>`:''}<span class="bk2-bar"><i style="width:${ws.length?d/ws.length*100:0}%"></i></span></span><span class="bk2-c"><b>${d}</b>/${ws.length}語</span></button>`};
app.innerHTML=`<div class="bk2"><div class="bk-top"><button type="button" class="qz-back">‹ 戻る</button><p>単語帳を選ぶ</p></div>
${BOOKS.length>2?`<nav class="bk2-j" aria-label="分類">${BOOKS.map((g,i)=>`<button type="button" data-j="${i}" style="--bc:${g.c}">${esc(g.g)}</button>`).join('')}</nav>`:''}
<div class="bk2-list">${row(null,null)}</div>
${BOOKS.map(g=>`<section class="bk2-sec" style="--bc:${g.c}"><h3 class="bk2-h">${esc(g.g)}<small>${g.b.length}冊</small></h3><div class="bk2-list">${g.b.map(b=>row(b,g)).join('')}</div></section>`).join('')}
<p class="small bk-note">試験別の単語帳は、CEFR(A1〜C1)をもとにした難しさの目安で分けたもので、各試験の公式の単語リストではありません。be動詞・代名詞・前置詞のような絵にしにくい語は入っていません。<a href="/apps/phrases-${D.lang}/#kihon">骨組みのことば</a>にまとめてあります。同じ単語が別の単語帳に入っていることもあります。習得済みの記録は単語帳どうしで共通です。</p></div>`;
push_();app.querySelector('.qz-back').onclick=()=>{if(history.state&&history.state.lx)history.back();else{home();$('#bk').focus({preventScroll:true})}};
app.querySelector('.bk2').onkeydown=e=>{if(e.key==='Escape'){e.preventDefault();app.querySelector('.qz-back').click()}};try{(app.querySelector('.bk2-r.on')||app.querySelector('.qz-back')).focus({preventScroll:true})}catch(_){}
app.querySelectorAll('.bk2-j button').forEach(b=>b.onclick=()=>{const t=app.querySelectorAll('.bk2-sec')[+b.dataset.j];scrollTo({top:t.getBoundingClientRect().top+scrollY-app.querySelector('.bk2-j').offsetHeight-(document.querySelector('header.site')||{offsetHeight:60}).offsetHeight-6,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});const f=t.querySelector('.bk2-r');if(f)f.focus({preventScroll:true})});
app.querySelectorAll('.bk2-r').forEach(c=>c.onclick=()=>{setBook(c.dataset.b?findB(c.dataset.b):null);renderList();home();pop_();$('#bk').focus({preventScroll:true});scrollTo({top:app.getBoundingClientRect().top+scrollY-80})});
scrollTo({top:app.getBoundingClientRect().top+scrollY-80});
const J=app.querySelector('.bk2-j');if(J){const hh=(document.querySelector('header.site')||J).offsetHeight,S_=[...app.querySelectorAll('.bk2-sec')],bs=[...J.children];J.style.top=hh-2+'px';let cu=-1;const spy=()=>{if(!J.isConnected)return removeEventListener('scroll',spy);let i=-1;S_.forEach((t,j)=>{if(t.getBoundingClientRect().top<hh+J.offsetHeight+60)i=j});if(i===-1&&scrollY>9)i=-1;if(i===cu)return;cu=i;bs.forEach((b,j)=>b.classList.toggle('on',j===i));if(bs[i])J.scrollTo({left:bs[i].offsetLeft-J.offsetWidth/2+bs[i].offsetWidth/2,behavior:'smooth'})};addEventListener('scroll',spy,{passive:true});spy()}}
/* 次の10語: ①前にできた・まちがえた練習中の語(きょう以降に出す予定のもの) ②まだ見ていない語(やさしい順) ③足りなければ残りの練習中・習得済み
   復習日の来た習得済みの語があれば、2語まで混ぜる */
function pickSet(nw){start(...pick_(nw))}
function pick_(nw){const SET=CF.set,ks=K.get('ks-'+D.lang,{}),t=K.day(),und=WB.filter(w=>!isDone(w));
 const prac=und.filter(w=>seen.has(w.id)),/* 「新しい単語」から始めたときは、「きょうの復習」に出ている語を混ぜない */
 rd=shuf(prac.filter(w=>!ks[w.id]||ks[w.id][1]<=t)).sort((a,b)=>(mem[b.id]||0)-(mem[a.id]||0)),ready=nw===true?(und.filter(w=>!seen.has(w.id)).length>=SET?[]:rd.filter(w=>mem[w.id]!==1)):rd,wait=prac.filter(w=>!rd.includes(w));
 const unseen=und.filter(w=>!seen.has(w.id)),lv=book&&book.id!=='x-first'?unseen:unseen.slice().sort((a,b)=>a.l-b.l),news=shuf(lv.slice(0,30));
 const dw=dueW(),rev=dw.slice(0,und.length<SET?SET-und.length:nw===true?0:2),room=SET-rev.length;
 let set=ready.slice(0,news.length?Math.max(SET/2|0,room-news.length):room);set=[...set,...news.slice(0,room-set.length)];
 if(set.length<room)set=[...set,...rd.filter(w=>!set.includes(w)),...shuf(wait)].slice(0,room);
 if(set.length+rev.length<SET){const more=shuf(WB.filter(w=>isDone(w)&&!rev.includes(w)));rev.push(...more.slice(0,SET-set.length-rev.length))}
 return [shuf(set),rev]}
function review(){const c=chk_().slice(0,CF.set),dw=dueW();if(!dw.length&&!c.length)return ov?leave():home();start(shuf(c),dw.slice(0,c.length?Math.max(0,20-c.length*2):20),true)}
/* 最初の画面に戻ったとき、見える位置まで動かす */
const top_=()=>{const y=app.getBoundingClientRect().top;if(y<0||y>120)scrollTo({top:y+scrollY-(innerWidth<760?66:80),behavior:'instant'})};
/* おまかせで選ばれた単語帳は、始めたときに決まりにする */
const fix=()=>{try{if(book&&!localStorage.getItem(BK))localStorage.setItem(BK,book.id)}catch(_){}};
function start(words,rev=[],chk){fix();let qs=[];const two=new Set(chk?words.filter(w=>mem[w.id]===1&&w.xi).map(w=>[w.id,Math.random()<.5?'pic':'txt'].join()):[]);
ROUNDS.forEach(k=>words.forEach(w=>two.has(w.id+','+k)||qs.push({w,k:(k!=='txt'&&!w.xi)?'txt':k})));
rev.forEach(w=>{const ks=w.xi?ROUNDS:['txt'];qs.push({w,k:ks[Math.random()*ks.length|0],rev:1})});
for(let t=0;t<50;t++){qs=shuf(qs);if(qs.every((x,j)=>!j||qs[j-1].w!==x.w))break}
/* 例文の問題は、その単語の絵・意味の問題のあとに出す */
words.forEach(w=>{const at=[];qs.forEach((x,j)=>{if(x.w===w&&!x.rev)at.push(j)});const e=at.find(j=>qs[j].k==='ex'),l=at[at.length-1];if(e!==undefined&&e!==l){const k=qs[e].k;qs[e].k=qs[l].k;qs[l].k=k}});
const n0={};qs.forEach(x=>{n0[x.w.id]=(n0[x.w.id]||0)+1});
st={q0:qs.length,kn:{},words,rev,base:Object.fromEntries(words.map(w=>[w.id,mem[w.id]||0])),ans:{},ups:{},qs,i:0,ok:0,miss:{},revBack:[],n0,o:[...new Set(qs.map(x=>x.w.id))],l0:learned(),run:0,done:false,prev:null};openQ();shell();q()}
const kbd=t=>`<kbd aria-hidden="true">${t}</kbd>`;
/* マスの順は、はじめて出てくる順。左からうまっていく */
const inOrder=()=>[...st.words,...st.rev].sort((a,b)=>st.o.indexOf(a.id)-st.o.indexOf(b.id));
function shell(){const all=inOrder(),n=all.length;
ov.innerHTML=`<div class="qz"><div class="qz-top"><button type="button" class="qz-back" aria-label="クイズをやめる(ここまでの答えは記録されます)">${ic.x}</button><div class="qz-prog" role="progressbar" aria-label="進みぐあい" aria-valuemin="0" aria-valuemax="100">${all.map(()=>'<i><b></b></i>').join('')}</div><p class="qz-cnt"></p><button type="button" class="qz-cf" aria-label="設定">${ic.vol}</button></div>
<div class="qz-pv"></div>
<div class="qz-stage"><div class="qz-card" tabindex="-1"></div><div class="qz-box"></div></div>
<div class="qz-bar"><button type="button" class="qz-b" data-a="know">${ic.ok}<span>もう覚えた</span></button><button type="button" class="qz-b" data-a="spk">${ic.spk}<span>音声</span></button><button type="button" class="qz-b" data-a="hint">${ic.hint}<span>ヒント</span></button><button type="button" class="qz-b" data-a="dunno">${ic.q}<span>わからない</span></button></div>
<aside class="qz-rail" aria-hidden="true"><p class="qz-rh">${st.words.length?`今回の${n}語`:`きょうの復習 ${n}語`}</p><ol class="${n>12?'two':''}"></ol><p class="qz-keys">${[['1〜4','えらぶ'],['Enter','次へ'],['S','音声'],['H','ヒント'],['0','わからない'],['K','もう覚えた'],['Esc','やめる']].map(([k,t])=>`<span>${kbd(k)} ${t}</span>`).join('')}</p></aside>
<div class="qz-fb" aria-live="polite"></div></div>`;
ov.querySelector('.qz-prog').onclick=()=>toast('棒は1マスが1語。黄色は見た語、濃い色は正解した分です');ov.querySelector('.qz-back').onclick=leave;ov.querySelectorAll('.qz-b').forEach(b=>b.onclick=()=>act(b.dataset.a));ov.querySelector('.qz-cf').onclick=()=>act('cfg');
/* 正解のあとは、どこをタップしても次へ */
ov.addEventListener('pointermove',e=>{if(e.movementX||e.movementY){const z=ov&&ov.querySelector('.nh');if(z)z.classList.remove('nh')}});
ov.querySelector('.qz').addEventListener('click',e=>{if(st.done&&!e.target.closest('button,.qz-fb.sheet')&&Date.now()-st.t1>(st.tapNext?180:600))st.nx()})}
/* 進みぐあい: 単語ごとに1マス。3つの形に答えるたびに3分の1ずつうまる */
function prog(){const all=inOrder(),from=st.i+(st.done?1:0),rem={};st.qs.forEach((x,j)=>{if(j>=from)rem[x.w.id]=(rem[x.w.id]||0)+1});const cur=st.qs[st.i]&&st.qs[st.i].w.id,left=st.qs.length-from;
const f=w=>{const n=st.n0[w.id]||1,v=Math.max(0,1-(rem[w.id]||0)/n);return st.ans[w.id]&&!(st.fx||{})[w.id]&&!st.kn[w.id]?Math.min(v,(n-1)/n):v},cls=w=>(st.miss[w.id]?'m ':'')+(f(w)>=1?'f ':'')+(st.ans[w.id]?'s ':'')+(w.id===cur?'c':'');
const seg=ov.querySelectorAll('.qz-prog i');all.forEach((w,j)=>{seg[j].className=cls(w);seg[j].firstChild.style.transform=`scaleX(${f(w)})`});
const p=ov.querySelector('.qz-prog');p.setAttribute('aria-valuenow',Math.round(all.reduce((a,w)=>a+f(w),0)/all.length*100));p.setAttribute('aria-valuetext',`のこり${left}問`);
ov.querySelector('.qz-cnt').innerHTML=`のこり<b>${left}</b>問`;ov.querySelector('.qz-cnt').dataset.left=left;
ov.querySelector('.qz-rail ol').innerHTML=all.map(w=>`<li class="${cls(w)}${st.ans[w.id]?'':' u'}">${st.ans[w.id]?`<span lang="${D.tts}">${esc(w.w)}</span>`:'<span></span>'}<em>${Array.from({length:st.n0[w.id]||1},(_,j)=>`<i class="${j<Math.round(f(w)*(st.n0[w.id]||1))?'on':''}"></i>`).join('')}</em></li>`).join('')}
/* 長いことばは、いちばん長い1語が入る大きさにする */
const wide=t=>Math.max(...t.split(/[\s-]+/).map(x=>[...x].reduce((a,c)=>a+(/[\u1100-\u9fff\uac00-\ud7af]/.test(c)?1.75:/\p{M}/u.test(c)?.2:1),0)),t.length>16?t.length*.62:0,5);
const mj=t=>`<b${t.length<10?' class="ka"':''}>${esc(t).replace(/・/g,'・<wbr>')}</b>`;
/* 例文の訳。答えの意味のところは＿＿で伏せる。伏せられないときは出さない */
const mask_=w=>{if(!w.t)return '';const m=w.m.replace(/[(（][^)）]*[)）]/g,'').split(/[・、]/).map(x=>x.trim()).filter(x=>x&&(x.length>1||/[\u4e00-\u9fff]/.test(x))).sort((a,b)=>b.length-a.length).find(x=>w.t.includes(x));return m?`<small>${esc(w.t.split(m).join('＿＿'))}</small>`:''};
const ASK={pic:'この単語に合う絵は？',txt:'この単語の意味は？',ex:'この文に合う絵は？',ear:'聞こえた単語の意味は？'};
function q(){const cur=st.qs[st.i],w=cur.w,k=cur.k;clearTimeout(st.tm);st.cur=cur;st.k=k;st.hint=0;st.slow=0;st.done=false;st.tapNext=false;st.t0=Date.now();
const opts=optsOf(cur),root=ov.querySelector('.qz');root.dataset.k=k;root.classList.remove('dn');root.classList.add('nh');
const fb=ov.querySelector('.qz-fb');fb.className='qz-fb';fb.innerHTML='';
const pv=ov.querySelector('.qz-pv');pv.innerHTML=st.prev?`<button type="button" class="qz-prev ${['b','g','n'][+st.prev.ok]}" aria-label="ひとつ前の単語 ${esc(st.prev.w.m)} のカードを開く"><span class="qz-mk">${['×','○','はじめて'][+st.prev.ok]}</span>${st.prev.w.xi?`<img src="${st.prev.w.xi}" alt="" width="64" height="48">`:''}<span class="qz-pt"><b lang="${D.tts}">${esc(st.prev.w.w)}</b><small>${esc(st.prev.w.m)}</small></span></button>`:`<p class="qz-lg">上の棒は1マスが1語。<wbr>${st.words.length?'<i></i>見た ':''}<i class="on"></i>正解した分</p>`;
if(st.prev)pv.firstChild.onclick=()=>wcard([pv.w=st.prev.w],0);
const card=ov.querySelector('.qz-card');card.style.cssText='';card.classList.remove('hn');card.innerHTML=`<p class="qz-ask">${cur.rev?'<span class="qz-rev">復習</span>':!seen.has(w.id)?'<span class="qz-rev n">はじめて</span>':''}${ASK[k]}</p>${k==='ex'?`<p class="qz-sent" lang="${D.tts}">${hl(w)}</p><p class="qz-tr" aria-hidden="true">${esc(w.t)}</p>`
 :k==='ear'?`<button class="qz-ear" type="button" aria-label="もう一度聞く">${ic.spk}</button>`
 :`<p class="qz-word" lang="${D.tts}" style="--n:${wide(w.w).toFixed(1)}">${esc(w.w)}</p>${w.ipa?`<p class="qz-ipa">${ipa_(w.ipa)}</p>`:''}`}<div class="qz-hint" aria-live="polite" hidden></div>`;
const ear=card.querySelector('.qz-ear');if(ear)ear.onclick=()=>act('spk');
const cl=t=>t.length>17?' xl':t.length>11?' l':'';
const ob=(o,j)=>k==='ex'?`<button type="button" class="qz-o pic" data-w="${esc(o.id)}" aria-label="絵${j+1}: ${esc(o.t||o.m)}"><img src="${o.xi}" alt="" width="400" height="300"><span class="qz-cx"><i>${j+1}</i><b>${esc(o.m)}</b></span>${kbd(j+1)}</button>`
 :k==='pic'?`<button type="button" class="qz-o pic" data-w="${esc(o.id)}"><img src="${o.xi}" alt="" width="400" height="300"><span class="qz-cap${cl(o.m)}"><span${o.m.length<10?' class="ka"':''}>${esc(o.m).replace(/・/g,'・<wbr>')}</span></span>${kbd(j+1)}</button>`
 :`<button type="button" class="qz-o txt${o.m.length>17?' l':''}" data-w="${esc(o.id)}"><span>${esc(o.m)}</span>${kbd(j+1)}</button>`;
const box=ov.querySelector('.qz-box');box.style.flex='';box.classList.remove('tx','ld');box.scrollTop=0;box.innerHTML=`<div class="qz-opts ${k==='ex'||k==='pic'?'grid':'list'}" role="group" aria-label="答えをえらぶ">${opts.map(ob).join('')}</div>`;
box.querySelectorAll('.qz-o').forEach(b=>b.onclick=()=>{if(st.done||echo_())return;toast();st.un=null;answer(w,b.dataset.w===w.id,b)});
const hb=ov.querySelector('.qz-b[data-a=hint]');hb.disabled=false;hb.lastChild.textContent='ヒント';ov.querySelector('.qz-b[data-a=spk]').lastChild.textContent='音声';ov.querySelectorAll('.qz-b').forEach(b=>{if(b!==hb)b.disabled=false});
{const im=[...box.querySelectorAll('img')].filter(i=>!i.complete);if(im.length){box.classList.add('ld');let n=im.length;let ng=0;const one=e=>{if(e.type==='error')ng=1;if(--n<=0){if(ng)plain();box.classList.remove('ld')}},plain=()=>{if(st.cur!==cur)return;if(k==='ex')box.querySelectorAll('.qz-o').forEach(o=>{const i=o.querySelector('img');if(i){const s=document.createElement('span');s.className='qz-alt';s.textContent=W.find(x=>x.id===o.dataset.w).m;i.replaceWith(s)}});else box.classList.add('tx')};im.forEach(i=>{i.addEventListener('load',one);i.addEventListener('error',one)});setTimeout(()=>{if(st.cur!==cur||st.done||!box.classList.contains('ld'))return;if(k==='ex'){plain();box.classList.remove('ld')}},6000)}else box.classList.remove('ld')}
zoom_();fit_(card);prog();saveRun();warm(cur);warm(st.qs[st.i+1]);warm(st.qs[st.i+2]);focusQ();
const at=st.i;if(CF.auto)setTimeout(()=>{if(ov&&st.cur===cur&&st.i===at&&!st.done)say(k==='ex'?w.e:w.w)},200)}
function act(a){const cur=st.cur,w=cur&&cur.w,k=st.k;if(a==='cfg'){clearTimeout(st.tm);settings();return}
if(a==='spk'){const b=ov.querySelector('.qz-b[data-a=spk]').lastChild;say(k==='ex'&&!st.done?w.e:w.w,st.slow);st.slow=!st.slow;b.textContent=st.slow?'ゆっくり':'音声';return}
if(st.done||echo_())return;
if(a==='dunno'){toast();st.un=null;answer(w,false,null);return}
if(a==='hint'){st.hint++;const h=ov.querySelector('.qz-hint'),b=ov.querySelector('.qz-b[data-a=hint]');
 if(st.hint===1){const bx=ov.querySelector('.qz-box'),cd=ov.querySelector('.qz-card');if(getComputedStyle(cd.parentNode).flexDirection==='column'&&!ov.classList.contains('big')){bx.style.flex=`0 0 ${bx.offsetHeight}px`;cd.style.cssText='flex:1 1 0;min-height:0'}cd.classList.add('hn');h.hidden=false;h.innerHTML=k==='ex'?`<b lang="${D.tts}">${esc(w.w)}</b> ＝ ${esc(w.m)}`:w.e?`<span lang="${D.tts}">${hl(w)}</span>${mask_(w)}`:`${esc(D.pos[w.p])}`;b.lastChild.textContent='2択にする'}
 else{shuf([...ov.querySelectorAll('.qz-o')].filter(x=>x.dataset.w!==w.id)).slice(0,2).forEach(x=>{x.disabled=true;x.classList.add('out')});b.disabled=true;focusQ()}return}
if(a==='know')know(w)}
/* 「もう覚えた」: すぐ習得済みにして次へ。次の問題に答えるまでは元に戻せる */
function know(w){const id=w.id,ks=K.get('ks-'+D.lang,{})[id],was={v:mem[id],ks,seen:seen.has(id),qs:st.qs.slice(),i:st.i,ok:st.ok,ans:Object.assign({},st.ans),prev:st.prev,done:st.done};
setMem(w,2);st.kn[id]=1;renderList();st.qs=st.qs.filter((x,j)=>j<=st.i||x.w!==w);
const back=()=>{clearTimeout(st.tm);delete st.kn[id];if(was.v===undefined)delete mem[id];else mem[id]=was.v;save(mem);const s=K.get('ks-'+D.lang,{});if(was.ks)s[id]=was.ks;else delete s[id];K.put('ks-'+D.lang,s);if(!was.seen){seen.delete(id);saveSeen()}
 Object.assign(st,{qs:was.qs,i:was.i,ok:was.ok,ans:was.ans,prev:was.prev});renderList();if(was.done){st.i++;if(st.i>=st.qs.length)return done()}q()};
/* 結果や最初の画面に移ったあとは、その単語の記録だけを戻す */
const undo=()=>{const live=ov&&st.words&&!st.kept;st.un=null;if(st.kn)delete st.kn[id];if(live)return back();if(was.v===undefined)delete mem[id];else mem[id]=was.v;save(mem);const s=K.get('ks-'+D.lang,{});if(was.ks)s[id]=was.ks;else delete s[id];K.put('ks-'+D.lang,s);if(!was.seen&&!was.done){seen.delete(id);saveSeen()}
 const r=K.get(RK,null);if(r&&r.m&&id in r.m){r.m[id]=mem[id]===undefined?-1:mem[id];if(!was.ans[id])delete r.ans[id];K.put(RK,r)}renderList();if(ov)done();else home()};
const go_=was.done;st.un=[`「${w.w}」を習得済みにしました`,'元に戻す',undo];if(go_)st.nx();else answer(w,true,null,true);
setTimeout(()=>{if(ov&&st.un&&!st.kept)toast(...st.un)},go_?0:260)}
/* まちがえた問題を、少しあとに入れる。同じ単語の問題とは、あいだを2問以上あける */
/* 結果の花: 花びら1枚が1語(少ない語数のときは1語を数枚で)。まちがえずに答えた語のぶんだけ咲く。全部なら満開(二重の花) */
const flower=(ok0,n0,fx=0,kc=0)=>{const m=n0<3?Math.ceil(6/n0):1,ok=ok0*m,n=n0*m,w=Math.min(44,68*Math.tan(Math.PI/n)*1.32),pt=(a,b,x)=>`M0 ${-a}C${x} ${-a-8} ${x} ${-b} 0 ${-b}C${-x} ${-b} ${-x} ${-a-8} 0 ${-a}Z`,g=(i,o,c,d,x,k)=>`<g transform="rotate(${(i+o)*360/n})"><path class="${c}" style="--i:${i+k}" d="${pt(30,d,x)}"/></g>`,A=[...Array(n).keys()];
return `<svg class="qr-fl${ok===n?' full':''}" viewBox="-100 -100 200 200" aria-hidden="true">${ok===n?A.map(i=>g(i,.5,'fb',97,w,n)).join(''):''}${A.map(i=>g(i,0,i<ok-kc*m?'on':i<ok?'kc':i<ok+fx*m?'hf':'no',ok===n?86:92,w,0)).join('')}<circle r="35"${ok?'':' class="z"'}/>${ok?`<text y="13" text-anchor="middle">${ok0-kc}</text>`:''}</svg>`};
const again=w=>{if(st.qs.length>=st.q0+st.words.length+st.rev.length)return;let p=Math.min(st.i+4,st.qs.length);const near=p=>[p-2,p-1,p,p+1].some(j=>j>=0&&st.qs[j]&&st.qs[j].w===w);let q=p;while(q<st.qs.length&&near(q))q++;st.qs.splice(near(q)?p:q,0,{w,k:st.qs[st.i].k})};
function answer(w,good,btn,skip){st.done=true;st.t1=Date.now();ov.querySelector('.qz').classList.add('dn');
ov.querySelectorAll('.qz-o').forEach(x=>{x.disabled=true;if(x.dataset.w===w.id){x.classList.add('ok');x.insertAdjacentHTML('beforeend',`<span class="qz-bd">${ic.ok}</span>`)}});
if(btn&&!good){btn.classList.add('ng');btn.insertAdjacentHTML('beforeend',`<span class="qz-bd">${ic.x}</span>`)}
if(!skip)K.log(D.lang,st.qs[st.i].rev?3:0);if(!skip&&st.qs[st.i].rev)K.log(D.lang,0);
if(good&&st.qs[st.i].rev&&!st.miss[w.id]&&isDone(w)&&!st.ups[w.id])st.ups[w.id]=K.up(D.lang,w.id);
const first=!skip&&!seen.has(w.id);/* はじめて見た単語の1問目は、まちがいに数えない */
/* 2択にして答えた問題は、まちがいにはしないが、もう一度出す */
const half=good&&!skip&&!first&&st.hint>1&&!st.qs[st.i].rev;if(half)again(w);const q0_=st.qs.length;
if(good)st.ok++;else if(first){(st.fw=st.fw||{})[w.id]=1;if(st.qs.filter((x,j)=>j>st.i&&x.w===w).length<3)again(w)}else{st.miss[w.id]=(st.miss[w.id]||0)+1;if(st.qs[st.i].rev&&isDone(w)){setMem(w,0);K.set(D.lang,w.id,-1);st.revBack.push(w)}if(st.miss[w.id]<=2)again(w)}
st.hl=st.hl||{};if(good&&!skip&&st.hint)st.hl[w.id]=1;st.fx=st.fx||{};if(good)st.fx[w.id]=1;else delete st.fx[w.id];st.prev={w,ok:good?1:first?2:0};st.ans[w.id]=1;seen.add(w.id);saveSeen();st.run=good?(st.run||0)+(skip?0:1):0;
if(st.qs.length>q0_){const c=ov.querySelector('.qz-cnt');c.classList.remove('up');void c.offsetWidth;c.classList.add('up')}
const more=st.qs.some((x,j)=>j>st.i&&x.w===w);
const at=st.i,nx=st.nx=()=>{if(!ov||st.i!==at||!st.done)return;clearTimeout(st.tm);st.i++;st.i<st.qs.length?q():done()};
prog();saveRun();if(!skip)beep(good);if(CF.auto&&!skip)say(w.w);ov.querySelectorAll('.qz-b').forEach(b=>{if(b.dataset.a!=='spk')b.disabled=true});
const fb=ov.querySelector('.qz-fb');
if(good&&(!first||CF.pace==='fast')){const self=CF.pace==='self'&&!skip;fb.className='qz-fb strip';fb.innerHTML=`<span class="qz-fm">${ic.ok}</span><p><span class="vh">正解。</span><b lang="${D.tts}">${esc(w.w)}</b><span>${esc(w.m)}</span>${st.k==='ex'&&!skip?`<span class="vh">${esc(w.t)}</span>`:''}</p>${half&&more?'<em>あとで<wbr>もう一度</em>':st.run>=5&&st.run%5===0?`<em>${st.run}問<wbr>つづけて正解</em>`:''}${self?`<button type="button" class="q-go">次へ${kbd('Enter')}</button>`:''}`;
 if(self){st.tapNext=true;st.go=null;const g=fb.querySelector('.q-go');g.onclick=()=>{if(Date.now()-st.t1>260)nx()};g.focus({preventScroll:true});return}
if(!fb.querySelector('.q-go'))try{ov.querySelector('.qz-card').focus({preventScroll:true})}catch(_){}
 /* 読み上げの途中で切れないように、「ひと呼吸」では声が終わるまで少しだけ待つ */
 st.tapNext=true;st.go=()=>{clearTimeout(st.tm);st.tm=setTimeout(nx,450)};const t0=Date.now(),tick=()=>{if(CF.pace==='mid'&&!skip&&S&&S.speaking&&Date.now()-t0<1900)st.tm=setTimeout(tick,120);else nx()};st.tm=setTimeout(tick,skip?250:CF.pace==='fast'?(first?900:420):st.k==='ex'?Math.min(3400,1500+w.t.length*60):900);return}
const ch=btn&&!good?W.find(x=>x.id===btn.dataset.w):null;
const late=btn&&innerWidth<1100;fb.className='qz-fb sheet '+(good?'ok':first?'first':'ng')+(late?' late':'');
fb.innerHTML=`<div class="qz-fs"><p class="qz-fh"><span class="qz-fm">${good?ic.ok:first?'!':ic.x}</span><b>${good?'正解！':`正解は<wbr>「${esc(w.m)}」`}</b><small>${good?'はじめての単語':first?`${more?'もう一度出ます。':''}<wbr>まちがいには数えません`:more?'少しあとに、もう一度出ます':'次の回に、また出ます'}</small></p>
<div class="qz-ans">${w.xi?`<img src="${w.xi}" alt="" width="400" height="300">`:''}<div><p class="qz-aw"><b lang="${D.tts}" style="--n:${wide(w.w).toFixed(1)}">${esc(w.w)}</b><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="単語を読み上げる">▶</button></p>${w.ipa?`<p class="qz-ai">${ipa_(w.ipa)}</p>`:''}<p class="qz-am"><span>${D.ps[w.p]}</span>${mj(w.m)}</p></div></div>
${w.e?`<div class="qz-ex"><p class="qz-ae" lang="${D.tts}">${hl(w)}</p><button class="say sm" type="button" data-say="${esc(w.e)}" data-lang="${D.tts}" aria-label="例文を読み上げる">▶</button><p class="qz-at">${esc(w.t)}</p></div>`:''}
${ch?`<div class="qz-you">${ch.xi?`<img src="${ch.xi}" alt="" width="400" height="300">`:''}<p><small>えらんだ答え</small><b lang="${D.tts}">${esc(ch.w)}</b> <span>${esc(ch.m)}</span></p></div>`:''}</div>
<div class="qz-fg">${first&&good?`<button type="button" class="qz-kn">もう覚えた</button>`:''}<button type="button" class="q-go">次へ${kbd('Enter')}</button><small class="qz-any">問題の側を押しても、次へ進みます</small></div>`;
fit_(fb);const go=fb.querySelector('.q-go'),kn=fb.querySelector('.qz-kn');
/* 続けて2回タップしたときに、説明を読む前に進んでしまわないように */
go.onclick=()=>{if(Date.now()-st.t1>(late?460:btn?260:620))nx()};if(kn)kn.onclick=()=>know(w);try{go.focus({preventScroll:true})}catch(_){}}
/* 答えたぶんを記録する。何度呼んでも同じ結果になるように、始めたときの段階(st.base)から数える。
   全部の形に答えた語は1段階上がり、途中の語・まちがえた語は「練習中」のまま、次の回でまた出る */
function keep(all){if(!st.words||st.kept)return;const newly=[],left=new Set(all?[]:st.qs.slice(st.i+(st.done?1:0)).map(x=>x.w.id));
st.words.forEach(w=>{const id=w.id;if(!st.ans[id]||(isDone(w)&&!st.miss[id]))return;if(st.miss[id])mem[id]=0;else if(left.has(id)){mem[id]=st.base[id]}else{mem[id]=st.base[id]+1;if(mem[id]>=2)newly.push(id)}});save(mem);
st.words.forEach(w=>{const id=w.id;if(!st.ans[id])return;if(st.miss[id]||(left.has(id)&&(mem[id]||0)<2))K.set(D.lang,id,-1);else if(mem[id]===1)K.set(D.lang,id,0)});K.fresh(D.lang,newly);K.ensure(D.lang);if(all)st.kept=true;else saveRun()}
addEventListener('pagehide',()=>keep());document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')keep()});
/* 結果。10語の回も、復習だけの回も、同じ形で出す */
function done(){keep(true);if(st.words.length)clearRun();renderList();toast();
const ws=st.words,rv=st.rev,only=!ws.length,all=[...ws,...rv],n=all.length,bad=all.filter(w=>st.miss[w.id]),ok=all.filter(w=>!st.miss[w.id]).length,l=learned(),sk=K.streak(),pr=WB.filter(w=>!isDone(w)&&seen.has(w.id)).length,when=d=>d>=30?Math.round(d/30)+'か月後':d===7?'1週間後':d+'日後';
const fx=bad.filter(w=>(st.fx||{})[w.id]).length;
const wn=all.filter(w=>(st.fw||{})[w.id]&&!st.miss[w.id]&&!st.kn[w.id]).length,hn=all.filter(w=>(st.hl||{})[w.id]).length;
const msg=ok===n?(only?'全部、おぼえていました！':'ぜんぶできました！'):only?'復習できました':ok>=n*.8?'よくできました！':fx&&ok+fx===n?'まちがえた語も、<wbr>さいごは正解！':ok>=n*.5?`あと${n-ok}語、<wbr>もう一度いきましょう`:'くり返すほど、<wbr>覚えられます';
const bd=w=>st.miss[w.id],kn_=w=>st.kn[w.id]&&!bd(w)&&isDone(w),kc=all.filter(kn_).length,isN=w=>isDone(w)&&(st.base[w.id]||0)<2&&!kn_(w),fx_=w=>(st.fx||{})[w.id],GR=[['h','まちがえたあとに正解',ws.filter(w=>bd(w)&&fx_(w)),'次の回にも出ます'],['b','さいごにまちがえた',ws.filter(w=>bd(w)&&!fx_(w)),'次の回にも出ます'],['b','練習中に戻した',rv.filter(bd)],['g','習得済みになった',ws.filter(w=>!bd(w)&&isN(w))],['g','あした もう一度',ws.filter(w=>!bd(w)&&!isDone(w)),'できれば習得済み'],['g',only?'覚えていた':'復習できた',[...ws.filter(w=>!bd(w)&&isDone(w)&&!isN(w)&&!kn_(w)),...rv.filter(w=>!bd(w)&&!kn_(w))]],['g','「もう覚えた」にした',all.filter(kn_)]].filter(g=>g[2].length);
const list=GR.flatMap(g=>g[2]),wbn=book?book.t:'すべての単語',pc=x=>WB.length?x/WB.length*100:0;let ix=0;
const item=w=>`<li class="${bd(w)?fx_(w)?'h':'b':'g'}"><button type="button" data-i="${ix++}">${w.xi?`<img src="${w.xi}" alt="" width="400" height="300">`:''}<span class="qr-m">${bd(w)&&!fx_(w)?ic.x:ic.ok}</span><span class="qr-x"><b lang="${D.tts}">${esc(w.w)}</b><span>${esc(w.m)}</span>${rv.includes(w)&&!bd(w)?`<small>次は${when(st.ups[w.id]||3)}</small>`:''}${(st.hl||{})[w.id]&&!bd(w)?'<small>ヒントあり</small>':''}${(st.fw||{})[w.id]&&!bd(w)&&!kn_(w)?'<small>はじめはまちがえた</small>':''}</span></button></li>`;
const fin=book&&l===WB.length&&st.l0<l,uns=WB.some(w=>!isDone(w)&&!seen.has(w.id)),nx_=fin?'次の単語帳を選ぶ':!uns&&l<WB.length?'練習中の単語を仕上げる':only?'新しい単語を覚える':`次の${CF.set}語へ`,left=dueW().length+chk_().filter(w=>!bad.includes(w)).length;
const pv_=fin||left?0:pick_(only?true:0),nw_=pv_?pv_[0].filter(w=>!seen.has(w.id)).length:0,ol_=pv_?pv_[0].length+pv_[1].length-nw_:0,mx_=nw_&&ol_?`新しい${nw_}語と復習${ol_}語`:'';
const B=[bad.length&&!only?['again',`まちがえた${bad.length}語を<wbr>もう一度`]:0,left?['rv',only||rv.length?'復習の<wbr>つづき':'きょうの<wbr>復習',`のこり${dueW().length+chk_().length}語`]:0,['next',nx_,mx_]].filter(Boolean);
ov.innerHTML=`<div class="qr"><div class="qr-t"><button type="button" class="qz-back" id="back" aria-label="最初の画面へ">${ic.x}</button></div>
<div class="qr-f${B.length>2?' q3':''}">${B.map(([id,t,m],j)=>`<button class="q-go${j?' q-go2':''}" type="button" id="${id}"><span>${t}${j?'':kbd('Enter')}</span>${m?`<small>${m}</small>`:''}</button>`).join('')}</div>
<div class="qr-b"><div class="q-res"><div class="qr-s">${flower(ok,n,fx,kc===n?0:kc)}<h2 class="qr-h" tabindex="-1">${fin?`「${esc(book.t)}」を<wbr>ぜんぶ習得しました！`:msg}</h2><p class="q-score">${kc===n?`${n}語とも「もう覚えた」にしました`:`${n}語のうち<b>${ok-kc}</b>語を${only?'思い出せました':'まちがえずに正解'}${kc?`<span class="qr-fx"><i class="kc"></i>${kc}語は「もう覚えた」</span>`:''}`}${fx?`<span class="qr-fx"><i></i>${fx}語は、まちがえたあとに正解</span>`:''}${wn?`<span class="qr-fx">はじめて見て、まちがえてから覚えた語 ${wn}語</span>`:''}${hn?`<span class="qr-fx">ヒントを使った語 ${hn}語</span>`:''}${n-ok-fx>0?`<span class="qr-fx"><i class="no"></i>${n-ok-fx}語は、さいごにまちがえた</span>`:''}</p>
<div class="qr-p"><p><span>${esc(wbn)}</span>${l?'習得済み':'練習中'}<b>${(l||pr).toLocaleString()}</b>/ ${WB.length.toLocaleString()}語${l>st.l0?`<em>+${l-st.l0}</em>`:''}</p><span class="q-bar"><i class="p" style="width:${pc(l+pr)}%"></i><i style="width:${pc(Math.min(l,st.l0))}%"></i></span><p class="qr-d">${pr&&l?`練習中 ${pr}語　`:''}きょうは${sk.today}問${sk.n>1?`<b class="qr-k">${sk.n}日連続</b>`:''}</p></div></div>
<div class="qr-g">${GR.map(([c,t,x,note])=>`<section class="${c}"><h3>${t}<b>${x.length}</b>語${note?`<small>${note}</small>`:''}</h3><ul class="qr-l">${x.map(item).join('')}</ul></section>`).join('')}<p class="small">単語を押すと、例文と発音をもう一度見られます。</p></div></div></div></div>`;
/* 最後の問題の「次へ」を2度押したときに、結果を見る前に次の回が始まらないように */
const t2=Date.now(),ok_=f=>()=>{if(Date.now()-t2>600)f()};const o=s=>ov.querySelector(s),a=o('#again'),r=o('#rv');if(a)a.onclick=ok_(()=>start([...st.words,...st.rev].filter(w=>st.miss[w.id])));if(r)r.onclick=ok_(review);o('#next').onclick=ok_(fin?()=>{closeQ();books()}:()=>pickSet(only?true:0));o('#back').onclick=leave;ov.querySelectorAll('.qr-l button').forEach(b=>b.onclick=()=>wcard(list,+b.dataset.i));
const bar=ov.querySelectorAll('.qr-p .q-bar i')[1];if(bar)requestAnimationFrame(()=>requestAnimationFrame(()=>{bar.style.width=pc(l)+'%'}));fit_(ov);focusQ();if(st.un)toast(...st.un)}
/* 単語の一覧: 検索・しぼりこみ。60語ずつ出す */
const LS_={t:'all',q:'',n:60};
const norm=t=>t.toLocaleLowerCase().normalize('NFD').replace(/[\u0300-\u036f\u064b-\u0652]/g,'').normalize('NFC');
function renderList(){const box=document.getElementById('qlist');if(!box)return;
if(!box.querySelector('.ql-s')){box.innerHTML=`<h2 class="ql-h">単語をさがす</h2><div class="ql-s"><input type="search" id="qls" placeholder="${D.lang==='en'?'英語・日本語':esc(D.name)+'・日本語・英語'}でさがす" autocomplete="off" autocapitalize="off" aria-label="単語をさがす"></div><div class="ql-tabs"></div><p class="ql-c" aria-live="polite"></p><ul class="ql"></ul><button type="button" class="ql-more">もっと見る</button>`;
 const inp=box.querySelector('#qls');inp.oninput=()=>{LS_.q=inp.value.trim();LS_.n=60;renderList()};
 box.querySelector('.ql-more').onclick=()=>{LS_.n+=60;renderList()};
 const ul=box.querySelector('.ql');
 ul.onclick=e=>{const li=e.target.closest('li[data-w]');if(!li)return;const w=W.find(x=>x.id===li.dataset.w);const mv=e.target.closest('.ql-mv');
  if(mv){const on=!isDone(w),un=flip(w);toast(on?`「${w.w}」を習得済みにしました`:`「${w.w}」を練習中に戻しました`,'元に戻す',()=>{un();renderList();if(!ov&&document.querySelector('.q-home'))home()});renderList();const m2=box.querySelector(`.ql-mv[data-w="${CSS.escape(w.id)}"]`);if(m2)m2.focus({preventScroll:true});if(document.querySelector('.q-home')&&!ov)home();return}if(e.target.closest('.say'))return;wcard(LS_.list,LS_.list.indexOf(w))};}
const row=w=>`<li data-w="${esc(w.id)}">${w.xi?`<img src="${w.xi}" alt="" width="64" height="48" loading="lazy">`:''}<button type="button" class="ql-w" aria-label="${esc(w.w)} ${esc(w.m)} のカードを開く"><b lang="${D.tts}">${esc(w.w)}</b>${w.ipa?`<span class="ql-ipa">${ipa_(w.ipa)}</span>`:''}<span class="ql-m">${esc(w.m)}</span></button><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="${esc(w.w)}(${esc(w.m)})を読み上げる">▶</button><button type="button" class="ql-mv${isDone(w)?' on':seen.has(w.id)?' pr':''}" data-w="${esc(w.id)}" aria-pressed="${isDone(w)}" aria-label="${esc(w.m)}: 習得済み" title="${isDone(w)?'習得済み(押すと練習中に戻す)':seen.has(w.id)?'練習中(押すと習得済みにする)':'押すと習得済みにする'}">${ic.ok}</button></li>`;
const st_={all:()=>true,prac:w=>!isDone(w)&&seen.has(w.id),done:isDone},q=norm(LS_.q);
/* 検索しているあいだは単語帳をこえて全部の語からさがす */
const hq=hira(LS_.q);if(q&&!YM&&/[ぁ-ヶ]/.test(LS_.q))loadY();
let base=q?W.filter(w=>norm(w.w).includes(q)||w.m.includes(LS_.q)||norm(w.id).includes(q)||(YM&&/^[ぁ-んー・]+$/.test(hq)&&(' '+(YM[w.id]||'')).includes(' '+hq))):WB,near=0;
/* 見つからないときは、つづりが1〜2文字ちがう語を出す */
if(q&&q.length>3&&(!base.length||/^[a-z]+$/.test(q)&&!base.some(w=>rank(w,q)<2))){const b0=base;const c=W.map(w=>[w,lev(norm(w.w),q)]).filter(x=>x[1]<=(q.length>6?2:1)).sort((a,b)=>a[1]-b[1]||a[0].l-b[0].l).slice(0,12);if(c.length){near=1;base=c.map(x=>x[0]);base.push(...b0.filter(w=>!base.includes(w)))}}
if(q&&!near)base.sort((a,b)=>rank(a,q)-rank(b,q));
const TB=[['all',q?'見つかった語':'すべて'],['prac','練習中'],['done','習得済み']];
box.querySelector('.ql-tabs').innerHTML=TB.map(([k,t])=>`<button type="button" data-t="${k}" class="${LS_.t===k?'on':''}" aria-pressed="${LS_.t===k}">${t} <b>${base.filter(st_[k]).length.toLocaleString()}</b></button>`).join('');
box.querySelectorAll('.ql-tabs button').forEach(b=>b.onclick=()=>{LS_.t=b.dataset.t;LS_.n=60;renderList();box.querySelector(`.ql-tabs [data-t=${LS_.t}]`).focus({preventScroll:true})});
const list=LS_.list=base.filter(st_[LS_.t]);
box.querySelector('.ql-c').innerHTML=`<span>${near?`「${esc(LS_.q)}」はありません。もしかして:`:q?`「${esc(LS_.q)}」 ${list.length}語`:book?`単語帳「${esc(book.t)}」の語`:''}</span><span class="ql-lg"><i>${ic.ok}</i>押すと習得済み</span>`;
box.querySelector('.ql').innerHTML=list.slice(0,LS_.n).map(row).join('')||`<li class="ql-empty">${q?'見つかりませんでした。ほかの言い方や英語でもさがせます。<a href="/apps/kurabe/?q='+encodeURIComponent(LS_.q)+'">11言語の辞書でさがす →</a>':LS_.t==='done'?'まだありません。クイズで覚えるか、✓ を押すとここに入ります。':'まだありません。クイズで出た単語がここに入ります。'}</li>`;
box.querySelector('.ql-more').hidden=list.length<=LS_.n}
/* ひらがなの読みは、はじめて使うときに辞書の索引から読む */
let YM=null,yl=0;const hira=t=>t.replace(/[ァ-ヶ]/g,c=>String.fromCharCode(c.charCodeAt(0)-96));
function loadY(){if(yl)return;yl=1;fetch('/apps/data/x/index.json').then(r=>r.json()).then(d=>{YM={};d.words.forEach(x=>{YM[x[0]]=hira(x[2]+' '+x[3]+' '+x[4]).replace(/・/g,' ')});renderList()}).catch(()=>{yl=0})}
const lev=(a,b)=>{if(Math.abs(a.length-b.length)>2)return 9;let p=[...Array(b.length+1).keys()],o=null;for(let i=1;i<=a.length;i++){const c=[i];for(let j=1;j<=b.length;j++){c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));if(o&&i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])c[j]=Math.min(c[j],o[j-2]+1)}o=p;p=c}return p[b.length]};
const rank=(w,q)=>{const a=norm(w.w).replace(/^(?:(?:the|el|la|los|las|le|les|der|die|das|il|lo|i|gli|o|a|os|as) |l')/,''),m=w.m.split('・');return a===q||w.id===q||m.includes(LS_.q)||(YM&&(' '+YM[w.id]+' ').includes(' '+hira(LS_.q)+' '))?0:a.startsWith(q)?1+Math.min(.8,(a.length-q.length)/40):w.id.startsWith(q)||w.m.startsWith(LS_.q)?1.9:2};
/* 単語カード(一覧からタップで開く) */
let wcEl=null,wcBack=null;
function wcClose(){if(!wcEl)return;wcEl.remove();wcEl=null;document.body.classList.remove('wc-open');pop_();cont_();document.removeEventListener('keydown',wcKey);if(wcBack&&wcBack.isConnected)try{wcBack.focus({preventScroll:true})}catch(_){}else if(ov)focusQ()}
function wcKey(e){if(!wcEl)return;if(e.key==='Tab')trap(wcEl,e);else if(e.key==='Escape')wcClose();else if(e.key==='ArrowRight')wcEl.querySelector('.wc-nx')?.click();else if(e.key==='ArrowLeft')wcEl.querySelector('.wc-pv')?.click()}
function wcard(list,i){if(i<0||!list[i])return;const w=list[i];if(!wcEl){wcBack=document.activeElement;wcEl=document.createElement('div');wcEl.className='wc';wcEl.setAttribute('role','dialog');wcEl.setAttribute('aria-modal','true');wcEl.setAttribute('aria-label','単語カード');wcEl.style.setProperty('--c',C_());document.body.appendChild(wcEl);clearTimeout(st.tm);push_();document.body.classList.add('wc-open');document.addEventListener('keydown',wcKey)}
wcEl.innerHTML=`<div class="wc-bg"></div><div class="wc-card"><button type="button" class="wc-x" aria-label="閉じる">×</button>
${w.xi?`<img class="wc-img" src="${w.xi}" alt="">`:''}
<div class="wc-body"><p class="wc-w"><b lang="${D.tts}">${esc(w.w)}</b><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="単語を読み上げる">▶</button></p>
${w.ipa?`<p class="wc-ipa">${ipa_(w.ipa)}</p>`:''}<p class="wc-m"><span>${D.ps[w.p]}</span>${esc(w.m)}</p>
${w.e?`<div class="wc-ex"><p lang="${D.tts}"><span>${hl(w)}</span><button class="say sm" type="button" data-say="${esc(w.e)}" data-lang="${D.tts}" aria-label="例文を読み上げる">▶</button></p><p class="wc-t">${esc(w.t)}</p></div>`:''}
<p class="wc-o"><a class="wc-ot">ほかの言語ではどう言う？ →</a></p>
<button type="button" class="wc-mv">${isDone(w)?'未習得に戻す':'✓ 習得済みにする'}</button></div>
<div class="wc-nav"${list.length>1?'':' hidden'}><button type="button" class="wc-pv" ${i?'':'disabled'} aria-label="前の単語">‹</button><span>${list.length>1?`${i+1} / ${list.length}`:''}</span><button type="button" class="wc-nx" ${i<list.length-1?'':'disabled'} aria-label="次の単語">›</button></div></div>`;
wcEl.querySelector('.wc-bg').onclick=wcClose;wcEl.querySelector('.wc-x').onclick=wcClose;
fit_(wcEl);{const cx=wcEl.querySelector('.wc-ot');if(cx)cx.href='/apps/kurabe/#'+encodeURIComponent(w.id)}
wcEl.querySelector('.wc-pv').onclick=()=>wcard(list,i-1);wcEl.querySelector('.wc-nx').onclick=()=>wcard(list,i+1);
wcEl.querySelector('.wc-mv').onclick=()=>{flip(w);const b=wcEl.querySelector('.wc-mv');b.textContent=isDone(w)?'未習得に戻す':'✓ 習得済みにする';b.classList.toggle('on',isDone(w));renderList();if(document.querySelector('.q-home')&&!ov)home()};
let sx=null;const c=wcEl.querySelector('.wc-card');c.ontouchstart=e=>{sx=e.touches[0].clientX};c.ontouchend=e=>{if(sx===null)return;const dx=e.changedTouches[0].clientX-sx;sx=null;if(Math.abs(dx)>60)wcard(list,dx<0?i+1:i-1)};
try{wcEl.querySelector('.wc-x').focus({preventScroll:true})}catch(_){};say(w.w)}
renderList();
/* スマホで、いまの言語の札が見える所まで送っておく */
{const a=document.querySelector('.ah-langs [aria-current]');if(a){const n=a.parentNode;n.scrollLeft=a.offsetLeft-n.offsetLeft-(n.clientWidth-a.offsetWidth)/2}}
/* 引き継ぎ(端末間の同期): 中身は kqSync(四択クイズとフラッシュカードの記録をまとめる) */
const IDS=W.map(w=>w.id);
const bindSync=()=>{if(window.kqSync)kqSync.bind(IDS,syncAsk)};
function syncAsk(d){kqSync.ask(app,d,()=>{mem=load();seen=new Set();try{seen=new Set(JSON.parse(localStorage.getItem(SK)||'[]'))}catch(_){}Object.keys(mem).forEach(id=>seen.add(id));
 try{const sv=localStorage.getItem('kq-vol');if(sv!==null)VOL=Math.min(1,Math.max(0,+sv))}catch(_){}renderList();home()},()=>home())}
const chk=async()=>{const d=window.kqSync?await kqSync.fromHash(IDS):null;if(d){syncAsk(d);return true}return false};
window.addEventListener('hashchange',()=>{chk().then(ok=>{if(ok)scrollTo({top:app.getBoundingClientRect().top+scrollY-80})})});
chk().then(ok=>{if(ok)return;home();if(/[?&]review=1/.test(location.search)&&(dueW().length||chk_().length)){history.replaceState(null,'',location.pathname);review()}})})();
