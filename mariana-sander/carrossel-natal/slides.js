// titulo; card = etiqueta costurada (<b> = negrito); mao = letra de mão; emo = [nome,x,y,tamanho,giro]; est = estrelas [x,y,tam,giro]
// cy = altura do bloco de texto (topo). foto fica em fotos/NN.jpg
module.exports = [
  { tipo:'capa', pequena:'A nutri está', titulo:'de folga', card:'<b>Guia pra jantar em paz</b> na ceia de Natal.', pos:'50% 0%', emo:[['laco',830,100,136,12],['gengi',884,560,150,12],['coracao',304,1112,92,-10],['bengala',36,900,150,-8]], est:[[190,130,50,-12],[930,470,58,14],[100,560,44,10],[250,1190,40,-8]] },
  { titulo:'“Nossa, mas e a dieta?!”', card:'<b>Tá ótima.</b> E a sua vida, como vai?', cy:130, pos:'50% 0%', emo:[['arvore',850,540,190,8],['coracao',72,620,110,-14]], est:[[70,330,46,-10],[960,300,54,14]] },
  { titulo:'“Vai treinar até no Natal?”', card:'<b>Vou.</b> É lá que eu descanso de vocês.', emo:[['biscoitos',860,760,170,8],['sinos',60,980,160,-10]], est:[[110,690,52,-12],[950,620,42,12]] },
  { titulo:'“Cuidado pra não ficar musculosa demais!”', card:'<b>Relaxa.</b> Tô tentando há cinco anos e nada.', emo:[['estrela',866,740,160,14],['bengala',56,960,170,-12]], est:[[110,680,48,-12],[960,620,44,12]] },
  { titulo:'“Uma fatia só não mata!”', card:'<b>Eu sei.</b> Já tô na terceira.', emo:[['laco',858,900,170,12],['gengi',66,930,160,-12]], est:[[90,680,50,-12],[960,610,42,12]] },
  { titulo:'“Isso aí é whey? É bomba, né?”', card:'<b>É.</b> Cuidado que explode.', emo:[['pinha',868,900,160,10],['coracaobala',58,930,150,-12]], est:[[90,670,46,-12],[955,620,52,12]] },
  { titulo:'“Eu também já fui fitness.”', card:'<b>Que legal!</b> Semana passada ou em 2009?', emo:[['urso',860,890,170,8],['estrela',62,950,140,-14]], est:[[90,680,50,-12],[950,610,42,12]] },
  { titulo:'“Treina tanto e come tudo isso?”', card:'<b>Treino justamente pra isso.</b> Passa a farofa.', emo:[['laco',56,930,180,-12],['arvore',876,870,160,8]], est:[[95,670,46,-12],[960,610,50,12]] },
  { titulo:'“Mulher não precisa pegar peso.”', card:'<b>Ah, não?</b> E quem vai te carregar depois do vinho?', emo:[['guirlanda',862,760,170,8],['bengala',60,980,150,-12]], est:[[110,690,50,-12],[950,630,42,12]] },
  { tipo:'lista', titulo:'Em último caso:', itens:['Encha a boca de panetone.','Ofereça um treino de perna.','Diga que o descanso acabou e suma.'], mao:'(corre!)', emo:[['sinos',820,270,170,12],['biscoitos',90,960,170,-10]], est:[[110,260,56,-12],[985,1130,48,14],[330,1190,50,-10]] },
  { tipo:'fim', titulo:'Feliz Natal!', card:'<b>Prato cheio, treino em dia</b> e muita paciência com a família.', mao:'manda pra quem treina!', pos:'50% 40%', emo:[['coracaobala',860,930,160,12],['guirlanda',44,900,180,-10]], est:[[110,690,54,-12],[960,770,44,12]] },
];
