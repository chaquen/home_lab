"""Genera docs/arquitectura.svg. Uso: python3 docs/diagrama.py docs/arquitectura.svg"""
import sys
from html import escape as e
o=[]
C={"ok":("#e3f4ea","#1f7a45"),"pr":("#fff3d6","#a86b00"),"fu":("#ffffff","#7a8290"),"ne":("#ffffff","#3b4657")}
def box(x,y,w,h,k,t,ls=(),fs=21,r=10):
    f,s=C[k]; d=' stroke-dasharray="8 6"' if k=="fu" else ""
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="2.5"{d}/>')
    n=len(ls); y0=y+h/2-(n*22)/2+7
    txt(x+w/2,y0,t,fs,"700"); [txt(x+w/2,y0+24+i*22,l,17,"400","#3b4657") for i,l in enumerate(ls)]
def txt(x,y,t,fs=17,w="400",c="#1b2430",a="middle"):
    o.append(f'<text x="{x}" y="{y}" font-size="{fs}" font-weight="{w}" fill="{c}" text-anchor="{a}">{e(t)}</text>')
def ln(p,both=False,dash=False,c="#3b4657"):
    d=' stroke-dasharray="8 6"' if dash else ""; b=' marker-start="url(#a)"' if both else ""
    o.append(f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="2.5"{d}{b} marker-end="url(#a)"/>')
def zone(x,y,w,h,t,f):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{f}" stroke="#c3cad5" stroke-width="2"/>'); txt(x+24,y+36,t,22,"700",a="start")
txt(40,52,"Monitoreo de medidores: componentes",32,"700",a="start")
zone(40,80,1320,520,"Casa (red local)","#f5f7fa")
box(70,170,230,130,"ne","Medidor de luz",["Xtreme DDS5558","pulso: 3200 por kWh"])
o.append('<rect x="430" y="140" width="310" height="200" rx="12" fill="#fff" stroke="#3b4657" stroke-width="2.5"/>'); txt(585,170,"ESP32-CAM",21,"700")
box(450,186,270,60,"pr","Cámara OV3660",fs=18); box(450,262,270,60,"pr","Servidor web",["entrega /foto.jpg"],fs=18)
o.append('<rect x="910" y="140" width="420" height="440" rx="12" fill="#fff" stroke="#3b4657" stroke-width="2.5"/>'); txt(1120,170,"Raspberry Pi 4 (medidores)",21,"700")
box(935,190,370,76,"pr","Programa de captura",["capturar.py, 24 horas"],19)
box(935,298,370,76,"pr","Almacenamiento",["fotos + registro.csv"],19)
box(935,406,370,60,"fu","Lector de números → SQLite",fs=18)
box(935,498,370,66,"ok","Acceso remoto",["SSH + Tailscale"],19)
box(70,430,230,100,"fu","Sensor de luz LDR",["cuenta los pulsos"],19)
box(630,440,190,100,"pr","Router Wi-Fi",["2.4 y 5 GHz"],19)
ln("300,235 424,235"); txt(364,223,"imagen",16)
ln("935,228 830,228 830,292 726,292"); txt(832,214,"pide 1 foto/min",16); txt(822,316,"HTTP",16)
ln("1120,266 1120,292"); ln("1120,374 1120,400",dash=True)
ln("185,300 185,424",dash=True); txt(196,370,"LED PULSE",16,a="start")
ln("300,480 510,480 510,346",dash=True); txt(400,468,"GPIO13",16)
ln("680,346 680,434",both=True); txt(692,393,"solo 2.4 GHz",16,a="start")
ln("826,520 929,520",both=True); txt(864,480,"Wi-Fi",16); txt(864,500,"o cable",16)
zone(40,640,1320,260,"Acceso desde cualquier lugar","#eef3fb")
box(70,715,330,150,"ok","Celular",["Tailscale + Termius","ver y dar órdenes"]); box(560,725,330,130,"ok","Tailscale",["VPN privada y cifrada","no guarda las fotos"])
box(1000,715,330,150,"ok","Portátil Linux",["Claude Code + PlatformIO","programar y administrar"])
ln("725,546 725,719",both=True); txt(738,625,"internet",16,a="start")
ln("406,790 554,790",both=True); txt(480,778,"VPN",16); ln("896,790 994,790",both=True); txt(945,778,"VPN",16)
x=40
for k,t,w in(("ok","Probado",170),("pr","Listo, falta probar en el sitio",350),("fu","Para después",210),("ne","Equipo existente",0)):
    f,s=C[k]; d=' stroke-dasharray="6 4"' if k=="fu" else ""
    o.append(f'<rect x="{x}" y="930" width="34" height="24" rx="5" fill="{f}" stroke="{s}" stroke-width="2.5"{d}/>'); txt(x+44,948,t,18,a="start"); x+=w
open(sys.argv[1],"w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 980" width="1400" height="980" font-family="Inter, Noto Sans, Arial, sans-serif"><title>Componentes del monitoreo de medidores</title><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#3b4657"/></marker></defs><rect width="1400" height="980" fill="#fff"/>'+"\n".join(o)+"</svg>\n")
