# Gera legendas ASS (Poppins branca + destaques Playfair, tudo branco) para o vídeo ADVOW.
import re, sys, json
T = """0.2 Que|0.4 tal|0.7 começar|1.3 *2027|2.3 ampliando|2.8 seus|3.1 *conhecimentos|3.9 e|4.1 descobrindo|4.7 novas|5.0 *possibilidades|5.8 no|6.0 universo|6.5 da|6.7 *estética?
7.8 É|8.0 com|8.2 grande|8.6 *satisfação|9.3 que|9.5 apresento|10.3 o|10.5 *ADVOW|11.1 *Beauty|11.6 *Science|12.1 *Floripa,|12.9 primeira|13.4 jornada|13.9 da|14.1 *beleza|14.5 *integrativa.
15.5 Uma|15.7 experiência|16.4 cuidadosamente|17.2 idealizada|18.1 para|18.4 profissionais|19.3 que|19.5 buscam|19.9 *excelência,|20.9 *atualização|21.7 *científica|22.4 e|22.6 novas|23.0 perspectivas|23.8 na|24.0 *estética.
25.1 Reuniremos|25.8 *seis|26.2 *especialistas|27.1 em|27.3 uma|27.5 manhã|28.0 de|28.2 *conhecimento,|29.3 *conexões|30.3 e|30.5 *inspiração,|31.8 abordando|32.3 temas|32.9 que|33.1 integram|33.7 *tecnologia,|34.8 *saúde|35.4 e|35.6 *beleza.
36.8 Nosso|37.1 encontro|37.6 acontecerá|38.5 no|38.7 dia|39.0 *23|39.6 *de|39.8 *janeiro|40.3 de|40.5 *2027.|41.9 As|42.1 vagas|42.5 são|42.7 *limitadas.|43.8 *Garanta|44.3 sua|44.6 inscrição
45.5 e|45.7 venha|46.1 construir|46.7 conosco|47.3 o|47.5 *futuro|48.0 da|48.2 *beleza|48.6 *integrativa.|50.1 Esperamos|50.7 por|50.9 *você."""
words = []
for tok in re.split(r"[|\n]", T):
    t, w = tok.strip().split(" ", 1)
    hl = w.startswith("*"); words.append([float(t), w.lstrip("*"), hl])
# tempos reais medidos no áudio do vídeo cru (Whisper + pausas)
if len(sys.argv) > 2:
    for wd, tt in zip(words, json.load(open(sys.argv[2]))): wd[0] = tt
# quebras de frase (índice da primeira palavra de cada bloco)
chunks_txt = ["Que tal começar 2027", "ampliando seus conhecimentos", "e descobrindo novas possibilidades",
 "no universo da estética?", "É com grande satisfação", "que apresento", "o ADVOW Beauty Science",
 "Floripa, primeira", "jornada da beleza integrativa.", "Uma experiência", "cuidadosamente idealizada",
 "para profissionais", "que buscam excelência,", "atualização científica", "e novas perspectivas",
 "na estética.", "Reuniremos seis especialistas", "em uma manhã", "de conhecimento,", "conexões e inspiração,",
 "abordando temas", "que integram", "tecnologia, saúde e beleza.", "Nosso encontro acontecerá",
 "no dia 23 de janeiro", "de 2027.", "As vagas são limitadas.", "Garanta sua inscrição",
 "e venha construir conosco", "o futuro da", "beleza integrativa.", "Esperamos por você."]
chunks, i = [], 0
for c in chunks_txt:
    n = len(c.split()); chunks.append(words[i:i+n])
    assert " ".join(w[1] for w in words[i:i+n]) == c, (c, [w[1] for w in words[i:i+n]])
    i += n
assert i == len(words)
END = 53.6
OV_START, OV_END = 10.55, 15.35  # convite na tela: sem legenda
chunks = [c for c in chunks if not (OV_START <= c[0][0] < OV_END)]
def ts(s):
    cs = int(round(s*100)); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"
W, H, Y = 1080, 1920, 1530
GOLD = "&HFFFFFF&"   # destaques em branco (antes dourado #E6C87A)
out = [f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins SemiBold,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,90,90,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
for k, ch in enumerate(chunks):
    st = ch[0][0] - 0.12
    nxt = chunks[k+1][0][0] - 0.12 if k+1 < len(chunks) else END
    last_end = ch[-1][0] + 0.7
    en = nxt if nxt - last_end < 0.6 else last_end + 0.3
    if st < OV_START: en = min(en, OV_START + 0.1)
    for layer in (0, 1):
        parts = []
        for t, w, hl in ch:
            a = int((t - st)*1000); b = a + 260
            if layer == 0:   # sombra suave
                alpha0, alpha1, col = "&HFF&", "&H70&", "&H000000&"
                parts.append(("{\\fnPlayfair Display\\i1\\b1\\fs78}" if hl else "{\\fnPoppins SemiBold\\i0\\b0\\fs66}") +
                    f"{{\\1c{col}\\alpha{alpha0}\\t({a},{b},\\alpha{alpha1})}}{w}")
            else:
                parts.append(("{\\fnPlayfair Display\\i1\\b1\\fs78\\1c" + GOLD + "}" if hl else "{\\fnPoppins SemiBold\\i0\\b0\\fs66\\1c&HFFFFFF&}") +
                    f"{{\\alpha&HFF&\\blur6\\t({a},{b},\\alpha&H00&\\blur0)}}{w}")
        head = (f"{{\\an2\\move(540,{Y+30},540,{Y},0,320)\\fad(0,180)" + ("\\blur10\\bord0\\shad0" if layer == 0 else "") + "}")
        out.append(f"Dialogue: {layer},{ts(st)},{ts(en)},Cap,,0,0,0,,{head}" + " ".join(parts))
open(sys.argv[1], "w").write("\n".join(out) + "\n")
