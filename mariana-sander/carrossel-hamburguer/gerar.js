// node gerar.js -> png/01.png... (SO=03 gera só um)
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const slides=require('./slides.js'),D=__dirname,SO=process.env.SO;
const mime=f=>/png$/.test(f)?'image/png':/woff2$/.test(f)?'font/woff2':'image/jpeg';
const b64=f=>`data:${mime(f)};base64,${fs.readFileSync(path.join(D,f)).toString('base64')}`;
const face=(n,f,w=400,s='normal')=>`@font-face{font-family:${n};font-weight:${w};font-style:${s};src:url(${b64('assets/'+f+'.woff2')})}`;
const css=`${face('S','dm-serif-display-latin-400-normal')}${face('S','dm-serif-display-latin-400-italic',400,'italic')}${face('I','inter-tight-latin-400-normal')}${face('I','inter-tight-latin-700-normal',700)}${face('M',process.env.MAO||'damion-latin-400-normal')}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#1d1a14;color:#fff;font-family:I}
.full{position:absolute;inset:0;width:100%;height:100%}.foto{position:absolute;max-width:none;filter:saturate(.95) contrast(1.03) sepia(.1)}
.leg{position:absolute;top:58px;left:80px;font-size:26px;letter-spacing:-.02em;text-shadow:0 1px 8px #000a}
h1{position:absolute;left:0;right:0;text-align:center;font-family:S;font-weight:400;font-size:168px;line-height:.86;letter-spacing:-.035em;white-space:nowrap;color:#fbf7ee;text-shadow:0 4px 34px #0008}h1 i{display:block}
.vidro{position:absolute;padding:44px 50px 46px;border-radius:14px;background:linear-gradient(135deg,#ffffff2e,#14120c52 45%,#14120c66);backdrop-filter:blur(20px) saturate(1.25);border:1px solid #ffffff4d;box-shadow:0 18px 46px #0006,inset 0 1px 0 #ffffff66}
.vidro .m{font-family:M;font-size:98px;line-height:.86;color:#DDF59A;white-space:nowrap;margin:0 0 14px -4px;text-shadow:0 2px 14px #0005}
.vidro p{font-size:39px;line-height:1.16;letter-spacing:-.025em;white-space:nowrap;text-shadow:0 1px 10px #0007}
.h,.v{position:absolute;background:#ffffff70}.h{left:10px;right:10px;height:1px}.v{top:10px;bottom:10px;width:1px}
.k{position:absolute;width:26px;height:26px;margin:-13px}
.ad{position:absolute;filter:drop-shadow(0 8px 14px #0006)}`;
const k=(x,y)=>`<svg class="k" style="${x};${y}" viewBox="0 0 26 26"><path fill="#fff" d="M13 0Q13.6 12.4 26 13Q13.6 13.6 13 26Q12.4 13.6 0 13Q12.4 12.4 13 0"/></svg>`;
const g='24px',quina=`<i class="h" style="top:${g}"></i><i class="h" style="bottom:${g}"></i><i class="v" style="left:${g}"></i><i class="v" style="right:${g}"></i>${k('left:'+g,'top:'+g)}${k('right:'+g,'top:'+g)}${k('left:'+g,'bottom:'+g)}${k('right:'+g,'bottom:'+g)}`;
const seta=`<svg style="position:absolute;left:285px;top:1035px;transform:rotate(8deg);filter:drop-shadow(0 2px 6px #0008)" width="190" height="110" viewBox="0 0 190 110" fill="none" stroke="#DDF59A" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M8 30C14 78 62 92 88 62C108 38 92 8 74 18C54 30 72 82 118 82C142 82 158 74 172 62M172 62L146 56M172 62L166 88"/></svg>`;
// textura de tecido bem leve
const tex=`<div class="full" style="opacity:.035;mix-blend-mode:overlay;background:repeating-linear-gradient(0deg,#fff 0 1px,#000 1px 3px),repeating-linear-gradient(90deg,#fff8 0 1px,#0008 1px 3px)"></div>`;
(async()=>{
 const br=await chromium.launch(),pg=await br.newPage({viewport:{width:1080,height:1350}});
 for(let i=0;i<slides.length;i++){
  const s=slides[i],n=String(i+1).padStart(2,'0');if(SO&&SO!==n)continue;
  const [f,L,dx,dy]=s.foto;
  const veu=s.baixo?'linear-gradient(180deg,#120e0866 0,#120e0800 14%,#120e0800 34%,#120e08b8 56%,#120e08a0 100%)':'linear-gradient(180deg,#120e08d9 0,#120e08b0 22%,#120e0800 42%,#120e0800 66%,#120e0899 100%)';
  const h=`<h1 style="top:${s.y}px;${s.fs?`font-size:${s.fs}px`:''}">${s.t[0]}<i>${s.t[1]}</i></h1>`;
  await pg.setContent(`<style>${css}</style><body><img class="foto" src="${b64('fotos/'+f)}" style="width:${L}px;left:${dx}px;top:${dy}px"><div class="full" style="background:${veu}"></div>${h}${s.capa?`<img class="full foto" src="${b64('fotos/capa-recorte.png')}">`:''}${tex}<div class="leg">@marianasander.nutri</div>${s.em.map(([e,x,y,t,r])=>`<img class="ad" style="left:${x}px;top:${y}px;width:${t}px;transform:rotate(${r}deg)" src="${b64('emojis/'+e+'.png')}">`).join('')}${s.capa?seta:''}<div class="vidro" style="left:${s.cx}px;top:${s.cy}px">${quina}<div class="m">${s.caixa[0]}</div>${s.caixa[1].map(l=>`<p>${l}</p>`).join('')}</div>`);
  await pg.evaluate(()=>document.fonts.ready);
  await pg.screenshot({path:path.join(D,'png',n+'.png')});
  console.log(n,await pg.evaluate(()=>{const r=document.querySelector('.vidro').getBoundingClientRect();return [r.left,r.right,r.top,r.bottom].map(Math.round).join(' ')}));
 }
 await br.close();
})();
