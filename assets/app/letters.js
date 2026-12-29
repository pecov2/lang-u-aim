/* 文字と音の表: タップで音と例、練習クイズ、組み立て・名前を書く道具。記録は ka-<言語> {文字: 正解した回数(最大3)} */
(()=>{const D=JSON.parse(document.getElementById('ltd').textContent),LG=D.lang,KEY='ka-'+LG;
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const all=[];D.secs.forEach(s=>s.items.forEach(it=>all.push(Object.assign(it,{sec:s.id,key:s.id+':'+it.g}))));
let mem=K.get(KEY,{});const ok_=it=>(mem[it.key]||0)>=2;
const S=window.speechSynthesis;const NOV=/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/i;
const pick=()=>{let b=null,bs=-1;if(S)for(const v of S.getVoices()){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(D.tts.slice(0,2)))continue;let s=0;if(l===D.tts.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(NOV.test(v.name))s-=10;if(s>bs){bs=s;b=v}}return b};
const hasVoice=()=>!!(S&&(pick()||!S.getVoices().length));
const say=(t,r)=>{if(!S||!t)return;S.cancel();const u=new SpeechSynthesisUtterance(t);u.lang=D.tts;const v=pick();if(v)u.voice=v;u.rate=r||.8;const vol=K.get('kq-vol',1);u.volume=+vol;S.speak(u)};
const sound=it=>it.s||(it.x[0]&&it.x[0][1])||'';
const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const btns=$$('.lt');const paint=()=>{btns.forEach(b=>b.classList.toggle('ok',ok_(all[+b.dataset.i])));D.secs.forEach(s=>{const n=all.filter(i=>i.sec===s.id&&ok_(i)).length,q=$(`.lt-q[data-s="${s.id}"]`);if(q)q.innerHTML=`この${s.items.length}つで練習${n?`<small>${n}/${s.items.length}</small>`:''}`})};
/* 1文字の説明 */
let dl=null,back=null;const close=()=>{if(!dl)return;dl.remove();dl=null;document.body.classList.remove('wc-open');document.removeEventListener('keydown',keys);if(back)back.focus({preventScroll:true})};
const keys=e=>{if(e.key==='Escape')close();else if(e.key==='ArrowRight')show(cur+1);else if(e.key==='ArrowLeft')show(cur-1)};let cur=0;
function show(i){if(i<0||i>=all.length)return;cur=i;const it=all[i];if(!dl){back=document.activeElement;dl=document.createElement('div');dl.className='wc lt-dl';dl.setAttribute('role','dialog');dl.setAttribute('aria-modal','true');dl.style.setProperty('--c',getComputedStyle($('.lt-app')).getPropertyValue('--c'));document.body.appendChild(dl);document.body.classList.add('wc-open');document.addEventListener('keydown',keys)}
 dl.innerHTML=`<div class="wc-bg"></div><div class="wc-card"><button type="button" class="wc-x" aria-label="閉じる">×</button><div class="lt-big"><b lang="${D.tts}"${LG==='ar'?' dir="auto"':''}>${esc(it.g)}</b>${sound(it)&&it.s?`<button type="button" class="lt-play" aria-label="音を聞く">▶</button>`:''}</div>
<div class="wc-body"><p class="lt-rk"><span>${esc(it.r)}</span><b>${esc(it.k)}</b></p>${it.n?`<p class="lt-n">${esc(it.n)}</p>`:''}${LG==='ar'&&/^[\u0621-\u064a]$/.test(it.g)?arForms(it.g):''}
<ul class="lt-ex">${it.x.map(x=>`<li><img src="/img/words/ex/${K.slug(x[0])}.svg" alt="" width="80" height="60"><button type="button" class="lt-ew" data-t="${esc(x[1])}"><b lang="${D.tts}">${esc(x[1])}</b><small>${esc(x[3])}</small><span>${esc(x[2])}</span></button></li>`).join('')}</ul></div>
<div class="wc-nav"><button type="button" class="p" ${i?'':'disabled'} aria-label="前へ">‹</button><span>${i+1} / ${all.length}</span><button type="button" class="n" ${i<all.length-1?'':'disabled'} aria-label="次へ">›</button></div></div>`;
 $('.wc-bg',dl).onclick=close;$('.wc-x',dl).onclick=close;$('.p',dl).onclick=()=>show(i-1);$('.n',dl).onclick=()=>show(i+1);const p=$('.lt-play',dl);if(p)p.onclick=()=>say(sound(it));$$('.lt-ew',dl).forEach(b=>b.onclick=()=>say(b.dataset.t,.8));
 $('.wc-x',dl).focus({preventScroll:true});say(sound(it))}
btns.forEach(b=>b.onclick=()=>show(+b.dataset.i));
/* アラビア文字: 位置で変わる形 */
const NOJ='اأإآدذرزوؤةىء';const arForms=c=>{const z='\u200d',nj=NOJ.includes(c),no=c==='ء';const f=[['単独',c],['語頭',nj?c:c+z],['語中',no?c:nj?z+c:z+c+z],['語末',no?c:z+c]];return `<div class="lt-fm">${f.map(([t,x])=>`<span><b lang="${D.tts}">${x}</b><small>${t}</small></span>`).join('')}</div>`};
/* 練習クイズ: 音を聞いて文字を選ぶ / 文字を見て読みを選ぶ */
const Q=$('#lq');let st=null;
function home(){const n=all.filter(ok_).length;st=null;Q.innerHTML=`<div class="lt-qh"><div><p class="q-stat">読めるようになった文字 <b>${n}</b> / ${all.length}<span class="q-bar"><i style="width:${n/all.length*100}%"></i></span></p><p class="lt-qd">2回正解した文字に色がつきます。下の表をながめてから始めても、いきなり始めても大丈夫です。</p></div><button type="button" class="q-go" id="lgo">${n?'つづきから練習':'読み方を練習する'}<small>10問</small></button></div>`;$('#lgo').onclick=()=>start()}
/* いまの韓国語でほとんど同じ音になる文字は、選択肢にいっしょに出さない */
const TW=['애에','얘예','왜외웨','ㅐㅔ','ㅒㅖ','ㅙㅚㅞ'],twin=(a,b)=>a.g!==b.g&&TW.some(t=>t.includes(a.g[0])&&t.includes(b.g[0])&&a.g.length===1&&b.g.length===1);
function start(sec){const pool=all.filter(i=>(!sec||i.sec===sec));if(!pool.length)return;let a=shuf(pool.filter(i=>!ok_(i)));if(!sec){a.sort((x,y)=>all.indexOf(x)-all.indexOf(y));a=shuf(a.slice(0,14))}
 if(a.length<10)a=[...a,...shuf(pool.filter(i=>!a.includes(i)))];a=a.slice(0,10);st={qs:a.map(it=>({it})),i:0,ok:0,miss:[],sec};q();Q.scrollIntoView({block:'start',behavior:'smooth'})}
const read=i=>i.r+' '+i.k;
/* 耳では区別しにくい(同じ音の)組: 聞き取り問題で一緒に出さない */
const SAME=({ko:['애에','왜외웨','얘예'],hi:['शष']})[LG]||[],same=(a,b)=>SAME.some(s=>s.includes(a.g[0])&&s.includes(b.g[0]));
function q(){const c=st.qs[st.i],it=c.it;if(!c.k){c.k=it.s&&hasVoice()&&Math.random()<.5&&it.k?'ear':'eye';
  const near=all.filter(x=>x!==it&&x.sec===it.sec&&read(x)!==read(it)&&x.g!==it.g&&!(c.k==='ear'&&(x.s===it.s||same(x,it)))),far=all.filter(x=>x!==it&&x.sec!==it.sec&&read(x)!==read(it)&&x.g!==it.g);
  const o=[it];for(const x of [...shuf(near),...shuf(far)]){if(o.length>3)break;if(!o.some(y=>twin(y,x)||(c.k==='eye'?read(y)===read(x):y.g===x.g)))o.push(x)}c.o=shuf(o)}
 Q.innerHTML=`<div class="lt-qz"><div class="qz-top"><button type="button" class="qz-back">‹ やめる</button><span class="qz-cnt">${st.i+1} / ${st.qs.length}</span></div><div class="qz-prog"><i style="width:${st.i/st.qs.length*100}%"></i></div>
<p class="lt-ask">${c.k==='ear'?'聞こえた音の文字はどれ？':'この'+(/^[-(]/.test(it.g)||it.g.length>2?'つづり':'文字')+'の読み方は？'}</p>
<div class="lt-pr">${c.k==='ear'?'<button type="button" class="qz-ear" aria-label="もう一度聞く">▶</button>':`<b lang="${D.tts}"${LG==='ar'?' dir="auto"':''}>${esc(it.g)}</b>${!it.s&&it.x[0]?`<small lang="${D.tts}">${esc(it.x[0][1])}</small>`:''}`}</div>
<div class="lt-op ${c.k}">${c.o.map((x,j)=>`<button type="button" data-j="${j}">${c.k==='ear'?`<b lang="${D.tts}">${esc(x.g)}</b>`:`<b>${esc(x.k)}</b><small>${esc(x.r)}</small>`}</button>`).join('')}</div><div class="lt-fb" aria-live="polite"></div></div>`;
 $('.qz-back',Q).onclick=home;const e=$('.qz-ear',Q);if(e){e.onclick=()=>say(sound(it));setTimeout(()=>say(sound(it)),150)}
 $$('.lt-op button',Q).forEach(b=>b.onclick=()=>{if(c.done)return;c.done=1;const x=c.o[+b.dataset.j],good=x===it;$$('.lt-op button',Q).forEach((y,j)=>{y.disabled=true;if(c.o[j]===it)y.classList.add('ok')});if(!good)b.classList.add('ng');
  mem[it.key]=good?Math.min(3,(mem[it.key]||0)+1):0;K.put(KEY,mem);K.log(LG,0);paint();if(good)st.ok++;else st.miss.push(it);say(sound(it));
  $('.lt-fb',Q).innerHTML=`<p class="${good?'g':'b'}"><b lang="${D.tts}">${esc(it.g)}</b><span>${esc(it.r)}・${esc(it.k)}${it.n?`<small>${esc(it.n)}</small>`:''}${!good&&c.k==='eye'?'':''}</span></p><button type="button" class="q-go">次へ →</button>`;const g=$('.lt-fb .q-go',Q);const nx=()=>{st.i++;st.i<st.qs.length?q():done()};g.onclick=nx;g.focus({preventScroll:true})})}
function done(){const s=st;Q.innerHTML=`<div class="lt-qz lt-res"><p class="q-score"><b>${s.ok}</b> / ${s.qs.length}</p><p class="q-msg">${s.ok===s.qs.length?'全問正解です！':s.ok>=7?'だいぶ読めるようになりました。':'くり返すうちに、見た目と音がつながります。'}</p>${s.miss.length?`<p class="q-lbl">もう一度見ておきたい文字</p><p class="lt-ms">${s.miss.map(i=>`<button type="button" data-i="${all.indexOf(i)}"><b lang="${D.tts}">${esc(i.g)}</b><small>${esc(i.k)}</small></button>`).join('')}</p>`:''}<button type="button" class="q-go" id="lag">次の10問</button><button type="button" class="q-sub" id="lbk">おわる</button></div>`;
 $$('.lt-ms button',Q).forEach(b=>b.onclick=()=>show(+b.dataset.i));$('#lag').onclick=()=>start(s.sec);$('#lbk').onclick=home}
$$('.lt-q').forEach(b=>b.onclick=()=>start(b.dataset.s));home();paint();
/* ---- 言語ごとの道具 ---- */
const Wd=$('#lw');const seg=(id,t,xs,v)=>`<div class="lb-r"><span>${t}</span><div class="lb-s" data-id="${id}">${xs.map(x=>`<button type="button" data-v="${esc(x[0])}" class="${x[0]===v?'on':''}" lang="${D.tts}">${esc(x[1])}</button>`).join('')}</div></div>`;
const box=(t,d,h)=>`<section class="lb"><h2>${t}</h2><p class="lt-d">${d}</p>${h}</section>`;
function builder(o){const v=o.init;const el=document.createElement('div');Wd.appendChild(el);const draw=()=>{const r=o.make(v);el.innerHTML=box(o.t,o.d,`<div class="lb-g"><button type="button" class="lb-out" aria-label="聞く"><b lang="${D.tts}">${esc(r.g)}</b><small>${esc(r.r)}</small><i>▶</i></button><div>${o.rows.map(([id,t,xs])=>seg(id,t,xs,v[id])).join('')}</div></div>`);
  $('.lb-out',el).onclick=()=>say(r.g);$$('.lb-s button',el).forEach(b=>b.onclick=()=>{const s=$$('.lb-s',el).map(x=>x.scrollLeft);v[b.parentNode.dataset.id]=b.dataset.v;draw();$$('.lb-s',el).forEach((x,i)=>x.scrollLeft=s[i]);say(o.make(v).g)})};draw()}
if(LG==='ko'){const C='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ',CR='g kk n d tt r m b pp s ss  j jj ch k t p h'.split(' '),Vw='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ',VR='a ae ya yae eo e yeo ye o wa wae oe yo u wo we wi yu eu ui i'.split(' '),B={'':[0,''],'ㄱ':[1,'k'],'ㄴ':[4,'n'],'ㄷ':[7,'t'],'ㄹ':[8,'l'],'ㅁ':[16,'m'],'ㅂ':[17,'p'],'ㅇ':[21,'ng']};
 builder({t:'組み立ててみる',d:'子音・母音・パッチムを選ぶと、1文字になります。縦長の母音(ㅏ ㅓ ㅣ)は右、横長の母音(ㅗ ㅜ ㅡ)は下に入ります。',init:{c:'ㅎ',v:'ㅏ',b:'ㄴ'},rows:[['c','子音',[...C].map(x=>[x,x])],['v','母音',[...Vw].map(x=>[x,x])],['b','パッチム',Object.keys(B).map(x=>[x,x||'なし'])]],
 make:v=>({g:String.fromCharCode(0xac00+C.indexOf(v.c)*588+Vw.indexOf(v.v)*28+B[v.b][0]),r:(CR[C.indexOf(v.c)]||'')+VR[Vw.indexOf(v.v)]+B[v.b][1]})})}
if(LG==='hi'){const C=[...'कखगघचछजझटठडढणतथदधनपफबभमयरलवशसह'],CR='k kh g gh ch chh j jh ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v sh s h'.split(' '),M=[['a','','a'],['aa','ा','ā'],['i','ि','i'],['ii','ी','ī'],['u','ु','u'],['uu','ू','ū'],['e','े','e'],['ai','ै','ai'],['o','ो','o'],['au','ौ','au']],N=[['','なし',''],['n','ं','n'],['x','्','']];
 builder({t:'組み立ててみる',d:'子音に母音の記号をつけると、読みが変わります。記号をつけないときは「ア」です。',init:{c:'न',m:'aa'},rows:[['c','子音',C.map(x=>[x,x])],['m','母音',M.map(x=>[x[0],x[1]?'◌'+x[1]:'(なし)'])]],make:v=>{const m=M.find(x=>x[0]===v.m);return {g:v.c+m[1],r:CR[C.indexOf(v.c)]+m[2]}}})}
if(LG==='ar'){const L=[...'بتثجحخدذرزسشصضطظعغفقكلمنهويا'];const W=[['بيت','家','バイト'],['كتاب','本','キターブ'],['باب','ドア','バーブ'],['شمس','太陽','シャムス'],['قمر','月','カマル'],['سمك','魚','サマク']];const el=document.createElement('div');Wd.appendChild(el);let t='كتاب';
 const draw=()=>{const cs=[...t];const f=cs.map((c,i)=>{const p=i>0&&!NOJ.includes(cs[i-1]),n=i<cs.length-1&&!NOJ.includes(c);return `<span><b lang="${D.tts}">${p?'\u200d':''}${c}${n?'\u200d':''}</b><small lang="${D.tts}">${c}</small></span>`}).join('<i>+</i>');
  el.innerHTML=box('つなげて書いてみる','文字を選ぶと、右から左へつながっていきます。上がつながったときの形、下が単独の形です。',`<div class="lb-a"><button type="button" class="lb-out" aria-label="聞く"><b lang="${D.tts}">${t||'…'}</b><i>▶</i></button><div class="lb-f" dir="rtl">${f}</div></div><div class="lb-r"><span>見本</span><div class="lb-s">${W.map(w=>`<button type="button" data-w="${w[0]}">${w[1]}<small> ${w[2]}</small></button>`).join('')}</div></div><div class="lb-r"><span>文字</span><div class="lb-s lb-k" dir="rtl">${L.map(c=>`<button type="button" data-c="${c}" lang="${D.tts}">${c}</button>`).join('')}</div></div><p class="lb-ed"><button type="button" data-x="1">1文字消す</button><button type="button" data-x="0">全部消す</button></p>`);
  $('.lb-out',el).onclick=()=>say(t);$$('[data-w]',el).forEach(b=>b.onclick=()=>{t=b.dataset.w;draw();say(t)});$$('[data-c]',el).forEach(b=>b.onclick=()=>{if([...t].length<9){t+=b.dataset.c;draw()}});$$('[data-x]',el).forEach(b=>b.onclick=()=>{t=b.dataset.x==='1'?[...t].slice(0,-1).join(''):'';draw()})};draw()}
if(LG==='zh'){const T=[['mā','1','M8 14H112','妈'],['má','2','M8 62L112 14','麻'],['mǎ','3','M8 74Q50 112 72 92T112 56','马'],['mà','4','M8 12L112 100','骂']];const el=document.createElement('div');Wd.appendChild(el);
 el.innerHTML=box('4つの声調の動き','線の高さが声の高さです。タップして、線を指でなぞりながらまねしてみましょう。',`<div class="lb-t">${T.map(t=>`<button type="button" data-t="${t[3]}"><svg viewBox="0 0 120 112" aria-hidden="true"><path class="g" d="M0 12H120M0 56H120M0 100H120"/><path class="l" d="${t[2]}"/></svg><b>${t[0]}</b><small>第${t[1]}声 ${t[3]}</small></button>`).join('')}</div>`);
 $$('[data-t]',el).forEach(b=>b.onclick=()=>{b.classList.remove('go');void b.offsetWidth;b.classList.add('go');say(b.dataset.t,.6)})}
/* 名前を書いてみる(カナ → その言語の文字) */
const NM={ko,ru,hi,ar}[LG];if(NM){const el=document.createElement('div');Wd.appendChild(el);const note={ko:'韓国の国立国語院が決めた日本語の書き表し方にそっています。「ー」や「オウ」などのばす音は書かない決まりです。',ru:'ロシアで広く使われている、日本語をキリル文字で書く方式(ポリヴァーノフ式)にそっています。のばす音はふつう書きません。',hi:'音に近い文字に置きかえた一例です。同じ名前でも、書き方がいくつかあることがあります。',ar:'音に近い文字に置きかえた一例です。アラビア語にない「エ・オ・パ」などは、近い文字で書きます。'}[LG];
 el.innerHTML=box('自分の名前を書いてみる','ひらがなかカタカナで入れてください。',`<div class="lb-n"><input type="text" maxlength="24" placeholder="さとう はな" value="" aria-label="名前(かな)"><div class="lb-no"><b lang="${D.tts}" dir="auto"></b><span></span></div></div><p class="small">${note}<br>自己紹介の言い方は<a href="/lang/${LG}/">${esc(D.name)}の道すじ</a>から。</p>`);
 const inp=$('input',el),out=$('.lb-no b',el),sp=$('.lb-no span',el);const run=()=>{const v=inp.value.trim()||inp.placeholder;let r='';try{r=v.split(/[\s　]+/).map(x=>NM(mora(x))).join(' ')}catch(_){}out.textContent=r||'―';out.classList.toggle('ph',!inp.value.trim());sp.innerHTML=r?'<button type="button" class="q-sync-b s">▶ 聞く</button><button type="button" class="q-sync-b c">コピー</button>':'かなで入れてください';
  if(r){$('.s',sp).onclick=()=>say(r);$('.c',sp).onclick=async e=>{try{await navigator.clipboard.writeText(r);e.target.textContent='コピーしました'}catch(_){}}}};inp.oninput=run;run()}
/* かなを拍に分ける: [子音行,母音,拗音?] の配列。のばす音は {l:1} を前の拍につける */
function mora(s){s=s.normalize('NFKC').replace(/[ぁ-ゖ]/g,c=>String.fromCharCode(c.charCodeAt(0)+96));if(!/^[ァ-ヶー]+$/.test(s))throw 0;
 const R={'':'アイウエオ',k:'カキクケコ',s:'サシスセソ',t:'タチツテト',n:'ナニヌネノ',h:'ハヒフヘホ',m:'マミムメモ',y:'ヤ ユ ヨ',r:'ラリルレロ',w:'ワ   ヲ',g:'ガギグゲゴ',z:'ザジズゼゾ',d:'ダヂヅデド',b:'バビブベボ',p:'パピプペポ',v:'  ヴ  '};const o=[];
 for(let i=0;i<s.length;i++){const c=s[i],n=s[i+1];if(c==='ン'){o.push({N:1});continue}if(c==='ッ'){o.push({Q:1});continue}if(c==='ー'){if(o.length)o[o.length-1].l=1;continue}
  let hit=null;for(const k in R){const j=R[k].indexOf(c);if(j>=0&&c!==' '){hit={c:k,v:'aiueo'[j]};if(c==='ヲ')hit.h=1;break}}if(!hit)continue;
  if(n&&'ャュョ'.includes(n)&&hit.v==='i'){hit.y=1;hit.v={ャ:'a',ュ:'u',ョ:'o'}[n];i++}
  if(n&&'ァィゥェォ'.includes(n)){const q={ァ:'a',ィ:'i',ゥ:'u',ェ:'e',ォ:'o'}[n],k=c==='フ'?'f':c==='ヴ'?'v':c==='ウ'?'w':c==='テ'||c==='ト'?'T':c==='デ'||c==='ド'?'D':c==='ツ'?'ts':null;if(k){hit={c:k,v:q};i++}else if('シジチ'.includes(c)&&q==='e'){hit.v='e';hit.y=1;i++}}else if(n==='ュ'&&(c==='テ'||c==='デ')){hit={c:c==='テ'?'T':'D',v:'u'};i++}else if('ァィゥェォャュョ'.includes(c))throw 0;
  const p=o[o.length-1];/* のばす音: オ段+ウ / オ、ウ段+ウ、イ段+イ。ノウエ(井上)のように次がエのときはのばさない */
  if(hit.c===''&&p&&p.v&&!p.l&&((hit.v==='u'&&(p.v==='o'||p.v==='u')&&s[i+1]!=='エ')||(hit.v==='o'&&p.v==='o')||(hit.v==='i'&&p.v==='i'))){p.l=1;continue}o.push(hit)}
 return o}
function ko(m){const V={a:0,i:20,u:13,e:5,o:8},Y={a:2,u:17,o:12},ini={'':11,k:15,s:9,t:16,n:2,h:18,m:6,r:5,g:0,z:12,d:3,b:7,p:17,v:7,f:17,T:16,D:3,ts:14};let r=[];m.forEach((x,i)=>{const first=i===0;if(x.N||x.Q){if(r.length){r[r.length-1]+=x.N?4:19}else if(x.N)r.push(0xac00+11*588+18*28+4);return}
 let c=ini[x.c],v=V[x.v];if(first&&x.c==='k')c=0;if(first&&x.c==='t')c=3;
 if(x.c==='t'&&(x.v==='i'||x.y)){c=first&&x.v!=='e'?12:14}if(x.c==='t'&&x.v==='u'&&!x.y){c=10;v=18}if(x.c==='s'&&x.v==='u'&&!x.y)v=18;if(x.c==='z'&&x.v==='u'&&!x.y)v=18;if(x.c==='d'&&x.v==='i')c=12;if(x.c==='d'&&x.v==='u'){c=12;v=18}
 if(x.c==='y'){c=11;v=Y[x.v]}if(x.c==='w'){c=11;v={a:9,i:16,e:15,o:14}[x.v]||V[x.v];if(x.v==='o'&&x.h)v=8}if(x.y){v=(x.c==='t'||x.c==='z'||x.c==='d')?{a:0,u:13,o:8,e:5}[x.v]:x.v==='e'?7:Y[x.v]}
 r.push(0xac00+c*588+v*28)});return r.map(n=>String.fromCharCode(n)).join('')}
function ru(m){const V={a:'а',i:'и',u:'у',e:'э',o:'о'},Y={a:'я',u:'ю',o:'ё'},C={'':'',k:'к',s:'с',t:'т',n:'н',h:'х',m:'м',r:'р',w:'в',g:'г',z:'дз',d:'д',b:'б',p:'п',v:'в',f:'ф',T:'т',D:'д',ts:'ц'};let r='';m.forEach((x,i)=>{const n=m[i+1];if(x.N){r+=n&&n.c!==undefined&&'bpm'.includes(n.c)&&n.c?'м':n&&(n.c===''||n.c==='y')?'нъ':'н';return}if(x.Q){if(n&&n.c)r+=C[n.c][0];return}
 let c=C[x.c],v=V[x.v];if(x.c==='h'&&x.v==='u')c='ф';if(x.c==='t'&&x.v==='u'&&!x.y)c='ц';if(x.c==='t'&&x.v==='i')c='т';if(x.c==='d'&&(x.v==='i'||x.v==='u'))c='дз';if(x.c==='y'){c='';v=Y[x.v]}if(x.c==='w'&&x.v!=='a'&&x.h)c='';if(x.y){v=Y[x.v];if(x.v==='e'){c={s:'ш',z:'дж',t:'ч'}[x.c];v='е'}}if(x.c===''&&x.v==='i'&&i&&m[i-1].v)v='й';r+=c+v});return r.replace(/^./,c=>c.toUpperCase())}
function hi(m){const I={a:'अ',i:'इ',u:'उ',e:'ए',o:'ओ'},M={a:'ा',i:'ि',u:'ु',e:'े',o:'ो'},C={k:'क',s:'स',t:'त',n:'न',h:'ह',m:'म',y:'य',r:'र',l:'ल',w:'व',g:'ग',z:'ज़',d:'द',b:'ब',p:'प',v:'व',f:'फ़',T:'ट',D:'ड',ts:'त्स'};let r='';m.forEach((x,i)=>{const n=m[i+1],last=i===m.length-1;if(x.N){r+=n&&n.c?'न्':'न';return}if(x.Q){if(n&&n.c)r+=(n.c==='t'&&(n.v==='i'||n.y)?'च':n.c==='s'&&(n.v==='i'||n.y)?'श':C[n.c])+'्';return}
 if(x.c===''){r+=x.v==='a'&&(last||x.l)?'आ':x.v==='i'&&(last||x.l)?'ई':x.v==='u'&&x.l?'ऊ':i===0&&x.v==='a'?'आ':I[x.v];return}
 let c=C[x.c];if(x.c==='s'&&(x.v==='i'||x.y))c='श';if(x.c==='t'&&(x.v==='i'||x.y))c='च';if(x.c==='t'&&x.v==='u'&&!x.y)c='त्स';if((x.c==='z'||x.c==='d')&&(x.v==='i'||x.y))c='ज';if(x.c==='h'&&x.v==='u'&&!x.y)c='फ़';if(x.y&&!'stzd'.includes(x.c))c+='्य';
 r+=c+(x.v==='i'&&(x.l||last)?'ी':x.v==='u'&&x.l?'ू':M[x.v])});return r}
function ar(m){const V={a:'ا',i:'ي',u:'و',e:'ي',o:'و'},I={a:'أ',i:'إي',u:'أو',e:'إي',o:'أو'},C={k:'ك',s:'س',t:'ت',n:'ن',h:'ه',m:'م',y:'ي',r:'ر',w:'و',g:'غ',z:'ز',d:'د',b:'ب',p:'ب',v:'ف',f:'ف',T:'ت',D:'د',ts:'تس'};let r='';m.forEach((x,i)=>{const n=m[i+1];if(x.N){r+=i?'ن':'ن';return}if(x.Q)return;
 if(x.c===''){r+=i===0?(x.v==='a'&&n&&n.c===''&&n.v==='i'?'آ':I[x.v]):x.v==='a'?'ا':V[x.v];return}let c=C[x.c];if(x.c==='s'&&(x.v==='i'||x.y))c='ش';if(x.c==='t'&&(x.v==='i'||x.y))c='تش';if(x.c==='t'&&x.v==='u'&&!x.y)c='تس';if((x.c==='z'||x.c==='d')&&(x.v==='i'||x.y))c='ج';if(x.c==='h'&&x.v==='u'&&!x.y)c='ف';if(x.y&&!'stzd'.includes(x.c))c+='ي';if(x.c==='h'&&x.v==='a'&&i===m.length-1){r+=c+'ا';return}r+=c+V[x.v]});return r}
window.KN={mora,ko,ru,hi,ar};
})();
