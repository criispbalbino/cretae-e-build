// Cards estilo post de texto. Topo (foto, nome e @) vem de assets/topo.png, recortado do card 01 (fora do git).
const {chromium}=require('playwright'),fs=require('fs');
const b=f=>fs.readFileSync(__dirname+'/assets/'+f).toString('base64');
const cards={
 '11-suco-detox':['Suco detox? Gente, vocês sabem que já nasceram com um&nbsp;fígado,&nbsp;né?','Ele faz isso de graça e nem precisa&nbsp;de&nbsp;couve.'],
 '12-ano-novo':['Ano novo, dieta nova? Que lindo! É&nbsp;a&nbsp;mesma do ano passado ou essa vai passar de janeiro?','Se for pra passar, te espero no consultório.'],
 '13-creatina':['Melhor horário pra tomar creatina? Amor, você dormiu quatro horas e almoçou um café.','Vamos por partes.'],
 '14-tempo-de-tela':['Não tem tempo de se organizar? Abre aí o seu tempo de tela pra gente ver uma coisa.','Eu espero.'],
 '15-misterio':['Cortou o pão, o arroz e a fruta e agora tá sonhando com coxinha? Nossa, que mistério.','Será que é fome?'],
 '16-castigo':['“Nutri, eu corto tudo que eu gosto, pode mandar!” Calma, eu passo dieta, não castigo.','Castigo ninguém sustenta por muito tempo.'],
 '17-pausa':['Cortar tudo em um mês pra descontar tudo no mês seguinte não é dieta.','É só uma pausa entre dois exageros.'],
 '18-pressa':['Seu resultado não tá demorando. Você é que queria em duas semanas o que leva meses.','Não tá lento, tá normal.'],
 '19-odeia':['Se você odeia cada dia da sua dieta, eu já sei como ela termina.','E você também sabe.'],
 '20-basico-funciona':['Verdade que eu falo no consultório e ninguém gosta de ouvir: o básico funciona.','Eu sei, também queria que fosse mais emocionante.'],
};
if(process.env.TESTE) cards['teste']=['A dieta perfeita que você segue por 10 dias perde pra dieta possível que você segue por 10 meses.','Constância é menos bonita, mas funciona.'];
(async()=>{const br=await chromium.launch(),p=await br.newPage({viewport:{width:1080,height:1350}});
for(const [n,t] of Object.entries(cards)){
 await p.setContent(`<style>@font-face{font-family:Inter;src:url(data:font/woff2;base64,${b('inter-latin-wght-normal.woff2')});font-weight:100 900}
 body{margin:0;height:1350px;background:#fff;display:flex;flex-direction:column;justify-content:center;font-family:Inter;color:#0f1419}
 img{display:block;margin:-8px 0 0 60px;width:960px;height:160px}
 p{margin:0 72px 0 78px;font-size:58px;line-height:75.4px;letter-spacing:-.0235em;text-wrap:pretty}p+p{margin-top:56px}img+p{margin-top:50px}</style>
 <img src="data:image/png;base64,${b('topo.png')}">${t.map(x=>`<p>${x}</p>`).join('')}`);
 await p.evaluate(()=>document.fonts.ready); await p.screenshot({path:`${__dirname}/png/${n}.png`});
} await br.close()})();
