// node gerar.js -> png/01.png... (SO=03 gera só um)
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const slides=require('./slides.js'),D=__dirname,SO=process.env.SO;
const mime=f=>/png$/.test(f)?'image/png':/woff2$/.test(f)?'font/woff2':'image/jpeg';
const b64=f=>`data:${mime(f)};base64,${fs.readFileSync(path.join(D,f)).toString('base64')}`;
const face=(n,f,w=400,s='normal')=>`@font-face{font-family:${n};font-weight:${w};font-style:${s};src:url(${b64('assets/'+f+'.woff2')})}`;
const css=`${face('S','dm-serif-display-latin-400-normal')}${face('S','dm-serif-display-latin-400-italic',400,'italic')}${face('I','inter-tight-latin-400-normal')}${face('I','inter-tight-latin-700-normal',700)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#1d1a14;color:#fff;font-family:I}
.full{position:absolute;inset:0;width:100%;height:100%}.foto{position:absolute;max-width:none;filter:saturate(.95) contrast(1.03) sepia(.1)}
.leg{position:absolute;top:58px;left:80px;font-size:26px;letter-spacing:-.02em;text-shadow:0 0 3px #0008,0 1px 8px #000a}
h1{position:absolute;left:0;right:0;text-align:center;font-family:S;font-weight:400;font-size:168px;line-height:.86;letter-spacing:-.035em;white-space:nowrap;color:#fbf7ee;text-shadow:0 2px 22px #0006}h1 i{display:block}
.vidro{position:absolute;padding:34px 40px 38px;border-radius:14px;background:linear-gradient(135deg,#ffffff24,#14120c4d 45%,#14120c5c);backdrop-filter:blur(20px) saturate(1.25);box-shadow:0 8px 26px #0002}
.vidro .m{font-weight:700;font-size:66px;line-height:1;letter-spacing:-.05em;color:#DDF59A;white-space:nowrap;margin:0 0 16px -2px;text-shadow:0 2px 14px #0005}
.vidro p{font-size:39px;line-height:1.16;letter-spacing:-.025em;white-space:nowrap;text-shadow:0 1px 10px #0007}
.ad{position:absolute;filter:drop-shadow(0 4px 9px #0004)}`;
const seta=`<svg style="position:absolute;left:212px;top:1045px;transform:rotate(8deg);filter:drop-shadow(0 2px 6px #0008)" width="190" height="110" viewBox="0 0 190 110" fill="none" stroke="#DDF59A" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M8 30C14 78 62 92 88 62C108 38 92 8 74 18C54 30 72 82 118 82C142 82 158 74 172 62M172 62L146 56M172 62L166 88"/></svg>`;
// textura de tecido bem leve
const tex=`<div class="full" style="opacity:.035;mix-blend-mode:overlay;background:repeating-linear-gradient(0deg,#fff 0 1px,#000 1px 3px),repeating-linear-gradient(90deg,#fff8 0 1px,#0008 1px 3px)"></div>`;
(async()=>{
 const br=await chromium.launch(),pg=await br.newPage({viewport:{width:1080,height:1350}});
 for(let i=0;i<slides.length;i++){
  const s=slides[i],n=String(i+1).padStart(2,'0');if(SO&&SO!==n)continue;
  const foto=s.grade?s.grade.map(([f,x,y,L,dx,dy])=>`<div style="position:absolute;overflow:hidden;left:${x}px;top:${y}px;width:540px;height:675px"><img class="foto" src="${b64('fotos/'+f)}" style="width:${L}px;left:${dx}px;top:${dy}px"></div>`).join(''):`<img class="foto" src="${b64('fotos/'+s.foto[0])}" style="width:${s.foto[1]}px;left:${s.foto[2]}px;top:${s.foto[3]}px">`;
  const veu=s.veu?s.veu:s.baixo?'linear-gradient(180deg,#120e0840 0,#120e0800 14%,#120e0800 32%,#120e0878 52%,#120e0850 75%,#120e0830 100%)':'linear-gradient(180deg,#120e0885 0,#120e0870 20%,#120e0800 42%,#120e0800 78%,#120e0833 100%)';
  const h=`<h1 style="top:${s.y}px;${s.fs?`font-size:${s.fs}px;`:''}${s.tx?`left:${s.tx}px;right:20px`:''}">${s.t[0]}<i>${s.t[1]}</i></h1>`;
  await pg.setContent(`<style>${css}</style><body>${foto}<div class="full" style="background:${veu}"></div>${h}${tex}${s.casal?`<img src="${b64('fotos/casal.png')}" style="position:absolute;left:${s.casal[0]}px;top:${s.casal[1]}px;width:${1500*s.casal[2]}px;filter:drop-shadow(0 6px 16px #0005)">`:''}<div class="leg">@marianasander.nutri</div>${s.em.map(([e,x,y,t,r])=>`<img class="ad" style="left:${x}px;top:${y}px;width:${t}px;transform:rotate(${r}deg)" src="${b64('emojis/'+e+'.png')}">`).join('')}${s.capa===1?seta:''}<div class="vidro" style="${s.fundo?"background:#14120c73;padding:30px 36px 34px;":""}left:${s.cx}px;top:${s.cy}px"><div class="m" style="${s.fm?`font-size:${s.fm}px`:''}">${s.caixa[0]}</div>${s.caixa[1].map(l=>`<p>${l}</p>`).join('')}</div>`);
  await pg.evaluate(()=>document.fonts.ready);
  await pg.screenshot({path:path.join(D,'png',n+'.png')});
  console.log(n,await pg.evaluate(()=>{const r=document.querySelector('.vidro').getBoundingClientRect();return [r.left,r.right,r.top,r.bottom].map(Math.round).join(' ')}));
 }
 await br.close();
})();
