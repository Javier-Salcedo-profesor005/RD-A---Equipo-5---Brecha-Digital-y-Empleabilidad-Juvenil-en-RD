"""Motor de análisis de anuncios TI. No requiere Streamlit ni conexión a internet."""
from pathlib import Path
import re, unicodedata, json
from urllib.parse import urlsplit
import pandas as pd

BASE = Path(__file__).resolve().parent
SOFTWARE='Desarrollo de Software'; REDES='Infraestructura y Redes'
DATOS='Datos e Inteligencia Artificial'; SEG='Ciberseguridad'; OTROS='Sin clasificar'
CAMPOS=['titulo','empresa','ubicacion','modalidad','fecha_publicacion','fecha_captura','salario_mensual_dop','descripcion','fuente','url']

def normalizar(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',str(s).lower()) if not unicodedata.combining(c)).strip()

def clave(s):
    return re.sub(r'[^a-z0-9]+',' ',normalizar(s)).strip()

def empresa_clave(s):
    return re.sub(r'\s+(s r l|s a s|srl|sas|sa)$','',clave(s))

# Se evalúa el título, no los requisitos académicos: un programador no pasa a ser
# especialista en seguridad solo porque le pidan conocimientos de seguridad.
REGLAS=[(SEG,r'ciberseguridad|cybersecurity|security engineer|seguridad de la informacion|riesgos? ciberneticos?|riesgo tecnologico|devsecops'),
 (DATOS,r'\bdatos\b|\bdata\b|inteligencia de negocio|business intelligence|\bbi\b|\betl\b|base de datos|database|machine learning'),
 (REDES,r'soporte|help desk|infraestructura|\bredes\b|network|cloud|devops|telecomunic|cableado|administrador/a? de sistemas|operaciones y monitoreo ti|\bsre\b'),
 (SOFTWARE,r'desarroll|developer|programador|software|full.?stack|frontend|backend|\bqa\b|tester|automatizacion|interoperabilidad|integracion|arquitecto/a? de aplicaciones')]

def clasificar(titulo):
    t=normalizar(titulo)
    return next((cat for cat,pat in REGLAS if re.search(pat,t)),OTROS)

# Alias explícitos; se cuentan anuncios, no repeticiones de una palabra.
SKILLS={
 'Python':r'\bpython\b','Java':r'\bjava\b','JavaScript':r'\bjavascript\b|\bjs\b','TypeScript':r'\btypescript\b',
 'C#':r'(?<!\w)c\#|\bc sharp\b','.NET':r'(?<!\w)\.?net\b|asp\.net|vb\.net','VB.NET':r'vb\.net',
 'Node.js':r'\bnode\.?js\b|\bnode\.js\b','React':r'\breact(?:js)?\b','Angular':r'\bangular(?:js)?\b',
 'HTML':r'\bhtml5?\b','CSS':r'\bcss3?\b','SQL':r'\bsql\b|\bt-sql\b','SQL Server':r'\bsql server\b',
 'MySQL':r'\bmysql\b','PostgreSQL':r'\bpostgres(?:ql)?\b','Oracle':r'\boracle\b','SAP HANA':r'\bsap hana\b',
 'Power BI':r'\bpower\s?bi\b','Excel':r'\bexcel\b','ETL':r'\betl\b','DataStage':r'\bdatastage\b','Oracle ODI':r'\boracle odi\b',
 'Git':r'\bgit\b','APIs REST':r'\bapis? rest\b|\brestful\b','Docker':r'\bdocker\b','Kubernetes':r'\bkubernetes\b|\bk8s\b|\baks\b',
 'Azure':r'\bazure\b','AWS':r'\baws\b','Cloud':r'\bcloud\b|\bnube\b','CI/CD':r'\bci\s*/\s*cd\b',
 'Linux':r'\blinux\b','Windows Server':r'\bwindows server\b','Active Directory':r'\bactive directory\b',
 'Microsoft 365':r'\bmicrosoft 365\b|\boffice 365\b','PowerShell':r'\bpowershell\b','Bash':r'\bbash\b',
 'TCP/IP':r'\btcp/ip\b','DNS':r'\bdns\b','DHCP':r'\bdhcp\b','VPN':r'\bvpn\b','Redes LAN/WAN':r'\b(?:lan|wan|wlan)\b',
 'Firewalls':r'\bfirewalls?\b','Fortinet':r'\bfortinet\b|\bfortigate\b','SIEM':r'\bsiem\b','EDR/XDR':r'\b(?:edr|xdr)\b',
 'ISO 27001':r'\biso\s*27001\b','ISO 22301':r'\biso\s*22301\b','Security+':r'\bsecurity\+','CEH':r'\bceh\b',
 'Inglés':r'\b(?:ingles|english|bilingue)\b','QA / pruebas':r'\bqa\b|\btesting\b|\bpruebas (?:manuales|automatizadas)\b',
 'OpenShift':r'\bopenshift\b','Quarkus':r'\bquarkus\b','Android':r'\bandroid\b','Virtualización':r'\bvirtualizacion\b|\bvmware\b',
 'Soporte técnico':r'\bsoporte (?:tecnico|ti|it)\b|\bhelp desk\b','Ciberseguridad':r'\bciberseguridad\b|\bcybersecurity\b',
 'Modelado de datos':r'\bmodelado de datos\b','Gestión de incidentes':r'\bgestion de incidentes\b','NORTIC':r'\bnortic\b'}

def habilidades(texto):
    t=normalizar(texto)
    return [nombre for nombre,pat in SKILLS.items() if re.search(pat,t)]

def cargar_vacantes(ruta=BASE/'datos/vacantes_raw.csv'):
    df=pd.read_csv(ruta, dtype=str, keep_default_na=False)
    faltan=set(CAMPOS)-set(df.columns)
    if faltan: raise ValueError(f'Columnas faltantes: {faltan}')
    return df

def procesar(df):
    d=df.copy().fillna('')
    for c in CAMPOS: d[c]=d[c].astype(str).str.strip()
    d=d[(d.titulo!='') & (d.url!='')].copy()
    d['fecha_publicacion']=pd.to_datetime(d.fecha_publicacion,errors='coerce')
    d['fecha_captura']=pd.to_datetime(d.fecha_captura,errors='coerce')
    d['salario_mensual_dop']=pd.to_numeric(d.salario_mensual_dop,errors='coerce')
    d.loc[d.salario_mensual_dop<=0,'salario_mensual_dop']=float('nan')
    d['categoria']=d.titulo.map(clasificar)
    d['habilidades']=[habilidades(t+' '+x) for t,x in zip(d.titulo,d.descripcion)]
    d['anio']=d.fecha_publicacion.dt.year.astype('Int64')
    d['mes']=d.fecha_publicacion.dt.to_period('M').astype('string')
    d.loc[d.fecha_publicacion.isna(),'mes']=pd.NA
    d['ubicacion']=d.ubicacion.replace('', 'No especificada')
    d['modalidad']=d.modalidad.replace('', 'No especificada')
    return d

def url_clave(u):
    x=urlsplit(u); return x.netloc.lower()+x.path.rstrip('/')

def deduplicar(d, ventana_dias=30):
    """Primero URL; después empresa+título, con ubicación compatible y fechas cercanas.
    Sin fecha, exige misma ubicación y descripción normalizada idéntica o similitud alta.
    Conserva un anuncio, audita las exclusiones. No deduplica empresas confidenciales por título."""
    from difflib import SequenceMatcher
    orden=d.assign(_calidad=d.descripcion.str.len()+d.salario_mensual_dop.notna()*100).sort_values('_calidad',ascending=False)
    vistos={}; grupos={}; keep=[]; audit=[]
    for i,r in orden.iterrows():
        u=url_clave(r.url); e=empresa_clave(r.empresa); t=clave(r.titulo)
        grupo=(e,t); anterior=vistos.get(u); motivo='URL repetida'
        if anterior is None and e not in ('','confidencial','empresa confidencial','no especificada'):
            for j in grupos.get(grupo,[]):
                a=orden.loc[j]; loc1=clave(r.ubicacion); loc2=clave(a.ubicacion)
                if loc1!=loc2 and 'no especificada' not in (loc1,loc2): continue
                fechas=pd.notna(r.fecha_publicacion) and pd.notna(a.fecha_publicacion)
                if fechas and abs((r.fecha_publicacion-a.fecha_publicacion).days)>ventana_dias: continue
                sim=SequenceMatcher(None,clave(r.descripcion),clave(a.descripcion)).ratio()
                if sim>=.82 and (fechas or loc1==loc2) and min(len(r.descripcion),len(a.descripcion))>=25:
                    anterior=j; motivo='Empresa + título + descripción similar'; break
        if anterior is not None:
            audit.append({'url_descartada':r.url,'url_conservada':orden.loc[anterior,'url'],'motivo':motivo,'titulo':r.titulo})
            vistos[u]=anterior; continue
        keep.append(i); vistos[u]=i; grupos.setdefault(grupo,[]).append(i)
    return orden.loc[keep].drop(columns='_calidad').reset_index(drop=True),pd.DataFrame(audit,columns=['url_descartada','url_conservada','motivo','titulo'])

def filtrar(d, categoria=None, ubicacion=None, anio=None, modalidad=None):
    x=d.copy()
    for col,val in [('categoria',categoria),('ubicacion',ubicacion),('anio',anio),('modalidad',modalidad)]:
        if val is not None and val!='Todas': x=x[x[col].isin(val if isinstance(val,(list,tuple,set)) else [val])]
    return x

def frecuencia(d,col):
    f=d[col].value_counts().rename_axis(col).reset_index(name='anuncios')
    f['porcentaje']=(f.anuncios/len(d)*100).round(2) if len(d) else 0
    return f

ROLES=[('Desarrollo de software',r'desarroll|developer|programador|full.?stack'),('Soporte técnico',r'soporte|help desk'),('Administración de bases de datos',r'administrador/a? de base de datos|database administrator'),('Analítica de datos / BI',r'analista de datos|data analyst|data specialist|inteligencia de negocio'),('QA / pruebas',r'\bqa\b|tester|test engineer'),('DevOps / Cloud',r'devops|cloud'),('Ciberseguridad',r'ciberseguridad|security engineer|riesgo tecnologico|devsecops'),('Ingeniería de datos / ETL',r'\betl\b'),('Administración e infraestructura TI',r'infraestructura|administrador/a? de sistemas|operaciones y monitoreo')]

def rol(titulo):
    t=normalizar(titulo)
    # Roles específicos antes que familias genéricas.
    for i in [7,6,5,4,2,3,1,8,0]:
        nombre,pat=ROLES[i]
        if re.search(pat,t): return nombre
    return 'Otros roles TI'

def ranking_puestos(d):
    x=d.copy(); x['puesto']=x.titulo.map(rol)
    return frecuencia(x,'puesto')

def ranking_habilidades(d):
    x=d[['habilidades']].explode('habilidades').dropna()
    f=x.habilidades.value_counts().rename_axis('habilidad').reset_index(name='anuncios')
    f['porcentaje']=(f.anuncios/len(d)*100).round(2) if len(d) else 0
    return f

def salarios(d):
    return d.groupby('categoria',as_index=False).salario_mensual_dop.agg(anuncios_con_salario='count',salario_promedio='mean',salario_mediano='median',minimo='min',maximo='max')

def cargar_academico(ruta=BASE/'datos/datos_matricula_TI.csv'):
    d=pd.read_csv(ruta); d=d.rename(columns={'año':'anio'})
    return d

def resumen_academico(d):
    return d.groupby(['anio','categoria'],as_index=False)[['matriculados','egresados']].sum()

def comparar_composicion(v,a,anio_academico=None):
    """Comparación descriptiva de porcentajes, NO tasa de absorción ni déficit de personas."""
    anio_academico=int(a.anio.max()) if anio_academico is None else anio_academico
    x=a[a.anio==anio_academico].groupby('categoria').egresados.sum().rename('egresados').to_frame()
    y=v[v.categoria.isin(a.categoria.unique())].groupby('categoria').size().rename('anuncios')
    z=x.join(y,how='outer').fillna(0).reset_index()
    z['anio_academico']=anio_academico
    z['pct_egresados']=(100*z.egresados/z.egresados.sum()).round(2) if z.egresados.sum() else float('nan')
    z['pct_anuncios']=(100*z.anuncios/z.anuncios.sum()).round(2) if z.anuncios.sum() else float('nan')
    z['diferencia_pp']=(z.pct_anuncios-z.pct_egresados).round(2)
    return z

def ejecutar(ruta=BASE/'datos/vacantes_raw.csv',salida=BASE/'resultados'):
    salida=Path(salida); salida.mkdir(parents=True,exist_ok=True)
    raw=cargar_vacantes(ruta); procesadas=procesar(raw); d,audit=deduplicar(procesadas); acad=cargar_academico()
    tablas={'vacantes_limpias':d.assign(habilidades=d.habilidades.map(lambda h:'; '.join(h))), 'duplicados':audit,
    'puestos':ranking_puestos(d),'titulos_originales':frecuencia(d,'titulo'),'habilidades':ranking_habilidades(d),'categorias':frecuencia(d,'categoria'),
    'ubicaciones':frecuencia(d,'ubicacion'),'salarios':salarios(d),'academico_anual':resumen_academico(acad),
    'comparacion_composicion':comparar_composicion(d,acad)}
    for nombre,tabla in tablas.items(): tabla.to_csv(salida/f'{nombre}.csv',index=False,encoding='utf-8-sig')
    resumen={'anuncios_recopilados':len(raw),'registros_invalidos':len(raw)-len(procesadas),'duplicados':len(audit),'anuncios_unicos':len(d),
    'sin_categoria':int((d.categoria==OTROS).sum()),'sin_fecha_publicacion':int(d.fecha_publicacion.isna().sum()),
    'con_salario':int(d.salario_mensual_dop.notna().sum()),'sin_habilidades_detectadas':int(d.habilidades.map(len).eq(0).sum())}
    (salida/'resumen.json').write_text(json.dumps(resumen,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(resumen,ensure_ascii=False,indent=2)); return d

if __name__=='__main__': ejecutar()
