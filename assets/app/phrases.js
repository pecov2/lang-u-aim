/* ひとことフレーズ: 音声、相手に見せる画面、かくして練習。記録は kp-<言語> {id:1}、話す人の形は k-who(m / f / なし) */
(()=>{const D=JSON.parse(document.getElementById('phd').textContent),LG=D.lang,KEY='kp-'+LG;
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const app=$('.hk-app'),S=window.speechSynthesis,items=$$('.hk li');let mem=K.get(KEY,{});
const pick=()=>{let b=null,bs=-1;if(S)for(const v of S.getVoices()){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(D.tts.slice(0,2)))continue;let s=0;if(l===D.tts.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/i.test(v.name))s-=10;if(s>bs){bs=s;b=v}}return b};
let last='';const say=(t,r)=>{if(!S||!t)return;const slow=!r&&last===t&&S.speaking;S.cancel();const u=new SpeechSynthesisUtterance(t);u.lang=D.tts;const v=pick();if(v)u.voice=v;u.rate=r||(slow?.55:.85);u.volume=+K.get('kq-vol',1);last=t;S.speak(u)};
/* 上の帯: 進み・かくして練習・話す人 */
let hide=false,who=K.get('k-who','');
function bar(){const n=items.filter(l=>mem[l.dataset.p]).length;
 $('#pq').innerHTML=`<div class="lt-qh"><div><p class="q-stat">言えるようになったひとこと <b>${n}</b> / ${D.n}<span class="q-bar"><i style="width:${n/D.n*100}%"></i></span></p><p class="lt-qd">「かくして練習」にすると、日本語だけが見えます。声に出してから、タップで答え合わせ。言えたら「言えた」を押してください。</p></div><button type="button" class="q-go" id="phh" aria-pressed="${hide}">${hide?'ことばを見せる':'かくして練習'}</button></div>${D.g?`<p class="hk-who">話す人に合わせて表示: ${[['','両方'],['f','女性の形'],['m','男性の形']].map(([v,t])=>`<button type="button" data-v="${v}" aria-pressed="${who===v}">${t}</button>`).join('')}</p>`:''}`;
 $('#phh').onclick=()=>{hide=!hide;app.classList.toggle('hide',hide);$$('.hk li.open').forEach(l=>l.classList.remove('open'));bar();if(hide)$('.hk-sec').scrollIntoView({block:'start'})};
 $$('.hk-who button').forEach(b=>b.onclick=()=>{who=b.dataset.v;K.put('k-who',who);app.dataset.who=who;bar()})}
app.dataset.who=who;
items.forEach(l=>{const ok=$('.hk-ok',l),id=l.dataset.p;const paint=()=>{const on=!!mem[id];ok.setAttribute('aria-pressed',on);ok.textContent=on?'✓ 言えた':'言えた';l.classList.toggle('done',on)};paint();
 ok.onclick=e=>{e.stopPropagation();if(mem[id])delete mem[id];else{mem[id]=1;K.log(LG,1)}K.put(KEY,mem);paint();bar()};
 $$('.hk-s',l).forEach(b=>b.onclick=e=>{e.stopPropagation();l.classList.add('open');say(b.dataset.say)});
 $('.hk-w',l).onclick=e=>{e.stopPropagation();show(l)};
 $('.hk-b',l).onclick=()=>{if(!hide)return;const o=l.classList.toggle('open');if(o)say(vis(l).dataset.say)};
 $('.hk-j',l).onclick=()=>$('.hk-b',l).click()});
const vis=l=>$$('.hk-s',l).find(b=>b.offsetParent!==null&&!(who&&b.closest('[data-g]')&&b.closest('[data-g]').dataset.g!==who))||$('.hk-s',l);
/* 相手に見せる画面 */
let ov=null;function show(l){const b=vis(l),t=b.dataset.say,ja=$('.hk-j b',l).textContent,back=document.activeElement;ov=document.createElement('div');ov.className='hk-ov';ov.setAttribute('role','dialog');ov.setAttribute('aria-modal','true');ov.setAttribute('aria-label','相手に見せる');ov.style.setProperty('--c',getComputedStyle(app).getPropertyValue('--c'));
 ov.innerHTML=`<button type="button" class="hk-x" aria-label="閉じる">×</button><p class="hk-big${t.length>28?' s':''}" lang="${D.tts}" dir="auto">${esc(t)}</p><p class="hk-oj">${esc(ja)}</p><div class="hk-oa"><button type="button" class="hk-op">▶ 聞かせる</button><button type="button" class="hk-or">向きを変える</button></div>`;
 document.body.appendChild(ov);document.body.classList.add('wc-open');let viaBack=false;const pop=()=>{viaBack=true;close()},close=()=>{ov.remove();ov=null;document.body.classList.remove('wc-open');document.removeEventListener('keydown',k);removeEventListener('popstate',pop);if(!viaBack&&history.state&&history.state.ov)history.back();back&&back.focus({preventScroll:true})},k=e=>{if(e.key==='Escape')close()};document.addEventListener('keydown',k);history.pushState({ov:1},'');addEventListener('popstate',pop);
 $('.hk-x',ov).onclick=close;$('.hk-op',ov).onclick=()=>say(t,.85);$('.hk-or',ov).onclick=()=>ov.classList.toggle('flip');$('.hk-x',ov).focus()}
bar();
const h=location.hash&&document.getElementById(decodeURIComponent(location.hash.slice(1)));if(h&&h.matches('li')){h.classList.add('hit');setTimeout(()=>h.scrollIntoView({block:'center'}),60)}
})();
