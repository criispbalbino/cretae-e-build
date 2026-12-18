# Carrossel Natal: Mariana Sander

"Como ou não como na ceia de Natal, sendo nutricionista". 8 slides, 1080x1350.

## Como mexer
- **Textos e itens:** edite o bloco `EDITE AQUI` no `index.html`.
- **Tamanhos e posições:** CSS no topo do `index.html`.
- **Escurecer fundo:** `--escurecer` (slides internos) e `--escurecer-capa`.
- **Foto da capa:** salve a foto da Mariana como `assets/capa.jpg` (ela também entra no slide final).
- **Gerar os PNGs:** `node render.js` (saem em `png/`).

## Reels (pasta `reels/`)

- **Textos e fotos:** edite o bloco "EDITE AQUI" em `reels/cenas.html`. As fotos ficam em `reels/assets/` (bolinha, pisca, vela, tacas, laco), verticais 1080x1920, em tela cheia.
- **Take da Mariana:** `reels/assets/take.mov` (troque o arquivo para usar outro take).
- **Tempos e zoom:** no topo de `reels/montar.sh`. Os cortes são contados em quadros (30 fps) e caem nas batidas da referência: `QUADROS_GANCHO=191` e `QUADROS_CENAS=(48 39 57 48 55)`, ou seja, cortes em 6,37 / 7,97 / 9,27 / 11,17 / 12,77s e fim em 14,60s.
- **Gerar o vídeo:** `cd reels && node render.js && bash montar.sh` (sai em `reels/video/reels-natal.mp4`).
- Fonte: Montserrat, a mesma do carrossel (pasta `fonts/`).
- Áudio: `reels/assets/audio.m4a` (o mesmo da referência). Troque o arquivo para usar outra trilha.
