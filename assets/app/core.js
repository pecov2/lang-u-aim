/* ことばラボの共通部品: 単語データの展開・復習の予定・学習の記録
   記録(localStorage):
     kq-<言語>  四択クイズの段階(2以上=習得済み)   kf-<言語>  フラッシュカードの「覚えた」   kl-<言語>  聞き取りパズルの星
     ks-<言語>  次に復習する日 {id:[段階,日]}       kd          日ごとの学習量 {日:{言語:[クイズ,カード,聞き取り,復習]}}
     ka-<言語>  文字と音の表で聞き分けた文字        kp-<言語>  ひとことフレーズの「言えた」 {id:1}
     k-read      読んだ記事 {slug:日}
   「日」は端末の時刻で数えた通し番号(1970-01-01 が 0) */
window.K=(()=>{
const LS=localStorage,get=(k,d)=>{try{const v=JSON.parse(LS.getItem(k));return v==null?d:v}catch(_){return d}},put=(k,v)=>{try{LS.setItem(k,JSON.stringify(v))}catch(_){}};
const day=(t=new Date())=>Math.floor((t.getTime()-t.getTimezoneOffset()*6e4)/864e5);
/* 段階ごとの間隔(日)。0=1回目にできた語、1=習得済みになった日、2〜=復習できるたびに広がる */
const GAP=[1,3,7,16,35,90,180],gap=s=>GAP[Math.min(GAP.length-1,Math.max(0,s))];
const slug=id=>id.normalize('NFKD').replace(/[^\x00-\x7f]/g,'').toLowerCase().replace(/['’]/g,'').replace(/ /g,'-');
/* 単語データ: [id,ことば,意味,品詞,発音,例文,訳,形,レベル] → 使いやすい形に */
function expand(D){const ko=D.lang==='ko';D.words=D.words.map(a=>{const o={id:a[0],w:a[1],m:a[2],p:a[3],l:a[8]||9};if(a[4])o.ipa=a[4];if(a[5]){o.e=a[5];o.t=a[6];o.xi='/img/words/ex/'+slug(a[0])+'.svg'}if(a[7])o.f=a[7];
 /* 韓国語: 例文が「〜요・〜니다」で終わらないときは、友だち言葉だと書きそえる */
 if(ko&&o.e){const e=o.e.replace(/[^가-힣]+$/,'');if(!/(요|다|니까|시오|죠)$/.test(e))o.t+=' (友だち言葉)'}return o});return D}
const sget=lg=>get('ks-'+lg,{}),sput=(lg,m)=>put('ks-'+lg,m);
/* 習得済みの語すべてに復習日を付ける。予定のない語(前から覚えていた語)は1日20語ずつに分けて並べる */
function ensure(lg){const q=get('kq-'+lg,{}),s=sget(lg),t=day();let c=0;const no=[];
 for(const id in q){if(q[id]>=2){if(!s[id]||s[id][0]<1)no.push(id)}}
 for(const id in s)if(s[id][0]>=1&&(q[id]||0)<2){delete s[id];c=1}
 if(no.length){const per=Math.max(20,Math.ceil(no.length/30));no.forEach((id,i)=>{s[id]=[1,t+Math.floor(i/per)]});c=1}
 if(c)sput(lg,s);return s}
/* いま習得済みにした語: 3日後から */
function fresh(lg,ids){if(!ids.length)return;const s=sget(lg),t=day();ids.forEach(id=>{if(!s[id]||s[id][0]<1)s[id]=[1,t+gap(1)]});sput(lg,s)}
function set(lg,id,step){const s=sget(lg);s[id]=[step,day()+(step<0?0:gap(step))];if(step<0)s[id][0]=0;sput(lg,s)}
function up(lg,id){const s=sget(lg),st=Math.min(GAP.length-1,(s[id]?s[id][0]:1)+1);s[id]=[st,day()+gap(st)];sput(lg,s);return gap(st)}
/* きょうまでに復習する語(習得済みのもの)の id */
function due(lg){const s=ensure(lg),t=day();return Object.keys(s).filter(id=>s[id][0]>=1&&s[id][1]<=t).sort((a,b)=>s[a][1]-s[b][1])}
function plan(lg,n=7,prac){const s=ensure(lg),t=day(),r=Array(n).fill(0);for(const id in s)if(prac?s[id][0]<1:s[id][0]>=1){const d=Math.max(0,s[id][1]-t);if(d<n)r[d]++}return r}
/* 日ごとの学習量 */
function log(lg,kind,n=1){const d=get('kd',{}),t=day();const r=(d[t]=d[t]||{})[lg]=d[t][lg]||[0,0,0,0];r[kind]+=n;const ks=Object.keys(d);if(ks.length>420)ks.map(Number).sort((a,b)=>a-b).slice(0,ks.length-400).forEach(k=>delete d[k]);put('kd',d)}
/* 読み上げるときは、補足のかっこを読まない */
const bare=t=>String(t).replace(/\s*[（(][^）)]*[）)]/g,'')||t;
const total=x=>x?Object.values(x).reduce((a,r)=>a+r[0]+r[1]+r[2],0):0;
function streak(){const d=get('kd',{}),t=day();let i=total(d[t])?t:t-1,n=0;while(total(d[i])){n++;i--}return {n,today:total(d[t])}}
const langs=()=>{const r=new Set();for(let i=0;i<LS.length;i++){const m=/^k[qflap]-([a-z]{2})(?:-seen)?$/.exec(LS.key(i)||'');if(m&&Object.keys(get(m[0],{})).length)r.add(m[1])}return [...r]};
/* 練習中(出題ずみで、まだ習得済みでない語)の数と、そのうちきょう出せる数 */
const practicing=lg=>{const s=sget(lg),t=day();let n=0,d=0;for(const id in s)if(s[id][0]<1){n++;if(s[id][1]<=t)d++}return {n,d}};
const learned=lg=>Object.values(get('kq-'+lg,{})).filter(v=>v>=2).length;
/* 単語帳: ?book=<id> で開くと、その単語帳が選ばれた状態にする */
const bookParam=()=>{const m=/[?&]book=([^&#]+)/.exec(location.search);return m?decodeURIComponent(m[1]):null};
return {bare,get,put,day,gap,slug,expand,ensure,fresh,set,up,due,plan,log,total,streak,langs,learned,practicing,bookParam}})();
if(window.KW)K.expand(window.KW);
