// node gerar.js  ->  usa fotos/01.jpg, 02.png... e exporta png/01.png... Sem foto, sai o marcador de lugar.
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const E=process.env.ESTILO||'B',SO=process.env.SO,OUT=process.env.OUT; // ESTILO=A papel, B itálico verde, C pincelada
const slides=require('./slides.js'),D=__dirname;
const b64=(f,m)=>`data:${m};base64,${fs.readFileSync(path.join(D,f)).toString('base64')}`;
const COR={lima:'#B9FF36',pistache:'#B8D464',branco:'#FFFFFF'};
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
.base{position:absolute;left:80px;right:80px;bottom:96px}
h1{font-weight:800;font-size:82px;line-height:.98;letter-spacing:-.045em;text-wrap:balance;max-width:900px}
.capa h1{font-size:172px;line-height:.92}
.card{position:relative;width:760px;margin:34px 0 0 150px;transform:rotate(-2.2deg);color:#000;padding:36px 46px 44px 66px;font:italic 68px/1 S;letter-spacing:-.01em;text-wrap:balance}
.capa .card{white-space:nowrap;width:600px;font-size:92px;padding:22px 40px 34px 64px;margin-left:330px;margin-top:26px}
.card>svg.p{position:absolute;inset:0;width:100%;height:100%;filter:drop-shadow(0 10px 18px #0006)}
.card span{position:relative}
ul{list-style:none;padding:0;margin-top:38px;font-weight:500;font-size:54px;line-height:1.1;letter-spacing:-.025em}li{display:flex;gap:26px;align-items:center;margin-top:24px}
.fim h1{font-size:112px;line-height:.92}.fim p{font-weight:500;font-size:48px;line-height:1.14;letter-spacing:-.025em;margin-top:28px;max-width:860px}
.fim .card{white-space:nowrap;width:800px;margin-left:120px;font-size:66px;padding:28px 40px 38px 62px}
b{font-weight:400;position:relative}
.B .card,.C .card{transform:none;color:#B9FF36;width:auto;margin-left:0;padding-left:0;padding-right:0;text-shadow:0 2px 22px #000a}.C .card{color:#fff}
.B .card,.C .card{font-size:78px;margin-top:20px}.B .card>svg.p,.C .card>svg.p{display:none}.B.capa .card,.C.capa .card{font-size:128px;margin-top:8px;padding:0 0 10px}
.B.fim .card,.C.fim .card{font-size:84px;margin-top:22px;padding:0}.C b{color:#000;text-shadow:none;padding:0 .16em 0 .1em;margin-left:.04em;isolation:isolate;display:inline-block}
.C b::before{content:'';position:absolute;z-index:-1;inset:.2em -.12em .0em -.14em;background:#B9FF36;clip-path:polygon(3% 14%,22% 7%,55% 10%,88% 2%,99% 9%,96% 22%,100% 38%,97% 52%,99% 68%,94% 84%,70% 88%,41% 94%,12% 98%,1% 91%,4% 74%,0 58%,3% 41%,1% 27%)}
.capa.B h1{font-size:158px;line-height:.86}.capa .veu{background:linear-gradient(180deg,#0000 34%,#0000008c 52%,#000000b8 72%,#000000d9 100%)}
.capa.B .card{color:#000;text-shadow:none;transform:rotate(-2.6deg);width:932px;margin:26px 0 0 -6px;padding:14px 20px 30px;font-size:97px;line-height:1;text-align:center}.capa.B .card>svg.p{display:block}
.sub{position:relative;width:640px;margin:26px 0 0 140px;background:#4B523F;padding:20px 30px 22px;font-weight:500;font-size:40px;line-height:1.12;letter-spacing:-.02em;text-wrap:balance;text-align:center}
.topo .base{bottom:auto;top:96px}.topo .veu{background:linear-gradient(180deg,#000000d4 0%,#000000b0 36%,#0000 58%)}
.guia{position:absolute;left:80px;top:80px;width:360px;font-weight:700;font-size:40px;line-height:1.1}.guia small{display:block;font-weight:500;font-size:29px;line-height:1.25;margin-top:12px;color:#E3E7D6}
.sil{position:absolute;inset:0}`;
(async()=>{
 const br=await chromium.launch(),pg=await br.newPage({viewport:{width:1080,height:1350}});
 if(!SO)for(const f of fs.readdirSync(path.join(D,'png')))fs.unlinkSync(path.join(D,'png',f));
 for(let i=0;i<slides.length;i++){
  const s=slides[i],n=String(i+1).padStart(2,'0');if(SO&&SO!==n)continue;
  const f=fs.readdirSync(path.join(D,'fotos')).find(x=>new RegExp(`^${n}\\.(jpe?g|png|webp)$`,'i').test(x));
  const fundo=f?`<img class="foto" style="object-position:${s.pos||'50% 30%'}" src="${b64('fotos/'+f,/png$/i.test(f)?'image/png':/webp$/i.test(f)?'image/webp':'image/jpeg')}">`
   :`<svg class="sil" viewBox="0 0 1080 1350"><g fill="#84926E"><path d="M250 1350C250 820 430 710 690 710S1080 820 1080 1120V1350Z"/><ellipse cx="690" cy="345" rx="180" ry="230"/><rect x="605" y="500" width="170" height="260"/></g></svg>`;
  const card=t=>`<div class="wrap"><div class="card"><svg class="p" preserveAspectRatio="none"></svg><span>${t}</span></div></div>`;
  const corpo=s.tipo==='lista'?`<ul>${s.itens.map(x=>`<li>${x}</li>`).join('')}</ul>`:s.tipo==='fim'?`<p>${s.texto}</p>${card(s.cta)}`:card(s.card)+(s.sub?`<div class="sub">${s.sub}</div>`:'');
  await pg.setContent(`<style>${css}</style><body class="${E} ${s.tipo||''} ${s.topo?'topo':''}">${fundo}<div class="veu"></div>${f?'':`<div class="guia">Foto ${i+1}<small>${s.foto}</small></div>`}<div class="base"><h1>${s.titulo}</h1>${corpo}</div></body>`);
  const d=await pg.evaluate(()=>{const c=document.querySelector('.card');return c&&[c.offsetWidth,c.offsetHeight]});
  if(d)await pg.evaluate(([w,h,p,c])=>{const s=document.querySelector('svg.p');s.setAttribute('viewBox',`0 0 ${w} ${h}`);s.innerHTML=`<polygon points="${p}" fill="${c}"/>`},[...d,papel(...d,i+3),COR[s.cor]]);
  await pg.evaluate(()=>document.fonts.ready);
  const t=await pg.evaluate(()=>Math.round(document.querySelector('h1').getBoundingClientRect().top));
  await pg.screenshot({path:OUT||path.join(D,'png',n+'.png')});console.log(n,f||'sem foto','| título começa em y =',t);
 }
 await br.close();
})();
