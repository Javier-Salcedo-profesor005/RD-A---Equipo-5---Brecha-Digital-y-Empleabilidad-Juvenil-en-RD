"""Recolector de publicaciones textuales públicas de Vacantes TI - RD.
Ejecutar solo si el acceso automatizado está permitido por el servicio.
No inicia sesión, no sortea restricciones ni recoge correos/teléfonos.
"""
import argparse, re, time, logging
from datetime import date
from pathlib import Path
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup
import pandas as pd
from analisis import BASE, CAMPOS, normalizar

ROOT='https://t.me/s/vacantes_ti_rd'
UA='TI-RD-Academic-Research/1.0'
LOG=logging.getLogger(__name__)

def parsear_pagina(html, captura=None):
    soup=BeautifulSoup(html,'html.parser'); rows=[]; ids=[]
    for msg in soup.select('.tgme_widget_message[data-post]'):
        post=msg.get('data-post',''); num=post.rsplit('/',1)[-1]
        if num.isdigit(): ids.append(int(num))
        body=msg.select_one('.tgme_widget_message_text')
        if body is None: continue
        # Conservar líneas de los mensajes, no separar enlaces dentro de una palabra.
        for br in body.select('br'): br.replace_with('\n')
        txt=body.get_text().strip()
        if not re.search(r'#vacante\b',txt,re.I): continue
        m=re.search(r'(?im)^\s*(.+?)\s+(?:est[aá] solicitando|solicita|busca|est[aá] buscando)\s+(.+?)\s*$',txt)
        if not m: continue
        empresa,titulo=m.group(1).strip(),m.group(2).strip()
        if not titulo or not empresa: continue
        # Guardar solo contenido pertinente; no copiar contactos ni llamadas a aplicar.
        contenido=re.split(r'(?im)^\s*(?:interesados|referidos por|colocar en el|correo de contacto|tel[eé]fono|tambi[eé]n puedes escribir|al aplicar)',txt[m.end():])[0].strip()
        contenido=re.sub(r'(?i)[\w.+-]+@[\w.-]+\.[a-z]{2,}','[omitido]',contenido)
        contenido=re.sub(r'(?<!\d)(?:\+?1[- ]?)?\(?\d{3}\)?[- .]\d{3}[- .]\d{4}(?!\d)','[omitido]',contenido)
        loc=re.search(r'(?im)^\s*[-•]?\s*ubicaci[oó]n\s*:\s*([^\n]+)',contenido)
        mod=re.search(r'(?im)^\s*[-•]?\s*modalidad\s*:\s*([^\n]+)',contenido)
        salary=re.search(r'(?i)RD\$\s*([\d,]+(?:\.\d{1,2})?)\s*(?:mensuales|al mes|/\s*mes)',contenido)
        dt=msg.select_one('time[datetime]'); fecha=dt.get('datetime','')[:10] if dt else ''
        rows.append(dict(zip(CAMPOS,[titulo,empresa,loc.group(1).strip() if loc else '',mod.group(1).strip() if mod else '',fecha,captura or date.today().isoformat(),salary.group(1).replace(',','') if salary else '',contenido,'Vacantes TI - RD (Telegram)',urljoin('https://t.me/',post)])))
    return rows,min(ids) if ids else None

def recopilar(paginas=10,pausa=3):
    if paginas<1 or pausa<2: raise ValueError('Usa al menos una página y una pausa >= 2 segundos.')
    session=requests.Session(); session.headers['User-Agent']=UA
    robots=RobotFileParser(); robots.set_url('https://t.me/robots.txt')
    r=session.get(robots.url,timeout=20)
    if r.status_code==404: robots.parse([])
    else: r.raise_for_status(); robots.parse(r.text.splitlines())
    if not robots.can_fetch(UA,ROOT): raise RuntimeError('robots.txt no permite esta ruta; no se hará scraping.')
    pausa=max(pausa,robots.crawl_delay(UA) or robots.crawl_delay('*') or 0)
    rows=[]; before=None
    for n in range(paginas):
        url=ROOT if before is None else f'{ROOT}?before={before}'
        if not robots.can_fetch(UA,url): raise RuntimeError('Ruta no autorizada por robots.txt.')
        r=session.get(url,timeout=25); r.raise_for_status()
        encontrados, cursor=parsear_pagina(r.text); rows.extend(encontrados)
        LOG.info('Página %s: %s anuncios textuales',n+1,len(encontrados))
        if cursor is None or (before is not None and cursor>=before): break
        before=cursor
        if n+1<paginas: time.sleep(pausa)
    return pd.DataFrame(rows,columns=CAMPOS)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--paginas',type=int,default=10); p.add_argument('--pausa',type=float,default=3); p.add_argument('--salida',type=Path,default=BASE/'datos/vacantes_raw.csv'); args=p.parse_args()
    logging.basicConfig(level=logging.INFO,format='%(message)s')
    nuevos=recopilar(args.paginas,args.pausa)
    if nuevos.empty: raise SystemExit('Sin anuncios extraídos; no se modificó el CSV.')
    anteriores=pd.read_csv(args.salida,dtype=str,keep_default_na=False) if args.salida.exists() else pd.DataFrame(columns=CAMPOS)
    # Nuevas observaciones tienen prioridad (pueden completar fecha y descripción).
    total=pd.concat([nuevos,anteriores],ignore_index=True).drop_duplicates('url',keep='first')
    args.salida.parent.mkdir(parents=True,exist_ok=True); total.to_csv(args.salida,index=False,encoding='utf-8-sig'); print(f'{len(total)} publicaciones acumuladas, antes de deduplicar republicaciones.')

if __name__=='__main__': main()
