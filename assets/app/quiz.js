(()=>{const D=window.KW;const W=D.words,KEY='kq-'+D.lang;
const $=s=>document.querySelector(s),app=$('#qa');let st={};
const load=()=>{try{return JSON.parse(localStorage.getItem(KEY))||{}}catch(_){return{}}},save=m=>{try{localStorage.setItem(KEY,JSON.stringify(m))}catch(_){}if(window.kqLink)kqLink.fromQ(D.lang,m)};
if(window.kqLink)kqLink.unify(D.lang);let mem=load();const isDone=w=>(mem[w.id]||0)>=2;
/* 単語帳: 選んだ単語帳の単語だけを出題・一覧表示する(選択はこの端末に保存) */
const BOOKS=D.books||[],BK='kq-'+D.lang+'-book';const findB=id=>{for(const g of BOOKS)for(const b of g.b)if(b.id===id)return Object.assign({g:g.g,c:g.c},b);return null};
let book=null,WB=W;const setBook=(b,auto)=>{book=b;WB=b?b.ids.map(i=>W[i]).filter(Boolean):W;try{if(!auto||K.bookParam())localStorage.setItem(BK,b?b.id:'all')}catch(_){}};
/* 段階を変える(習得済みにしたら復習の予定を付け、外したら予定も消す) */
const setMem=(w,v)=>{mem[w.id]=v;save(mem);if(v>=2)K.fresh(D.lang,[w.id]);else K.ensure(D.lang)};
const dueW=()=>{const ix=new Map(W.map(w=>[w.id,w]));return K.due(D.lang).map(id=>ix.get(id)).filter(Boolean)};
const learned=()=>WB.filter(isDone).length;
const SK='kq-'+D.lang+'-seen';let seen=new Set();try{seen=new Set(JSON.parse(localStorage.getItem(SK)||'[]'))}catch(_){}
Object.keys(mem).forEach(id=>seen.add(id));const saveSeen=()=>{try{localStorage.setItem(SK,JSON.stringify([...seen]))}catch(_){}};
try{const s=localStorage.getItem(BK),b=findB(K.bookParam()||s)||(!s&&!seen.size?findB('x-first'):null);if(b)setBook(b,1)}catch(_){}
const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const NOVELTY=/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/i;
const pickVoice=(vs,lang)=>{const p=lang.slice(0,2).toLowerCase();let best=null,bs=-1;for(const v of vs){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(p))continue;let s=0;if(l===lang.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(NOVELTY.test(v.name))s-=10;if(s>bs){bs=s;best=v}}return bs>-5?best:null};
let VOL=1;try{const s=localStorage.getItem('kq-vol');if(s!==null)VOL=Math.min(1,Math.max(0,+s))}catch(_){}
const setVol=v=>{VOL=v;try{localStorage.setItem('kq-vol',String(v))}catch(_){};document.querySelectorAll('.q-vol input').forEach(r=>{r.value=v});document.querySelectorAll('.q-vol output').forEach(o=>{o.textContent=Math.round(v*100)})};
const volUI=()=>`<label class="q-vol"><span aria-hidden="true">🔈</span><input type="range" min="0" max="1" step="0.05" value="${VOL}" aria-label="音量"><span aria-hidden="true">🔊</span><output>${Math.round(VOL*100)}</output></label>`;
const bindVol=root=>root.querySelectorAll('.q-vol input').forEach(r=>{r.oninput=()=>setVol(+r.value);r.onchange=()=>say(D.words[0].w)});
const S=window.speechSynthesis;const say=t=>{if(!S)return;S.cancel();const u=new SpeechSynthesisUtterance(K.bare(t));u.lang=D.tts;const v=pickVoice(S.getVoices(),D.tts);if(v)u.voice=v;u.rate=.9;u.volume=VOL;S.speak(u)};
const hasVoice=()=>{const vs=S?S.getVoices():[];return !vs.length||vs.some(v=>v.lang.replace('_','-').toLowerCase().startsWith(D.tts.slice(0,2)))};
const voiceNote=()=>{if(!S||hasVoice()||document.querySelector('.q-voice'))return;const iOS=/iP(hone|ad|od)/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
app.insertAdjacentHTML('beforebegin',`<p class="q-voice">この端末には${esc(D.name)}の読み上げの声が入っていないため、音声が出ません。${iOS?'iPhone・iPad は「設定」→「アクセシビリティ」→「読み上げコンテンツ」→「声」から'+esc(D.name)+'の声を追加すると聞けるようになります。':'端末やブラウザの設定で'+esc(D.name)+'の音声(読み上げ)を追加するか、Chrome などほかのブラウザでお試しください。'}</p>`)};
if(S){voiceNote();S.addEventListener&&S.addEventListener('voiceschanged',voiceNote)}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const CJK=/^(ko|zh)$/.test(D.lang),ex_=x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const re_=w=>w.f?new RegExp(CJK?ex_(w.f):'(?<!\\p{L})'+ex_(w.f)+'(?!\\p{L})','giu'):new RegExp('(?<!\\p{L})'+ex_(w.w)+'\\p{L}*','giu');
const hl=w=>esc(w.e).replace(re_(w),m=>`<b class="qz-hl">${m}</b>`);
const ic={ok:'<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
hint:'<svg viewBox="0 0 24 24"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1 2V16h5.2v-.2c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
vol:'<svg viewBox="0 0 24 24"><path d="M4 8h4M4 16h4M12 8h8M12 16h8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="10" cy="8" r="2.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="10" cy="16" r="2.2" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
spk:'<svg viewBox="0 0 24 24"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'};
/* 絵の先読みは、いま出ている問題と次の2問のぶんだけ(全単語を一度に読むとサーバーの制限にかかる) */
const pre=new Set(),preload=u=>{if(!u||pre.has(u))return;pre.add(u);const im=new Image();im.src=u};
const optsOf=c=>{if(c.opts)return c.opts;const w=c.w,k=c.k;
const ok_=x=>x.id!==w.id&&x.w.toLowerCase()!==w.w.toLowerCase()&&x.m!==w.m&&(k==='txt'||k==='ear'||x.xi);const same=W.filter(x=>x.p===w.p&&ok_(x));const near=same.filter(x=>Math.abs(x.l-w.l)<=1),pool=near.length>=12?near:same.length>=3?same:W.filter(ok_);
return c.opts=shuf([w,...shuf(pool).slice(0,3)])};
const warm=c=>{if(!c)return;preload(c.w.xi);if(c.k==='pic'||c.k==='ex')optsOf(c).forEach(o=>preload(o.xi))};
const ROUNDS=['pic','txt','ex'],SET=10;
function home(){const n=learned(),dw=dueW(),pl=K.plan(D.lang,8),sk=K.streak(),inP=WB.filter(w=>!isDone(w)&&seen.has(w.id)).length;
const nextDay=pl.findIndex((x,i)=>i&&x);
app.innerHTML=`<div class="q-card q-home">
${BOOKS.length?`<button type="button" class="q-book" id="bk" style="--bc:${book?book.c:'#5A6178'}"><span class="q-book-l">単語帳</span><b>${esc(book?book.t:'すべての単語')}</b>${book&&book.s?`<small>${esc(book.s)}</small>`:''}<span class="q-book-c">変更 ›</span></button>`:''}
<p class="q-stat">習得済み <b>${n}</b> / ${WB.length.toLocaleString()}語${inP?`<span class="q-inp">練習中 ${inP}語</span>`:''}<span class="q-bar"><i class="p" style="width:${WB.length?(n+inP)/WB.length*100:0}%"></i><i style="width:${WB.length?n/WB.length*100:0}%"></i></span></p>
${dw.length?`<button class="q-go q-rv" type="button" id="rv"><span>きょうの復習</span><b>${dw.length}<small>語</small></b><small>${dw.length>20?'古いものから20語ずつ出します':'覚えたか、1語1問で確かめます'}</small></button>`:''}
<button class="q-go${dw.length?' q-go2':''}" type="button" id="go">${n||inP?'新しい単語を覚える':'はじめる'}<small>1回10語・約30問</small></button>
${book&&n===WB.length?`<p class="q-next">この単語帳は、ぜんぶ習得済みです。<button type="button" class="q-sub" id="nb">次の単語帳を選ぶ</button></p>`:''}
${n&&!dw.length?`<p class="q-next">きょうの復習は終わっています。${nextDay>0?`次は${nextDay===1?'あした':nextDay+'日後'}に${pl[nextDay]}語。`:''}</p>`:''}
${sk.today?`<p class="q-next">きょうは${sk.today}問${sk.n>1?`・${sk.n}日連続`:''} <a href="/note/">学習ノート →</a></p>`:''}
<details class="q-help"${n||inP?'':' open'}><summary>進み方</summary><ul><li>1つの単語が「絵で選ぶ」「意味を選ぶ」「例文に合う絵を選ぶ」の3つの形で出ます。まちがえた問題は、少しあとにもう一度出ます。はじめて見る単語は、まず勘で答えてかまいません(まちがいに数えません)。</li><li>まちがえずにできた単語は、次の日以降にもう一度出て、それもできると習得済みになります。</li><li>習得済みの単語は 3日後 → 1週間後 → 16日後 → 1か月後…と、忘れかけたころに復習で出ます。(<a href="/posts/study-spacing/">なぜ間をあけるの？</a>)</li><li>「すべての単語」では、やさしい単語から順に出ます。</li></ul></details>
<p class="q-lbl">読み上げの音量</p>${volUI()}
${window.kqSync?kqSync.panel():''}
${n?'<button class="q-reset" type="button" id="rs">記録を消す</button>':''}</div>`;
const bk=$('#bk'),nb=$('#nb');if(bk)bk.onclick=books;if(nb)nb.onclick=books;bindVol(app);bindSync();
const unlock=()=>{if(S){const u=new SpeechSynthesisUtterance(' ');u.lang=D.tts;u.volume=0;S.speak(u)}};
$('#go').onclick=()=>{unlock();pickSet()};const rv=$('#rv');if(rv)rv.onclick=()=>{unlock();review()};
const r=$('#rs');if(r)r.onclick=()=>{if(r.dataset.ok){mem={};save(mem);K.put('ks-'+D.lang,{});home();renderList()}else{r.dataset.ok=1;r.textContent='もう一度押すと消えます'}}}
function books(){const cur=book?book.id:'';const row=(b,g)=>{const ws=b?b.ids.map(i=>W[i]).filter(Boolean):W,d=ws.filter(isDone).length,on=cur===(b?b.id:''),k=b?b.k:'全';
 return `<button type="button" class="bk2-r${on?' on':''}" style="--bc:${g?g.c:'#4A5468'}" data-b="${b?esc(b.id):''}" aria-pressed="${on}"><span class="bk2-k${k.length>3?' sm':''}">${esc(k)}</span><span class="bk2-m"><span class="bk2-t">${esc(b?b.t:'すべての単語')}${on?'<em>学習中</em>':''}</span>${b&&b.s?`<span class="bk2-s">${esc(b.s)}</span>`:''}<span class="bk2-bar"><i style="width:${ws.length?d/ws.length*100:0}%"></i></span></span><span class="bk2-c"><b>${d}</b>/${ws.length}語</span></button>`};
app.innerHTML=`<div class="bk2"><div class="bk-top"><button type="button" class="qz-back">‹ 戻る</button><p>単語帳を選ぶ</p></div>
<div class="bk2-list">${row(null,null)}</div>
${BOOKS.map(g=>`<section class="bk2-sec" style="--bc:${g.c}"><h3 class="bk2-h">${esc(g.g)}<small>${g.b.length}冊</small></h3><div class="bk2-list">${g.b.map(b=>row(b,g)).join('')}</div></section>`).join('')}
<p class="small bk-note">試験別の単語帳は、CEFR(A1〜C1)をもとにした難しさの目安で分けたもので、各試験の公式の単語リストではありません。be動詞・代名詞・前置詞のような絵にしにくい語は入っていません。<a href="/apps/phrases-${D.lang}/#kihon">骨組みのことば</a>にまとめてあります。同じ単語が別の単語帳に入っていることもあります。習得済みの記録は単語帳どうしで共通です。</p></div>`;
app.querySelector('.qz-back').onclick=home;
app.querySelectorAll('.bk2-r').forEach(c=>c.onclick=()=>{setBook(c.dataset.b?findB(c.dataset.b):null);renderList();home();scrollTo({top:app.getBoundingClientRect().top+scrollY-80})});
scrollTo({top:app.getBoundingClientRect().top+scrollY-80})}
/* 次の10語: ①前にできた・まちがえた練習中の語(きょう以降に出す予定のもの) ②まだ見ていない語(やさしい順) ③足りなければ残りの練習中・習得済み
   復習日の来た習得済みの語があれば、2語まで混ぜる */
function pickSet(){const ks=K.get('ks-'+D.lang,{}),t=K.day(),und=WB.filter(w=>!isDone(w));
 const prac=und.filter(w=>seen.has(w.id)),ready=shuf(prac.filter(w=>!ks[w.id]||ks[w.id][1]<=t)).sort((a,b)=>(mem[b.id]||0)-(mem[a.id]||0)),wait=prac.filter(w=>!ready.includes(w));
 const unseen=und.filter(w=>!seen.has(w.id)),lv=book&&book.id!=='x-first'?unseen:unseen.slice().sort((a,b)=>a.l-b.l),news=shuf(lv.slice(0,30));
 const dw=dueW(),rev=dw.slice(0,und.length<SET?SET-und.length:2),room=SET-rev.length;
 let set=ready.slice(0,news.length?Math.max(5,room-news.length):room);set=[...set,...news.slice(0,room-set.length)];
 if(set.length<room)set=[...set,...ready.filter(w=>!set.includes(w)),...shuf(wait)].slice(0,room);
 if(set.length+rev.length<SET){const more=shuf(WB.filter(w=>isDone(w)&&!rev.includes(w)));rev.push(...more.slice(0,SET-set.length-rev.length))}
 start(shuf(set),rev)}
function review(){const dw=dueW();if(!dw.length)return home();start([],dw.slice(0,20))}
/* 出題の画面が見える位置まで動かす */
const top_=()=>{const y=app.getBoundingClientRect().top;if(y<0||y>120)scrollTo({top:y+scrollY-(innerWidth<760?66:80),behavior:'instant'})};
/* おまかせで選ばれた単語帳は、始めたときに決まりにする */
const fix=()=>{try{if(book&&!localStorage.getItem(BK))localStorage.setItem(BK,book.id)}catch(_){}};
function start(words,rev=[]){fix();let qs=[];ROUNDS.forEach(k=>words.forEach(w=>qs.push({w,k:(k!=='txt'&&!w.xi)?'txt':k})));
rev.forEach(w=>{const ks=w.xi?ROUNDS:['txt'];qs.push({w,k:ks[Math.random()*ks.length|0],rev:1})});
for(let t=0;t<50;t++){qs=shuf(qs);if(qs.every((x,j)=>!j||qs[j-1].w!==x.w))break}
/* 例文の問題は、その単語の絵・意味の問題のあとに出す */
words.forEach(w=>{const at=[];qs.forEach((x,j)=>{if(x.w===w&&!x.rev)at.push(j)});const e=at.find(j=>qs[j].k==='ex'),l=at[at.length-1];if(e!==undefined&&e!==l){const k=qs[e].k;qs[e].k=qs[l].k;qs[l].k=k}});
st={words,rev,base:Object.fromEntries(words.map(w=>[w.id,mem[w.id]||0])),ans:{},ups:{},qs,i:0,ok:0,miss:{},revBack:[],done:false,prev:null};q();top_()}
function q(){const cur=st.qs[st.i],w=cur.w,k=cur.k;st.k=k;st.hint=0;
const opts=optsOf(cur);
const pv=st.prev?`<div class="qz-prev ${st.prev.ok?'g':'b'}"><span class="qz-mk">${st.prev.ok?'○':'×'}</span><span><b lang="${D.tts}">${esc(st.prev.w.w)}</b><small>(${D.ps[st.prev.w.p]}) ${esc(st.prev.w.m)}</small></span></div>`:'<div class="qz-prev"></div>';
const prompt=k==='ex'?`<p class="qz-sent" lang="${D.tts}">${hl(w)}</p>`
 :k==='ear'?`<button class="qz-ear" type="button" aria-label="もう一度聞く">${ic.spk}</button>`
 :`<p class="qz-word" lang="${D.tts}">${esc(w.w)}</p>${w.ipa?`<p class="qz-ipa">${esc(w.ipa)}</p>`:''}`;
const ob=o=>k==='ex'?`<button type="button" class="qz-o pic" data-w="${esc(o.id)}"><img src="${o.xi}" alt="" width="400" height="300"></button>`
 :k==='pic'?`<button type="button" class="qz-o pic" data-w="${esc(o.id)}"><img src="${o.xi}" alt="" width="400" height="300"><span class="qz-cap">${esc(o.m)}</span></button>`
 :`<button type="button" class="qz-o txt" data-w="${esc(o.id)}">${esc(o.m)}</button>`;
app.innerHTML=`<div class="qz">
<div class="qz-top"><button type="button" class="qz-back">‹ 戻る</button>${pv}</div>
<div class="qz-prog"><i style="width:${st.i/st.qs.length*100}%"></i></div><p class="qz-cnt">${st.i+1} / ${st.qs.length}</p>
<div class="qz-stage"><div class="qz-card">${cur.rev?'<span class="qz-rev">復習</span>':''}${prompt}<p class="qz-hint" hidden></p></div>
<div class="qz-opts ${k==='ex'||k==='pic'?'grid':'list'}">${opts.map(ob).join('')}</div>
<div class="qz-fb" role="dialog" aria-live="polite"></div></div>
<div class="qz-bar"><button type="button" class="qz-b" data-a="know" aria-label="もう覚えた">${ic.ok}<small>覚えた</small></button><button type="button" class="qz-b" data-a="hint" aria-label="ヒント">${ic.hint}<small>ヒント</small></button><button type="button" class="qz-b" data-a="spk" aria-label="音声">${ic.spk}<small>音声</small></button><button type="button" class="qz-b" data-a="vol" aria-label="音量">${ic.vol}<small>音量</small></button></div><div class="qz-volbox" hidden>${volUI()}</div></div>`;
warm(cur);warm(st.qs[st.i+1]);warm(st.qs[st.i+2]);
setTimeout(()=>say(k==='ex'?w.e:w.w),200);
app.querySelector('.qz-back').onclick=()=>{keep();st={};renderList();home();top_()};bindVol(app);const ear=app.querySelector('.qz-ear');if(ear)ear.onclick=()=>say(w.w);
app.querySelectorAll('.qz-b').forEach(b=>b.onclick=()=>{const a=b.dataset.a;
 if(a==='spk')say(k==='ex'?w.e:w.w);
 if(a==='vol'){const vb=app.querySelector('.qz-volbox');vb.hidden=!vb.hidden;b.classList.toggle('on',!vb.hidden)}
 if(a==='hint'){const h=app.querySelector('.qz-hint');st.hint++;h.hidden=false;h.innerHTML=k==='ex'?esc(w.t||''):w.e?`<span lang="${D.tts}">${esc(w.e)}</span><br>${esc(w.t)}`:`${esc(D.pos[w.p])}・${esc(w.w[0])}…`}
 if(a==='know'&&!st.done){setMem(w,2);renderList();st.qs=st.qs.filter((x,j)=>j<=st.i||x.w!==w);answer(w,true,null,true)}});
app.querySelectorAll('.qz-o').forEach(b=>b.onclick=()=>{if(st.done)return;answer(w,b.dataset.w===w.id,b)});st.done=false}
/* まちがえた問題を、少しあとに入れる。同じ単語の問題とは、あいだを2問以上あける */
const again=w=>{let p=Math.min(st.i+4,st.qs.length);const near=p=>[p-2,p-1,p,p+1].some(j=>j>=0&&st.qs[j]&&st.qs[j].w===w);let q=p;while(q<st.qs.length&&near(q))q++;st.qs.splice(near(q)?p:q,0,{w,k:st.qs[st.i].k})};
function answer(w,good,btn,skip){st.done=true;app.querySelectorAll('.qz-o').forEach(x=>{x.disabled=true;if(x.dataset.w===w.id)x.classList.add('ok')});
if(btn&&!good)btn.classList.add('ng');
if(!skip)K.log(D.lang,st.qs[st.i].rev?3:0);if(!skip&&st.qs[st.i].rev)K.log(D.lang,0);
if(good&&st.qs[st.i].rev&&!st.miss[w.id]&&isDone(w)&&!st.ups[w.id])st.ups[w.id]=K.up(D.lang,w.id);
const first=!skip&&!seen.has(w.id);/* はじめて見た単語の1問目は、まちがいに数えない */
if(good)st.ok++;else if(first){if(st.qs.filter((x,j)=>j>st.i&&x.w===w).length<3)again(w)}else{st.miss[w.id]=(st.miss[w.id]||0)+1;if(st.qs[st.i].rev&&isDone(w)){setMem(w,0);K.set(D.lang,w.id,-1);st.revBack.push(w)}if(st.miss[w.id]<=2)again(w)}
st.prev={w,ok:good};st.ans[w.id]=1;seen.add(w.id);saveSeen();
const nx=()=>{st.i++;st.i<st.qs.length?q():done()};
if(good&&!first){say(w.w);app.querySelector('.qz-card').insertAdjacentHTML('beforeend','<span class="qz-maru">○</span>');setTimeout(nx,skip?250:850);return}
if(good)app.querySelector('.qz-card').insertAdjacentHTML('beforeend','<span class="qz-maru">○</span>');
say(w.w);const fb=app.querySelector('.qz-fb');fb.innerHTML=`${first?'<p class="qz-new">はじめての単語</p>':''}<div class="qz-ans${good?' ok':''}">${w.xi?`<img src="${w.xi}" alt="" width="400" height="300">`:''}<div><p class="qz-aw"><b lang="${D.tts}">${esc(w.w)}</b> ${w.ipa?`<span>${esc(w.ipa)}</span>`:''}</p><p class="qz-am">(${D.ps[w.p]}) ${esc(w.m)}</p>${w.e?`<p class="qz-ae" lang="${D.tts}">${hl(w)}</p><p class="qz-at">${esc(w.t)}</p>`:''}</div></div><button type="button" class="q-go">次へ →</button>`;
const go=fb.querySelector('.q-go');go.onclick=nx;try{go.focus({preventScroll:true})}catch(_){}}
/* 答えたぶんを記録する。何度呼んでも同じ結果になるように、始めたときの段階(st.base)から数える。
   全部の形に答えた語は1段階上がり、途中の語・まちがえた語は「練習中」のまま、次の10語でまた出る */
function keep(all){if(!st.words||st.kept)return;const newly=[],left=new Set(all?[]:st.qs.slice(st.i+(st.done?1:0)).map(x=>x.w.id));
st.words.forEach(w=>{const id=w.id;if(!st.ans[id]||(isDone(w)&&!st.miss[id]))return;if(st.miss[id])mem[id]=0;else if(left.has(id)){mem[id]=st.base[id]}else{mem[id]=st.base[id]+1;if(mem[id]>=2)newly.push(id)}});save(mem);
st.words.forEach(w=>{const id=w.id;if(!st.ans[id])return;if(st.miss[id]||(left.has(id)&&(mem[id]||0)<2))K.set(D.lang,id,-1);else if(mem[id]===1)K.set(D.lang,id,0)});K.fresh(D.lang,newly);K.ensure(D.lang);if(all)st.kept=true}
addEventListener('pagehide',()=>keep());document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')keep()});
function done(){
keep(true);renderList();
if(!st.words.length)return revDone();
const perfect=st.words.filter(w=>!st.miss[w.id]).length,n=st.words.length;
const msg=perfect===n?'パーフェクト！':perfect>=8?'よくできました！':perfect>=5?'あと少し！':'くり返すほど、覚えられます。';
app.innerHTML=`<div class="q-card q-res"><p class="q-score"><b>${perfect}</b> / ${n}語</p><p class="q-msg">${msg}</p><p class="small">まちがえずに答えられた単語の数です(全${st.qs.length}問。はじめて見た単語の1問目は数えません)。</p>
<ul class="q-miss">${st.words.map(w=>`<li class="${st.miss[w.id]?'b':'g'}"><span class="q-mk">${st.miss[w.id]?'×':'○'}</span>${w.xi?`<img src="${w.xi}" alt="" width="64" height="48">`:''}<div class="q-mw"><p><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="読み上げる">▶</button><b lang="${D.tts}">${esc(w.w)}</b><span>${esc(w.m)}</span></p>${w.e?`<p class="q-mx" lang="${D.tts}">${esc(w.e)}</p>`:''}</div></li>`).join('')}</ul>
${st.rev.length?`<p class="q-lbl">復習した習得済みの単語</p><ul class="q-miss">${st.rev.map(w=>`<li class="${st.miss[w.id]?'b':'g'}"><span class="q-mk">${st.miss[w.id]?'×':'○'}</span><div class="q-mw"><p><b lang="${D.tts}">${esc(w.w)}</b><span>${esc(w.m)}</span></p><p class="q-mx">${st.miss[w.id]?'まちがえたので練習中に戻しました':'習得済みのままです'}</p></div></li>`).join('')}</ul>`:''}${Object.keys(st.miss).length?'<button class="q-go" type="button" id="again">まちがえた単語をもう一度</button>':''}<button class="q-go" type="button" id="next">次の10語へ</button>
<button class="q-sub" type="button" id="back">最初の画面へ</button><p class="small">一度もまちがえなかった単語は、あした以降にもう一度出ます。それもできると「習得済み」になり、あとは間をあけて復習で出ます(✓「覚えた」を押した単語はすぐに習得済み)。記録はこの端末のブラウザにだけ保存されます。</p></div>`;
const a=$('#again');if(a)a.onclick=()=>start([...st.words,...st.rev].filter(w=>st.miss[w.id]));$('#next').onclick=pickSet;$('#back').onclick=()=>{home();top_()};top_()}
/* 復習だけの回の結果 */
function revDone(){const n=st.rev.length,ok=st.rev.filter(w=>!st.miss[w.id]).length,left=dueW().length,when=d=>d>=30?Math.round(d/30)+'か月後':d+'日後';
app.innerHTML=`<div class="q-card q-res"><p class="q-score"><b>${ok}</b> / ${n}語</p><p class="q-msg">${ok===n?'全部おぼえていました！':'復習できました。'}</p>
<ul class="q-miss">${st.rev.map(w=>`<li class="${st.miss[w.id]?'b':'g'}"><span class="q-mk">${st.miss[w.id]?'×':'○'}</span>${w.xi?`<img src="${w.xi}" alt="" width="64" height="48">`:''}<div class="q-mw"><p><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="読み上げる">▶</button><b lang="${D.tts}">${esc(w.w)}</b><span>${esc(w.m)}</span></p><p class="q-mx">${st.miss[w.id]?'練習中に戻しました。次の10語でまた出ます':`次は${when(st.ups[w.id]||3)}`}</p></div></li>`).join('')}</ul>
${left?`<button class="q-go" type="button" id="rv">つづけて復習する<small>のこり${left}語</small></button>`:''}<button class="q-go${left?' q-go2':''}" type="button" id="next">新しい10語へ</button><button class="q-sub" type="button" id="back">最初の画面へ</button></div>`;
const rv=$('#rv');if(rv)rv.onclick=review;$('#next').onclick=pickSet;$('#back').onclick=()=>{home();top_()};top_()}
/* 単語の一覧: 検索・しぼりこみ。60語ずつ出す */
const LS_={t:'all',q:'',n:60};
const norm=t=>t.toLocaleLowerCase().normalize('NFD').replace(/[\u0300-\u036f\u064b-\u0652]/g,'').normalize('NFC');
function renderList(){const box=document.getElementById('qlist');if(!box)return;
if(!box.querySelector('.ql-s')){box.innerHTML=`<h2 class="ql-h">単語をさがす</h2><div class="ql-s"><input type="search" id="qls" placeholder="${D.lang==='en'?'英語・日本語':esc(D.name)+'・日本語・英語'}でさがす" autocomplete="off" autocapitalize="off" aria-label="単語をさがす"></div><div class="ql-tabs"></div><p class="ql-c" aria-live="polite"></p><ul class="ql"></ul><button type="button" class="ql-more">もっと見る</button>`;
 const inp=box.querySelector('#qls');inp.oninput=()=>{LS_.q=inp.value.trim();LS_.n=60;renderList()};
 box.querySelector('.ql-more').onclick=()=>{LS_.n+=60;renderList()};
 const ul=box.querySelector('.ql');
 ul.onclick=e=>{const li=e.target.closest('li[data-w]');if(!li)return;const w=W.find(x=>x.id===li.dataset.w);const mv=e.target.closest('.ql-mv');
  if(mv){setMem(w,isDone(w)?0:2);renderList();if(document.querySelector('.q-home'))home();return}if(e.target.closest('.say'))return;wcard(LS_.list,LS_.list.indexOf(w))};
 ul.onkeydown=e=>{const li=e.target;if(li.matches('li[data-w]')&&(e.key==='Enter'||e.key===' ')){e.preventDefault();li.click()}}}
const row=w=>`<li data-w="${esc(w.id)}" tabindex="0" role="button" aria-label="${esc(w.w)} のカードを開く"><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="読み上げる">▶</button>${w.xi?`<img src="${w.xi}" alt="" width="64" height="48" loading="lazy">`:''}<div class="ql-w"><p><b lang="${D.tts}">${esc(w.w)}</b>${w.ipa?`<span class="ql-ipa">${esc(w.ipa)}</span>`:''}<span class="ql-m">(${D.ps[w.p]}) ${esc(w.m)}</span></p></div><button type="button" class="ql-mv" data-w="${esc(w.id)}">${isDone(w)?'未習得に戻す':'習得済みにする'}</button></li>`;
const st_={all:()=>true,prac:w=>!isDone(w)&&seen.has(w.id),done:isDone},q=norm(LS_.q);
/* 検索しているあいだは単語帳をこえて全部の語からさがす */
const base=q?W.filter(w=>norm(w.w).includes(q)||w.m.includes(LS_.q)||norm(w.id).includes(q)):WB;
if(q)base.sort((a,b)=>rank(a,q)-rank(b,q));
const TB=[['all',q?'見つかった語':'すべて'],['prac','練習中'],['done','習得済み']];
box.querySelector('.ql-tabs').innerHTML=TB.map(([k,t])=>`<button type="button" data-t="${k}" class="${LS_.t===k?'on':''}" aria-pressed="${LS_.t===k}">${t} <b>${base.filter(st_[k]).length.toLocaleString()}</b></button>`).join('');
box.querySelectorAll('.ql-tabs button').forEach(b=>b.onclick=()=>{LS_.t=b.dataset.t;LS_.n=60;renderList()});
const list=LS_.list=base.filter(st_[LS_.t]);
box.querySelector('.ql-c').textContent=q?`「${LS_.q}」 ${list.length}語`:book?`単語帳「${book.t}」の語`:'';
box.querySelector('.ql').innerHTML=list.slice(0,LS_.n).map(row).join('')||`<li class="ql-empty">${q?'見つかりませんでした。漢字やひらがなを変えるか、英語でさがしてみてください。':LS_.t==='done'?'まだありません。クイズで覚えるか、「習得済みにする」を押すとここに入ります。':'まだありません。クイズで出た単語がここに入ります。'}</li>`;
box.querySelector('.ql-more').hidden=list.length<=LS_.n}
const rank=(w,q)=>{const a=norm(w.w).replace(/^(the|el|la|los|las|le|les|l'|der|die|das|il|lo|i|gli|o|a|os|as) ?/,''),m=w.m.split('・');return a===q||w.id===q||m.includes(LS_.q)?0:a.startsWith(q)||w.id.startsWith(q)||w.m.startsWith(LS_.q)?1:2};
/* 単語カード(一覧からタップで開く) */
let wcEl=null,wcBack=null;
function wcClose(){if(!wcEl)return;wcEl.remove();wcEl=null;document.body.classList.remove('wc-open');document.removeEventListener('keydown',wcKey);if(wcBack)try{wcBack.focus({preventScroll:true})}catch(_){}}
function wcKey(e){if(!wcEl)return;if(e.key==='Escape')wcClose();else if(e.key==='ArrowRight')wcEl.querySelector('.wc-nx')?.click();else if(e.key==='ArrowLeft')wcEl.querySelector('.wc-pv')?.click()}
function wcard(list,i){if(i<0||!list[i])return;const w=list[i];if(!wcEl){wcBack=document.activeElement;wcEl=document.createElement('div');wcEl.className='wc';wcEl.setAttribute('role','dialog');wcEl.setAttribute('aria-modal','true');document.body.appendChild(wcEl);document.body.classList.add('wc-open');document.addEventListener('keydown',wcKey)}
wcEl.innerHTML=`<div class="wc-bg"></div><div class="wc-card"><button type="button" class="wc-x" aria-label="閉じる">×</button>
${w.xi?`<img class="wc-img" src="${w.xi}" alt="">`:''}
<div class="wc-body"><p class="wc-w"><b lang="${D.tts}">${esc(w.w)}</b><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="単語を読み上げる">▶</button></p>
${w.ipa?`<p class="wc-ipa">${esc(w.ipa)}</p>`:''}<p class="wc-m"><span>${D.ps[w.p]}</span>${esc(w.m)}</p>
${w.e?`<div class="wc-ex"><p lang="${D.tts}"><span>${hl(w)}</span><button class="say sm" type="button" data-say="${esc(w.e)}" data-lang="${D.tts}" aria-label="例文を読み上げる">▶</button></p><p class="wc-t">${esc(w.t)}</p></div>`:''}
<p class="wc-o"><a class="wc-ot">ほかの言語ではどう言う？ →</a></p>
<button type="button" class="wc-mv">${isDone(w)?'未習得に戻す':'✓ 習得済みにする'}</button></div>
<div class="wc-nav"><button type="button" class="wc-pv" ${i?'':'disabled'} aria-label="前の単語">‹</button><span>${i+1} / ${list.length}</span><button type="button" class="wc-nx" ${i<list.length-1?'':'disabled'} aria-label="次の単語">›</button></div></div>`;
wcEl.querySelector('.wc-bg').onclick=wcClose;wcEl.querySelector('.wc-x').onclick=wcClose;
{const cx=wcEl.querySelector('.wc-ot');if(cx)cx.href='/apps/kurabe/#'+encodeURIComponent(w.id)}
wcEl.querySelector('.wc-pv').onclick=()=>wcard(list,i-1);wcEl.querySelector('.wc-nx').onclick=()=>wcard(list,i+1);
wcEl.querySelector('.wc-mv').onclick=()=>{setMem(w,isDone(w)?0:2);const b=wcEl.querySelector('.wc-mv');b.textContent=isDone(w)?'未習得に戻す':'✓ 習得済みにする';b.classList.toggle('on',isDone(w));renderList();if(document.querySelector('.q-home'))home()};
let sx=null;const c=wcEl.querySelector('.wc-card');c.ontouchstart=e=>{sx=e.touches[0].clientX};c.ontouchend=e=>{if(sx===null)return;const dx=e.changedTouches[0].clientX-sx;sx=null;if(Math.abs(dx)>60)wcard(list,dx<0?i+1:i-1)};
try{wcEl.querySelector('.wc-x').focus({preventScroll:true})}catch(_){};say(w.w)}
renderList();
/* 引き継ぎ(端末間の同期): 中身は kqSync(四択クイズとフラッシュカードの記録をまとめる) */
const IDS=W.map(w=>w.id);
const bindSync=()=>{if(window.kqSync)kqSync.bind(IDS,syncAsk)};
function syncAsk(d){kqSync.ask(app,d,()=>{mem=load();seen=new Set();try{seen=new Set(JSON.parse(localStorage.getItem(SK)||'[]'))}catch(_){}Object.keys(mem).forEach(id=>seen.add(id));
 try{const sv=localStorage.getItem('kq-vol');if(sv!==null)VOL=Math.min(1,Math.max(0,+sv))}catch(_){}renderList();home()},()=>home())}
const chk=async()=>{const d=window.kqSync?await kqSync.fromHash(IDS):null;if(d){syncAsk(d);return true}return false};
window.addEventListener('hashchange',()=>{chk().then(ok=>{if(ok)scrollTo({top:app.getBoundingClientRect().top+scrollY-80})})});
chk().then(ok=>{if(ok)return;home();if(/[?&]review=1/.test(location.search)&&dueW().length){history.replaceState(null,'',location.pathname);review()}})})();
