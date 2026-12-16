#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 114 (PIL, determinístico).
Cena: dashboard azul-cinza denso, pílulas de filtro no topo e a tabela
de produtos como herói; no GIF o filtro de categoria entra e as linhas
que não respondem somem."""
import os
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
W, H = 1080, 620
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
def f(t, b=False): return ImageFont.truetype(SANS_B if b else SANS, t)
BG=(11,18,32); CARTAO=(15,23,42); BORDA=(51,65,85); TEXTO=(226,232,240)
SUAVE=(148,163,184); AZUL=(56,189,248); ESCURO=(8,47,73)
LINHAS=[(1,"Caderno pautado 200 folhas","papelaria","24,90",42),
(2,"Caneta esferográfica azul","papelaria","3,50",310),
(4,"Grampeador de mesa","escritório","39,90",15),
(5,"Papel sulfite A4 (resma)","escritório","32,50",88),
(7,"Tinta acrílica 250 ml","arte","27,90",23),
(8,"Pincel chato nº 12","arte","12,40",57),
(10,"Borracha branca macia","papelaria","2,90",205),
(12,"Aquarela em pastilha (12 cores)","arte","46,00",31)]

def cena(filtrado):
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img,"RGBA")
    for i in range(80):
        d.ellipse([780-i*3,-280-i*2,1260+i*3,200+i*2],fill=(18,50,94,3))
    d.text((48,40),"114 · Banco de Dados Essencial",font=f(36,True),fill=TEXTO)
    d.text((48,88),"monte a pergunta com pílulas; a tabela responde",font=f(17),fill=SUAVE)
    d.rounded_rectangle([48,124,1032,196],20,fill=CARTAO,outline=BORDA,width=2)
    d.text((72,140),"CATEGORIA  (WHERE categoria = ?)",font=f(12,True),fill=AZUL)
    for i,t in enumerate(["todas","papelaria","escritório","arte"]):
        x=72+i*150; ativo=(t=="papelaria") if filtrado else (t=="todas")
        d.rounded_rectangle([x,162,x+136,190],14,fill=AZUL if ativo else (30,41,59),outline=AZUL)
        d.text((x+68,176),t,font=f(15,True),fill=ESCURO if ativo else (186,230,253),anchor="mm")
    d.rounded_rectangle([48,212,1032,520],20,fill=CARTAO,outline=BORDA,width=2)
    visiveis=[l for l in LINHAS if not filtrado or l[2]=="papelaria"]
    d.text((72,232),str(len(visiveis)),font=f(46,True),fill=(248,250,252))
    d.text((130,258),"linhas de 12 da tabela produtos",font=f(16),fill=SUAVE)
    cols=[(72,"ID"),(130,"NOME"),(560,"CATEGORIA"),(760,"PREÇO (R$)"),(920,"ESTOQUE")]
    for x,t in cols: d.text((x,292),t,font=f(12,True),fill=AZUL)
    d.line([72,314,1008,314],fill=AZUL,width=2)
    for i,(id_,nome,cat,preco,estoque) in enumerate(visiveis[:6]):
        y=330+i*30
        d.text((72,y),str(id_),font=f(15),fill=TEXTO)
        d.text((130,y),nome,font=f(15),fill=TEXTO)
        d.text((560,y),cat,font=f(15),fill=SUAVE)
        d.text((830,y),preco,font=f(15),fill=TEXTO,anchor="ra")
        d.text((980,y),str(estoque),font=f(15),fill=TEXTO,anchor="ra")
        d.line([72,y+24,1008,y+24],fill=(30,41,59))
    d.rounded_rectangle([48,536,1032,592],16,fill=(5,10,20),outline=AZUL)
    sql=("SELECT * FROM produtos WHERE categoria = ? ORDER BY preco ASC;"
         if filtrado else "SELECT * FROM produtos ORDER BY preco ASC;")
    d.text((72,564),sql,font=ImageFont.truetype(MONO,16),fill=(186,230,253),anchor="lm")
    return img

os.makedirs(ASSETS,exist_ok=True)
cena(True).save(os.path.join(ASSETS,"print.png"))
quadros=[cena(False)]*3+[cena(True)]*5
quadros[0].save(os.path.join(ASSETS,"demo.gif"),save_all=True,append_images=quadros[1:],duration=700,loop=0)
print("print.png e demo.gif gerados")
