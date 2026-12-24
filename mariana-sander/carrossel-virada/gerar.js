// node gerar.js  ->  usa fotos/01.jpg, 02.png... e exporta png/01.png... Sem foto, sai o marcador de lugar.
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const slides=require('./slides.js'),D=__dirname;
const b64=(f,m)=>`data:${m};base64,${fs.readFileSync(path.join(D,f)).toString('base64')}`;
const COR={lima:'#B9FF36',pistache:'#B8D464',branco:'#FFFFFF'};
const raio=(h,c)=>`<svg class="raio" viewBox="20 0 80 168" height="${h}" width="${h*80/168}"><polygon points="20,0 80,0 80,60 100,60 44,168 44,104 20,104" fill="${c}"/></svg>`;
function papel(w,h,seed){ // papel rasgado à mão: laterais rasgadas, topo e base cortados
  let s=seed*9301+7;const r=()=>(s=(s*16807)%2147483647)/2147483647;const p=[];
  p.push([10,6+r()*6]);p.push([w-14,r()*8]);
  for(let y=14;y<h-10;y+=9+r()*13)p.push([w-4-r()*17,y]);
  p.push([w-10,h-4-r()*7]);p.push([12,h-r()*4]);
  for(let y=h-14;y>12;y-=9+r()*13)p.push([3+r()*17,y]);
  return p.map(q=>q.map(n=>n.toFixed(1)).join(',')).join(' ');
}
const css=`@font-face{font-family:A;src:url(${b64('assets/archivo.woff2','font/woff2')});font-weight:100 900}
@font-face{font-family:S;src:url(${b64('assets/serif-italic.woff2','font/woff2')});font-style:italic}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#59624A;color:#fff;font-family:A}
.foto{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.veu{position:absolute;inset:0;background:linear-gradient(180deg,#0000 38%,#000000a8 66%,#000000d9 100%)}
.base{position:absolute;left:80px;right:80px;bottom:74px}
h1{font-weight:800;font-size:82px;line-height:.98;letter-spacing:-.045em;text-wrap:balance;max-width:900px}
.capa h1{font-size:116px;line-height:.92}
.card{position:relative;width:760px;margin:34px 0 0 150px;transform:rotate(-2.2deg);color:#000;padding:36px 46px 44px 66px;font:italic 68px/1 S;letter-spacing:-.01em;text-wrap:balance}
.capa .card{white-space:nowrap;width:600px;font-size:92px;padding:22px 40px 34px 64px;margin-left:330px;margin-top:26px}
.card>svg.p{position:absolute;inset:0;width:100%;height:100%;filter:drop-shadow(0 10px 18px #0006)}
.card span{position:relative}
.logo{display:block;height:74px;margin-top:52px}
ul{list-style:none;padding:0;margin-top:38px;font-weight:500;font-size:50px;line-height:1.1;letter-spacing:-.025em}li{display:flex;gap:26px;align-items:center;margin-top:24px}li .raio{flex:none}
.fim h1{font-size:112px;line-height:.92}.fim p{font-weight:500;font-size:48px;line-height:1.14;letter-spacing:-.025em;margin-top:28px;max-width:860px}
.fim .card{white-space:nowrap;width:800px;margin-left:120px;font-size:66px;padding:28px 40px 38px 62px}.fim .wrap .raio{left:76px}
.guia{position:absolute;left:80px;top:80px;width:360px;font-weight:700;font-size:40px;line-height:1.1}.guia small{display:block;font-weight:500;font-size:29px;line-height:1.25;margin-top:12px;color:#E3E7D6}
.sil{position:absolute;inset:0}`;
(async()=>{
 const br=await chromium.launch(),pg=await br.newPage({viewport:{width:1080,height:1350}});
 for(const f of fs.readdirSync(path.join(D,'png')))fs.unlinkSync(path.join(D,'png',f));
 for(let i=0;i<slides.length;i++){
  const s=slides[i],n=String(i+1).padStart(2,'0');
  const f=fs.readdirSync(path.join(D,'fotos')).find(x=>new RegExp(`^${n}\\.(jpe?g|png|webp)$`,'i').test(x));
  const fundo=f?`<img class="foto" style="object-position:${s.pos||'50% 30%'}" src="${b64('fotos/'+f,/png$/i.test(f)?'image/png':/webp$/i.test(f)?'image/webp':'image/jpeg')}">`
   :`<svg class="sil" viewBox="0 0 1080 1350"><g fill="#84926E"><path d="M250 1350C250 820 430 710 690 710S1080 820 1080 1120V1350Z"/><ellipse cx="690" cy="345" rx="180" ry="230"/><rect x="605" y="500" width="170" height="260"/></g></svg>`;
  const card=t=>`<div class="wrap"><div class="card"><svg class="p" preserveAspectRatio="none"></svg><span>${t}</span></div></div>`;
  const corpo=s.tipo==='lista'?`<ul>${s.itens.map(x=>`<li>${raio(58,'#B9FF36')}${x}</li>`).join('')}</ul>`:s.tipo==='fim'?`<p>${s.texto}</p>${card(s.cta)}`:card(s.card);
  await pg.setContent(`<style>${css}</style><body class="${s.tipo||''}">${fundo}<div class="veu"></div>${f?'':`<div class="guia">Foto ${i+1}<small>${s.foto}</small></div>`}<div class="base"><h1>${s.titulo}</h1>${corpo}<img class="logo" src="${b64('assets/logo-branca.png','image/png')}"></div></body>`);
  const d=await pg.evaluate(()=>{const c=document.querySelector('.card');return c&&[c.offsetWidth,c.offsetHeight]});
  if(d)await pg.evaluate(([w,h,p,c])=>{const s=document.querySelector('svg.p');s.setAttribute('viewBox',`0 0 ${w} ${h}`);s.innerHTML=`<polygon points="${p}" fill="${c}"/>`},[...d,papel(...d,i+3),COR[s.cor]]);
  await pg.evaluate(()=>document.fonts.ready);
  const t=await pg.evaluate(()=>Math.round(document.querySelector('h1').getBoundingClientRect().top));
  await pg.screenshot({path:path.join(D,'png',n+'.png')});console.log(n,f||'sem foto','| título começa em y =',t);
 }
 await br.close();
})();
