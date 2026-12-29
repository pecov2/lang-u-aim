window.kqSync=(()=>{const LS=localStorage;
const b64e=u=>{let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')};
const b64d=t=>{t=t.replace(/-/g,'+').replace(/_/g,'/');const s=atob(t+'==='.slice((t.length+3)%4));const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u};
const pipe=async(u,cs)=>new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(cs)).arrayBuffer());
const get=k=>{try{return JSON.parse(LS.getItem(k))}catch(_){return null}};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
// 単語は全言語で同じ並び(IDS)なので、番号の位置で記録を詰める: m=クイズの段階(.=なし), s=出題済みのビット列, f=フラッシュカードの段階, k=聞き取りパズルの星
const enc=(m,IDS)=>IDS.map(id=>id in m?String(Math.min(9,Math.max(0,m[id]|0))):'.').join('').replace(/\.+$/,'');
const dec=(s,IDS)=>{const m={};(s||'').split('').forEach((c,j)=>{if(c!=='.'&&IDS[j])m[IDS[j]]=+c});return m};
function pack(IDS){const langs=new Set(),l={};for(let i=0;i<LS.length;i++){const g=(LS.key(i)||'').match(/^k[qflvap]-([a-z]{2})$/);if(g)langs.add(g[1])}
 const RB=20000;langs.forEach(lg=>{const x={};if(LS.getItem('kq-'+lg)!==null){const ss=new Set(get('kq-'+lg+'-seen')||[]);const bits=new Uint8Array(Math.ceil(IDS.length/8));IDS.forEach((id,j)=>{if(ss.has(id))bits[j>>3]|=1<<(j&7)});x.m=enc(get('kq-'+lg)||{},IDS);x.s=b64e(bits)}
  const f=get('kf-'+lg);if(f&&Object.keys(f).length)x.f=enc(f,IDS);const L=get('kl-'+lg);if(L&&Object.keys(L).length)x.k=enc(L,IDS);
  const Vv=get('kv-'+lg);if(Vv&&Object.keys(Vv).length){const g={};for(const key in Vv){const c=key.lastIndexOf(':'),yt=key.slice(0,c),i=+key.slice(c+1);if(!(i>=0&&i<200))continue;const a=(g[yt]||'').split('');while(a.length<=i)a.push('.');a[i]=String(Math.min(9,Vv[key]|0));g[yt]=a.join('')}x.v=g}
  const R=get('ks-'+lg);if(R&&Object.keys(R).length){const a=[];let p=0;IDS.forEach((id,j)=>{if(R[id]){a.push(j-p,R[id][0],R[id][1]-RB);p=j}});x.r=a}   /* 復習の予定: [番号の差,段階,日] を並べる */
  const A=get('ka-'+lg);if(A&&Object.keys(A).length)x.a=A;const P=get('kp-'+lg);if(P&&Object.keys(P).length)x.p=P;
  if('m' in x||'f' in x||'k' in x||'v' in x||'a' in x||'p' in x)l[lg]=x});
 const o={v:2,f:1,k:1,vv:1,r:1,l};const kd=get('kd');if(kd)o.kd=kd;const rd=get('k-read');if(rd)o.rd=rd;const v=LS.getItem('kq-vol');if(v!==null)o.vol=v;return o}
function unpack(o,IDS){if(o.v===1)return o.d;const d={};for(const lg in o.l||{}){const x=o.l[lg];
  if('m' in x||'s' in x){const sn=[];const bits=x.s?b64d(x.s):new Uint8Array(0);IDS.forEach((id,j)=>{if(bits[j>>3]&(1<<(j&7)))sn.push(id)});d['kq-'+lg]=JSON.stringify(dec(x.m,IDS));d['kq-'+lg+'-seen']=JSON.stringify(sn)}
  if(x.f)d['kf-'+lg]=JSON.stringify(dec(x.f,IDS));if(x.k)d['kl-'+lg]=JSON.stringify(dec(x.k,IDS));
  if(x.v){const m={};for(const yt in x.v)x.v[yt].split('').forEach((c,i)=>{if(c!=='.')m[yt+':'+i]=+c});d['kv-'+lg]=JSON.stringify(m)}}
 if(o.r){d.__r=1;for(const lg in o.l||{}){const x=o.l[lg];if(x.r){const m={};let p=0;for(let i=0;i<x.r.length;i+=3){p+=x.r[i];if(IDS[p])m[IDS[p]]=[x.r[i+1],x.r[i+2]+20000]}d['ks-'+lg]=JSON.stringify(m)}if(x.a)d['ka-'+lg]=JSON.stringify(x.a);if(x.p)d['kp-'+lg]=JSON.stringify(x.p)}if(o.kd)d.kd=JSON.stringify(o.kd);if(o.rd)d['k-read']=JSON.stringify(o.rd)}
 if(o.f)d.__f=1;if(o.k)d.__k=1;if(o.vv)d.__v=1;if(o.vol!=null)d['kq-vol']=o.vol;return d}
async function make(IDS){const raw=new TextEncoder().encode(JSON.stringify(pack(IDS)));
 if(window.CompressionStream){try{return 'z'+b64e(await pipe(raw,new CompressionStream('deflate-raw')))}catch(_){}}return 'j'+b64e(raw)}
async function read(t,IDS){t=(t||'').trim();const m=t.match(/[#&]sync=([A-Za-z0-9_-]+)/);if(m)t=m[1];if(!/^[zj][A-Za-z0-9_-]+$/.test(t))throw 0;
 let u=b64d(t.slice(1));if(t[0]==='z'){if(!window.DecompressionStream)throw 1;u=await pipe(u,new DecompressionStream('deflate-raw'))}
 const o=JSON.parse(new TextDecoder().decode(u));if(!o||!(o.d||o.l))throw 0;return unpack(o,IDS)}
const isQ=k=>/^kq-[a-z]{2}$/.test(k),isF=k=>/^kf-[a-z]{2}$/.test(k),isL=k=>/^kl-[a-z]{2}$/.test(k),isV=k=>/^kv-[a-z]{2}$/.test(k),isR=k=>/^ks-[a-z]{2}$/.test(k),isA=k=>/^k[ap]-[a-z]{2}$/.test(k);
const count=(src,isK,min)=>Object.keys(src).filter(isK).reduce((a,k)=>{try{return a+Object.values(typeof src[k]==='string'?JSON.parse(src[k]):src[k]).filter(v=>v>=min).length}catch(_){return a}},0);
function describe(d){const langs=new Set(Object.keys(d).filter(k=>isQ(k)||isF(k)||isL(k)||isV(k)||isA(k)).map(k=>k.slice(3)));return {langs:langs.size,q:count(d,isQ,2),f:count(d,isF,1),k:count(d,isL,3),v:count(d,isV,3)}}
// over=true: この端末の記録を置きかえる。フラッシュカード・聞き取りパズルの記録を持たない古いリンクでは、その記録はそのまま残す
function apply(d,over){if(over){const rm=[];for(let i=0;i<LS.length;i++){const k=LS.key(i);if(!k||k in d)continue;if((k.startsWith('kq-')&&k!=='kq-vol')||(d.__f&&isF(k))||(d.__k&&isL(k))||(d.__v&&isV(k))||(d.__r&&(isR(k)||isA(k)||k==='kd'||k==='k-read')))rm.push(k)}rm.forEach(k=>LS.removeItem(k))}
 /* 復習の予定はあとの日を、日ごとの量は多いほうを残す */
 for(const k in d)if(isR(k)||isA(k)||k==='kd'||k==='k-read'){let c={};try{c=over?{}:JSON.parse(LS.getItem(k)||'{}')||{}}catch(_){}const v=JSON.parse(d[k]);
  for(const i in v){if(isR(k)){if(!c[i]||v[i][1]>c[i][1])c[i]=v[i]}else if(k==='kd'){const o=c[i]=c[i]||{};for(const g in v[i])o[g]=[0,1,2,3].map(j=>Math.max((o[g]||[])[j]||0,v[i][g][j]||0))}else c[i]=c[i]===undefined?v[i]:Math.max(c[i],v[i])}
  LS.setItem(k,JSON.stringify(c))}
 for(const k in d){if(!(k.startsWith('kq-')||isF(k)||isL(k)||isV(k)))continue;const v=d[k];
  if(k==='kq-vol'){if(over)LS.setItem(k,v);continue}
  if(k.endsWith('-seen')){let a=[];try{a=over?[]:JSON.parse(LS.getItem(k)||'[]')}catch(_){}LS.setItem(k,JSON.stringify([...new Set([...a,...JSON.parse(v)])]));continue}
  let cur={};try{cur=over?{}:JSON.parse(LS.getItem(k)||'{}')||{}}catch(_){}const inc=JSON.parse(v);for(const id in inc){if(!over&&(cur[id]||0)>=inc[id])continue;cur[id]=inc[id]}
  LS.setItem(k,JSON.stringify(cur))}
 const all={};for(let i=0;i<LS.length;i++){const k=LS.key(i);if(k&&(isQ(k)||isF(k)||isL(k)||isV(k)))all[k]=LS.getItem(k)}return {q:count(all,isQ,2),f:count(all,isF,1),k:count(all,isL,3),v:count(all,isV,3)}}
const sum=r=>`四択クイズの習得済み ${r.q}語、フラッシュカードの「覚えた」${r.f}枚、聞き取りパズルの全部聞き取れた文 ${r.k||0}${r.v?`、動画シーンの全部聞き取れた場面 ${r.v}`:''}`;
const panel=()=>`<details class="q-sync"><summary>ほかの端末に引き継ぐ</summary>
<p class="q-sync-d">スマホとパソコンなどで記録をそろえられます。全言語の四択クイズ・フラッシュカード・聞き取りパズルの記録と復習の予定を、1つのリンクでまとめて引き継ぎます。</p>
<p class="q-lbl">この端末の記録を送る</p><button type="button" class="q-sync-b" id="sx">引き継ぎリンクを作る</button><div id="sxo"></div>
<p class="q-lbl">ほかの端末の記録を読み込む</p><p class="q-sync-d">引き継ぎリンクをこの端末で開くか、リンク(コード)をここに貼り付けてください。</p>
<textarea id="sxi" rows="2" placeholder="引き継ぎリンクまたはコード"></textarea><button type="button" class="q-sync-b" id="sxr">読み込む</button></details>`;
function bind(IDS,onRead){const $=s=>document.querySelector(s),sx=$('#sx');if(!sx)return;
 sx.onclick=async()=>{const code=await make(IDS);const url=location.origin+location.pathname+'#sync='+code;const o=$('#sxo');
  o.innerHTML=`<textarea readonly rows="3"></textarea><div class="q-sync-row"><button type="button" class="q-sync-b" id="sxc">コピー</button>${navigator.share?'<button type="button" class="q-sync-b" id="sxs">共有</button>':''}</div><p class="q-sync-d">このリンクをLINEやメールで自分に送って、ほかの端末で開いてください。記録はリンクの中だけに入っていて、サーバーには送られません。</p>`;
  const ta=o.querySelector('textarea');ta.value=url;
  $('#sxc').onclick=async()=>{try{await navigator.clipboard.writeText(url)}catch(_){ta.select();document.execCommand('copy')}$('#sxc').textContent='コピーしました'};
  const sh=$('#sxs');if(sh)sh.onclick=()=>navigator.share({title:'ことばラボの引き継ぎリンク',url}).catch(()=>{})};
 $('#sxr').onclick=async()=>{const b=$('#sxr');try{onRead(await read($('#sxi').value,IDS))}catch(_){b.textContent='読み込めませんでした。もう一度確かめてください'}}}
// 引き継ぎの確認画面。after(r) は読み込んだあと(r=全言語の件数)、cancel() はやめたとき
function ask(app,d,after,cancel){const s=describe(d),$=x=>app.querySelector(x),clr=()=>{try{history.replaceState(null,'',location.pathname+location.search)}catch(_){}};
 app.innerHTML=`<div class="q-card q-home q-sync-ask"><p class="q-stat">引き継ぎデータがあります</p><p class="q-how">${s.langs}言語ぶん、${esc(sum(s))}の記録です。この端末の記録とどうしますか？</p>
<button class="q-go" type="button" id="sm">この端末の記録と合わせる</button><button class="q-sync-b" type="button" id="so">この端末の記録を置きかえる</button><button class="q-reset" type="button" id="sc">やめる</button></div>`;
 const done=over=>{const r=apply(d,over);if(window.kqLink)kqLink.unifyAll();clr();after(r);const h=document.querySelector('.q-home');if(h){const p=document.createElement('p');p.className='q-sync-ok';p.textContent=`引き継ぎました(全言語で ${sum(r)})`;h.prepend(p)}};
 $('#sm').onclick=()=>done(false);$('#so').onclick=()=>done(true);$('#sc').onclick=()=>{clr();cancel()}}
async function fromHash(IDS){if(!/[#&]sync=/.test(location.hash))return null;try{return await read(location.hash,IDS)}catch(_){return null}}
return {make,read,apply,describe,panel,bind,ask,fromHash}})();
/* 四択クイズの「習得済み」(kq 2以上)とフラッシュカードの「覚えた」(kf 1以上)を同じにする */
window.kqLink=(()=>{const g=k=>{try{return JSON.parse(localStorage.getItem(k))||{}}catch(_){return{}}},p=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}};
const seenAdd=(lg,ids)=>{if(!ids.length)return;const k='kq-'+lg+'-seen';let a=[];try{a=JSON.parse(localStorage.getItem(k)||'[]')}catch(_){}const s=new Set(a);ids.forEach(i=>s.add(i));p(k,[...s])};
/* どちらかで覚えていれば両方に付ける(読み込み時・引き継ぎ後) */
function unify(lg){const q=g('kq-'+lg),f=g('kf-'+lg),aq=[];let cf=0;
 for(const id in f)if(f[id]>=1&&(q[id]||0)<2){q[id]=2;aq.push(id)}
 for(const id in q)if(q[id]>=2&&(f[id]||0)<1){f[id]=1;cf=1}
 if(aq.length){p('kq-'+lg,q);seenAdd(lg,aq)}if(cf)p('kf-'+lg,f)}
function unifyAll(){const ls=new Set();for(let i=0;i<localStorage.length;i++){const m=/^k[qf]-([a-z]{2})$/.exec(localStorage.key(i));if(m)ls.add(m[1])}ls.forEach(unify)}
/* クイズで記録したとき: 習得済みになった語は「覚えた」に、外れた語は「覚えた」を外す */
function fromQ(lg,q){const f=g('kf-'+lg);let c=0;for(const id in q){if(q[id]>=2&&(f[id]||0)<1){f[id]=1;c=1}}for(const id in f){if(f[id]>=1&&(q[id]||0)<2){f[id]=0;c=1}}if(c)p('kf-'+lg,f)}
/* フラッシュカードで付け外ししたとき: クイズの習得済みも同じにする */
function fromF(lg,f){const q=g('kq-'+lg),aq=[];let c=0;for(const id in f){if(f[id]>=1&&(q[id]||0)<2){q[id]=2;aq.push(id);c=1}}for(const id in q){if(q[id]>=2&&(f[id]||0)<1){q[id]=0;c=1}}if(c)p('kq-'+lg,q);seenAdd(lg,aq);if(window.K)K.fresh(lg,aq)}
return {unify,unifyAll,fromQ,fromF}})();
