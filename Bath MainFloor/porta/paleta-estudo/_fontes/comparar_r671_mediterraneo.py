"""Imagem lado a lado: Suvinil Estrela Intensa R671 x Coral Azul Mediterrâneo sobre o Gouache Bleu Nuit."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
O = Path(__file__).resolve().parent.parent
tile = Image.open(O / '_fontes/amostra_bleu_nuit.jpg').convert('RGB')
W, H = 2400, 1500
im = Image.new('RGB', (W, H), (246, 244, 239)); d = ImageDraw.Draw(im)
F = lambda s, b=False: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial%s.ttf' % (' Bold' if b else ''), s)
d.text((80, 50), 'Porta P02 · Suvinil Estrela Intensa R671  ×  Coral Azul Mediterrâneo', font=F(52, True), fill=(29, 42, 54))
d.text((80, 120), 'Sobre o revestimento Portobello Gouache Bleu Nuit 15,5 × 15,5 BR Bold · cores dos sites oficiais · 01/12/2026', font=F(28), fill=(95, 107, 117))
cores = [('Suvinil · Estrela Intensa R671', (15, 63, 98), '#0F3F62 · L* 25 · ΔE00 5,9 (tons claros da peça)', 'Mesmo matiz do Bleu Nuit, mais escura e mais viva: a porta se integra à parede.'),
         ('Coral · Azul Mediterrâneo', (39, 76, 104), '#274C68 · L* 31 · ΔE00 9,0 (tons claros da peça)', 'Mais clara e acinzentada: a porta aparece como contraste suave.')]
pw, ph, top = 1060, 1060, 200
for i, (nome, rgb, dados, leit) in enumerate(cores):
    x = 80 + i * (pw + 120)
    im.paste(tile.resize((pw, ph)), (x, top))
    # porta (proporção 694 x 2088) centrada sobre a parede
    dh = 900; dw = int(dh * 694 / 2088); dx = x + (pw - dw) // 2; dy = top + 80
    d.rectangle([dx, dy, dx + dw, dy + dh], fill=rgb, outline=(11, 22, 32), width=3)
    r = int(dh * 200 / 2088); cx = dx + dw // 2; cy = dy + int(dh * (2088 - 1550 + 12) / 2088)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(216, 224, 223), outline=(185, 182, 173), width=4)
    step = max(int(dh * 12.5 / 2088), 3)
    for k in range(-r, r, step):
        h = int((r * r - k * k) ** .5)
        d.line([cx + k, cy - h, cx + k, cy + h], fill=(150, 158, 160)); d.line([cx - h, cy + k, cx + h, cy + k], fill=(150, 158, 160))
    px = dx + int(dw * 0.09); d.rounded_rectangle([px, dy + int(dh * 0.45), px + 9, dy + int(dh * 0.59)], 4, fill=(185, 182, 173))
    # faixa da cor pura
    d.rectangle([x, top + ph + 20, x + pw, top + ph + 90], fill=rgb)
    d.text((x + 20, top + ph + 35), nome, font=F(36, True), fill=(255, 255, 255))
    d.text((x, top + ph + 105), dados, font=F(28, True), fill=(29, 42, 54))
    d.text((x, top + ph + 145), leit, font=F(27), fill=(29, 42, 54))
d.text((80, H - 50), 'Diferença entre as duas: ΔE00 4,8 (visível lado a lado, sutil isoladamente). Cores na tela são aproximadas: confirmar com amostras ao lado de uma peça real, sob luz 2700 K.', font=F(24), fill=(95, 107, 117))
out = O / 'Comparacao_R671_x_Azul_Mediterraneo.png'; im.save(out); print(out)
