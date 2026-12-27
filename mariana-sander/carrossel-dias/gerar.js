// node gerar.js -> png/01.png... (SO=03 gera só um)
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const slides=require('./slides.js'),D=__dirname,SO=process.env.SO;
const mime=f=>/png$/i.test(f)?'image/png':/woff2$/.test(f)?'font/woff2':'image/jpeg';
const b64=f=>`data:${mime(f)};base64,${fs.readFileSync(path.join(D,f)).toString('base64')}`;
const face=(w)=>`@font-face{font-family:P;font-weight:${w};src:url(${b64(`assets/poppins-latin-${w}-normal.woff2`)})}`;
const css=`${face(700)}${face(500)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#26302a;color:#fff;font-family:P}
.q{position:absolute;overflow:hidden}.q img{position:absolute;max-width:none}.full{position:absolute;inset:0;width:100%;height:100%}
.leg{position:absolute;top:56px;left:80px;font-weight:500;font-size:20px;letter-spacing:.2em;text-shadow:0 1px 8px #000a}
.bloco{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center;text-align:center}
h1{font-weight:700;font-size:84px;line-height:1.02;letter-spacing:-.065em;white-space:nowrap;text-decoration:underline;text-decoration-thickness:6px;text-underline-offset:9px;text-decoration-skip-ink:none;text-shadow:0 3px 22px #0009}
.eti{position:relative;background:#3E5240;transform:rotate(-3deg);width:690px;padding:30px 34px 32px;margin-top:40px;font-weight:500;font-size:45px;line-height:1.12;letter-spacing:-.05em;text-align:center;box-shadow:0 14px 34px #0006}
.eti svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}.eti b{font-weight:700}.eti span{position:relative}
.ad{position:absolute;filter:drop-shadow(0 8px 14px #0006)}
.t1{position:absolute;top:116px;left:200px}.t1 span{position:relative;display:inline-block;background:#3E5240d9;font-weight:700;font-size:56px;line-height:1;letter-spacing:-.06em;padding:10px 20px 14px}
.t1 span:before,.t1 span:after{content:'';position:absolute;width:4px;background:#fff;top:-12px;bottom:-12px}.t1 span:before{left:-4px}.t1 span:after{right:-4px}
.t1 u{position:absolute;width:20px;height:20px;border-radius:50%;background:#fff}
.t2{position:absolute;top:158px;left:0;right:0;text-align:center;font-weight:700;font-size:248px;line-height:1;letter-spacing:-.075em;white-space:nowrap;text-shadow:0 4px 30px #0006}
.t3{position:absolute;top:868px;left:0;right:0;text-align:center;font-weight:700;font-size:82px;line-height:1;letter-spacing:-.065em;white-space:nowrap;text-shadow:0 3px 24px #000b}`;
const est=([x,y,t,g])=>`<svg style="position:absolute;left:${x}px;top:${y}px;transform:rotate(${g}deg);filter:drop-shadow(0 2px 6px #0007)" width="${t}" height="${t}" viewBox="0 0 100 100"><polygon fill="#fff" points="50,3 62,37 98,38 69,60 80,95 50,74 20,95 31,60 2,38 38,37"/></svg>`;
const ad=n=>b64('adesivos/'+n+'.png');
const solto=([n,x,y,t,g])=>`<img class="ad" style="left:${x}px;top:${y}px;width:${t}px;transform:rotate(${g}deg)" src="${ad(n)}">`;
const pin=([n,t,g,dx=0,dy=0],i)=>`<img class="ad" style="width:${t}px;${i?`right:calc(100% - ${34+dx}px);bottom:${-46+dy}px`:`left:calc(100% - ${34+dx}px);top:${-30+dy}px`};transform:rotate(${g}deg)" src="${ad(n)}">`;
const eti=(h,st='',p=[])=>`<div class="eti" style="${st}"><svg><rect width="100%" height="100%" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="20 9"/></svg><span>${h}</span>${p.map(pin).join('')}</div>`;
// quadro: [arquivo, x,y,w,h, largura da foto, deslocX, deslocY]
const quadro=([f,x,y,w,h,L,dx,dy,fx=''])=>`<div class="q" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px"><img src="${b64('fotos/'+f)}" style="width:${L}px;left:${dx}px;top:${dy}px;${fx?'filter:'+fx:''}"></div>`;
(async()=>{
 const br=await chromium.launch(),pg=await br.newPage({viewport:{width:1080,height:1350}});
 for(let i=0;i<slides.length;i++){
  const s=slides[i],n=String(i+1).padStart(2,'0');if(SO&&SO!==n)continue;
  const veu=`<div class="full" style="background:${s.veu}"></div>`;
  const c=s.capa?`${veu}<div class="t1"><span>${s.t1}<u style="left:-12px;top:-22px"></u><u style="right:-12px;bottom:-22px"></u></span></div><div class="t2">${s.t2}</div><img class="full" src="${b64('fotos/capa-recorte.png')}"><div class="full" style="background:linear-gradient(180deg,#0000 54%,#0009 76%,#000b 100%)"></div><div class="t3">${s.t3}</div>${eti(s.card,'position:absolute;left:160px;top:985px;margin:0;width:760px',s.pin)}`
   :`${veu}<div class="bloco" style="${s.y!=null?`top:${s.y}px`:`bottom:${s.base||110}px`}"><h1>${s.titulo}</h1>${eti(s.card,'',s.pin)}</div>`;
  await pg.setContent(`<style>${css}</style><body>${s.fotos.map(quadro).join('')}${c}<div class="leg">@MARIANASANDER.NUTRI</div>${(s.est||[]).map(est).join('')}${(s.soltos||[]).map(solto).join('')}</body>`);
  await pg.evaluate(()=>document.fonts.ready);
  await pg.screenshot({path:path.join(D,'png',n+'.png')});
  const over=await pg.evaluate(()=>[...document.querySelectorAll('h1,.eti,.ad')].map(e=>{const r=e.getBoundingClientRect();return r.left<30||r.right>1050||r.bottom>1300?e.className+Math.round(r.left)+','+Math.round(r.right)+','+Math.round(r.bottom):''}).filter(Boolean).join(' '));
  console.log(n,over);
 }
 await br.close();
})();
