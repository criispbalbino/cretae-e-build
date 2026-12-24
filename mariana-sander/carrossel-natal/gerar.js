// node gerar.js -> png/01.png...  (SO=03 OUT=x.png gera só um). fotos/01-recorte.png = pessoa recortada, na frente do título da capa.
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const slides=require(process.env.SLIDES||'./slides.js'),D=__dirname,SO=process.env.SO,OUT=process.env.OUT;
const mime=f=>/png$/i.test(f)?'image/png':/webp$/i.test(f)?'image/webp':/woff2$/.test(f)?'font/woff2':'image/jpeg';
const b64=f=>`data:${mime(f)};base64,${fs.readFileSync(path.join(D,f)).toString('base64')}`;
const face=(n,w,f)=>`@font-face{font-family:${n};font-weight:${w};src:url(${b64('assets/'+f)})}`;
const VERDE='#5C6B2E';
const css=`${face('P',700,'poppins-latin-700-normal.woff2')}${face('P',500,'poppins-latin-500-normal.woff2')}${face('M',700,'caveat-latin-700-normal.woff2')}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#2b2d22;color:#fff;font-family:P}
.foto{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.borrada{filter:blur(38px) brightness(.55) saturate(.8);transform:scale(1.2)}
.veu{position:absolute;inset:0;background:linear-gradient(180deg,#0000009c 0,#0003 14%,#0003 36%,#00000085 60%,#000000a8 100%)}.topo .veu{background:linear-gradient(180deg,#000000b8 0,#000000a0 45%,#0000001a 66%,#0002 100%)}
.leg{position:absolute;top:56px;left:80px;right:80px;display:flex;justify-content:space-between;font-weight:500;font-size:20px;letter-spacing:.2em}
.bloco{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center;text-align:center}
h1{font-weight:700;font-size:80px;line-height:1.02;letter-spacing:-.065em;max-width:860px;text-wrap:balance;text-decoration:underline;text-decoration-thickness:6px;text-underline-offset:9px;text-decoration-skip-ink:none;text-shadow:0 3px 22px #0007}
.eti{position:relative;background:${VERDE};transform:rotate(-3deg);width:660px;padding:30px 38px 32px;margin-top:40px;font-weight:500;font-size:45px;line-height:1.1;letter-spacing:-.05em;text-wrap:balance;box-shadow:0 14px 34px #0005}
.eti svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}.eti b{font-weight:700}.eti span{position:relative}
.mao{font:700 52px/1 M;margin-top:28px;transform:rotate(-2deg);text-shadow:0 2px 12px #000a}
.emo{position:absolute;filter:drop-shadow(0 8px 14px #0006)}.est{position:absolute}
.sel{position:relative;border:3px solid #fff;padding:56px 50px 60px;width:900px}.sel i{position:absolute;width:26px;height:26px;background:#fff}
.sel h1{font-size:92px}.sel p{font-weight:500;font-size:46px;letter-spacing:-.05em;line-height:1.12;margin-top:26px;white-space:nowrap}
.capa .t1{position:absolute;top:116px;left:0;right:0;text-align:center}.capa .t1 span{position:relative;display:inline-block;background:#5C6B2Ecc;font-weight:700;font-size:74px;line-height:1;letter-spacing:-.06em;padding:12px 26px 16px}
.t1 span:before,.t1 span:after{content:'';position:absolute;width:4px;background:#fff;top:-14px;bottom:-14px}.t1 span:before{left:-4px}.t1 span:after{right:-4px}
.t1 u{position:absolute;width:20px;height:20px;border-radius:50%;background:#fff}
.capa .t2{position:absolute;top:258px;left:0;right:0;text-align:center;font-weight:700;font-size:146px;line-height:1;letter-spacing:-.075em;white-space:nowrap;text-shadow:0 4px 30px #0006}
.t3{position:absolute;top:888px;left:0;right:0;text-align:center;font-weight:700;font-size:78px;line-height:1;letter-spacing:-.065em;white-space:nowrap;text-shadow:0 3px 24px #000b}
.falta{position:absolute;top:300px;left:0;right:0;text-align:center;font:700 64px/1.05 M;opacity:.75}`;
const est=([x,y,t,g])=>`<svg class="est" style="left:${x}px;top:${y}px;transform:rotate(${g}deg)" width="${t}" height="${t}" viewBox="0 0 100 100"><polygon fill="#fff" points="50,3 62,37 98,38 69,60 80,95 50,74 20,95 31,60 2,38 38,37"/></svg>`;
const emo=([n,x,y,t,g])=>`<img class="emo" style="left:${x}px;top:${y}px;width:${t}px;transform:rotate(${g}deg)" src="${b64('emojis/'+n+'.png')}">`;
const pin=([n,,,t,g],dir)=>`<img class="emo" style="width:${t}px;${dir?'left:calc(100% - 22px);top:14px':'right:calc(100% - 22px);bottom:-46px'};transform:rotate(${g}deg)" src="${b64('emojis/'+n+'.png')}">`;
const eti=(h,st='',p=[])=>`<div class="eti" style="${st}"><svg><rect x="0" y="0" width="100%" height="100%" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="20 9"/></svg><span>${h}</span>${p.map((e,i)=>pin(e,i===0)).join('')}</div>`;
(async()=>{
 const br=await chromium.launch(),pg=await br.newPage({viewport:{width:1080,height:1350}});
 const F=fs.readdirSync(path.join(D,'fotos'));
 for(let i=0;i<slides.length;i++){
  const s=slides[i],n=String(i+1).padStart(2,'0');if(SO&&SO!==n)continue;
  const f=F.find(x=>new RegExp(`^${n}\\.(jpe?g|png|webp)$`,'i').test(x)),rec=F.find(x=>x===n+'-recorte.png');
  const st=`style="object-position:${s.pos||'50% 30%'}${s.dy?`;transform:translateY(${s.dy}px)`:''}"`;
  const fundo=f?`<img class="foto" ${st} src="${b64('fotos/'+f)}">`:`<img class="foto borrada" src="${b64('fotos/'+F.find(x=>/^04\./.test(x)))}">`;
  let c;
  if(s.tipo==='capa') c=`<div class="t1"><span>${s.pequena}<u style="left:-12px;top:-24px"></u><u style="right:-12px;bottom:-24px"></u></span></div><div class="t2">${s.titulo}</div>${rec?`<img class="foto" ${st} src="${b64('fotos/'+rec)}">`:''}<div class="veu" style="background:linear-gradient(180deg,#0000 52%,#000000a0 78%,#000b 100%)"></div>${s.linha?`<div class="t3">${s.linha}</div>`:''}${eti(s.card,'position:absolute;left:190px;top:1010px;margin:0;width:760px;text-align:center')}`;
  else if(s.tipo==='lista') c=`<div class="bloco" style="top:360px"><div class="sel">${[[-14,-14],['calc(50% - 13px)',-14],[0,-14,1],[-14,'calc(50% - 13px)'],[0,'calc(50% - 13px)',1],[-14,0,0,1],['calc(50% - 13px)',0,0,1],[0,0,1,1]].map(([x,y,r,b])=>`<i style="${r?'right:-14px':`left:${typeof x==='number'?x+'px':x}`};${b?'bottom:-14px':`top:${typeof y==='number'?y+'px':y}`}"></i>`).join('')}<h1>${s.titulo}</h1>${s.itens.map(x=>`<p>${x}</p>`).join('')}</div><div class="mao" style="font-size:80px">${s.mao}</div></div>`;
  else c=`<div class="bloco" style="${s.cy?`top:${s.cy}px`:`bottom:${s.base||(s.mao?90:120)}px`}"><h1${s.tipo==='fim'?' style="font-size:112px;white-space:nowrap"':''}>${s.titulo}</h1>${eti(s.card,'',s.cy?[]:s.emo)}${s.mao?`<div class="mao">${s.mao}</div>`:''}</div>`;
  await pg.setContent(`<style>${css}</style><body class="${s.tipo||''} ${s.cy?'topo':''}">${fundo}<div class="veu"${s.tipo==='capa'?' style="background:linear-gradient(180deg,#0005,#0003 40%)"':s.claro?` style="background:${s.claro===3?'linear-gradient(180deg,#000000a8 0,#0009 38%,#0000 54%)':s.claro===2?'linear-gradient(180deg,#0003 0,#0000 14%,#0000 46%,#0009 72%,#000b 100%)':'linear-gradient(180deg,#0000 58%,#0007 100%)'}"`:''}></div>${f||s.tipo==='lista'?'':`<div class="falta">foto ${i+1} entra aqui<br>${s.foto||''}</div>`}<div class="leg"><span>@MARIANASANDER.NUTRI</span></div>${(s.est||[]).map(est).join('')}${c}${(s.tipo==='capa'||s.tipo==='lista'||s.cy?s.emo:[]).map(emo).join('')}</body>`);
  await pg.evaluate(()=>document.fonts.ready);
  await pg.screenshot({path:OUT||path.join(D,'png',n+'.png')});console.log(n,f||'sem foto');
 }
 await br.close();
})();
