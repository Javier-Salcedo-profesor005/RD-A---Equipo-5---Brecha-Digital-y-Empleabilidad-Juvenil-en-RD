"""Carga y cálculos del tablero (solo pandas, sin Streamlit).

Aquí vive toda la lógica de datos para que se pueda probar aparte de la
interfaz. Si el CSV de alguien del grupo cambia de columnas, el único
lugar que hay que tocar es la sección CONFIGURACIÓN.
"""
from pathlib import Path

import pandas as pd

# ----------------------------------------------------------------------
# CONFIGURACIÓN
# ----------------------------------------------------------------------
DATA_DIR = Path(__file__).parent / "data"
EJEMPLO_DIR = DATA_DIR / "ejemplo"

ARCHIVO_OFERTA = "oferta_academica.csv"      # Suriel
ARCHIVO_VACANTES = "vacantes.csv"            # Nilfred
ARCHIVO_DESEMPLEO = "desempleo_juvenil.csv"  # Pabel (opcional)

COLS_OFERTA = ["area_ti", "carrera", "institucion", "anio", "matricula", "egresados"]
COLS_VACANTES = ["area_ti", "puesto", "empresa", "fecha", "habilidades"]
COLS_DESEMPLEO = ["periodo", "grupo_edad", "tasa"]

INDICADORES = {"matricula": "Matrícula", "egresados": "Egresados"}


# ----------------------------------------------------------------------
# CARGA
# ----------------------------------------------------------------------
def carpeta_datos():
    """Devuelve (carpeta, es_ejemplo). Usa data/ si están los dos archivos
    principales; si no, cae a los datos de ejemplo."""
    if (DATA_DIR / ARCHIVO_OFERTA).exists() and (DATA_DIR / ARCHIVO_VACANTES).exists():
        return DATA_DIR, False
    return EJEMPLO_DIR, True


def _leer(path, columnas):
    if not Path(path).exists():
        raise FileNotFoundError(f"No encuentro el archivo {path}")
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = [c.strip().lower() for c in df.columns]
    faltan = [c for c in columnas if c not in df.columns]
    if faltan:
        raise ValueError(
            f"A {Path(path).name} le faltan estas columnas: {', '.join(faltan)}. "
            f"Columnas esperadas: {', '.join(columnas)}."
        )
    return df


def _limpiar_texto(df, columnas):
    for c in columnas:
        df[c] = df[c].astype("string").str.strip()
    return df


def cargar_oferta(path):
    df = _leer(path, COLS_OFERTA)
    df = _limpiar_texto(df, ["area_ti", "carrera", "institucion"])
    for c in ["anio", "matricula", "egresados"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["area_ti", "carrera", "institucion", "anio"])
    df["anio"] = df["anio"].astype(int)
    df["matricula"] = df["matricula"].fillna(0).astype(int)
    df["egresados"] = df["egresados"].fillna(0).astype(int)
    return df.reset_index(drop=True)


def cargar_vacantes(path):
    df = _leer(path, COLS_VACANTES)
    df = _limpiar_texto(df, ["area_ti", "puesto", "empresa"])
    df["habilidades"] = df["habilidades"].fillna("").astype("string")
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    df = df.dropna(subset=["area_ti", "puesto"])
    return df.reset_index(drop=True)


def cargar_desempleo(path):
    """Archivo opcional: devuelve None si todavía no existe."""
    if not Path(path).exists():
        return None
    df = _leer(path, COLS_DESEMPLEO)
    df = _limpiar_texto(df, ["periodo", "grupo_edad"])
    df["tasa"] = pd.to_numeric(df["tasa"], errors="coerce")
    df = df.dropna(subset=["periodo", "grupo_edad", "tasa"])
    return df.sort_values(["periodo", "grupo_edad"]).reset_index(drop=True)


# ----------------------------------------------------------------------
# OFERTA ACADÉMICA
# ----------------------------------------------------------------------
def filtrar_oferta(df, area=None, instituciones=None, anios=None):
    out = df
    if area:
        out = out[out["area_ti"] == area]
    if instituciones is not None:
        out = out[out["institucion"].isin(instituciones)]
    if anios is not None:
        out = out[(out["anio"] >= anios[0]) & (out["anio"] <= anios[1])]
    return out


def resumen_oferta(df):
    """Matrícula del último año del rango y egresados acumulados del rango."""
    if df.empty:
        return {"anio": None, "matricula": 0, "egresados": 0}
    ultimo = int(df["anio"].max())
    return {
        "anio": ultimo,
        "matricula": int(df.loc[df["anio"] == ultimo, "matricula"].sum()),
        "egresados": int(df["egresados"].sum()),
    }


def serie_anual(df):
    """Matrícula y egresados por año, en formato largo para graficar."""
    por_anio = df.groupby("anio")[["matricula", "egresados"]].sum().reset_index()
    largo = por_anio.melt(id_vars="anio", var_name="indicador", value_name="valor")
    largo["indicador"] = largo["indicador"].map(INDICADORES)
    return largo.sort_values(["indicador", "anio"]).reset_index(drop=True)


def por_categoria(df, columna, indicador):
    """Matrícula: se toma el último año del rango (sumar años contaría dos
    veces a la misma persona). Egresados: se acumulan todos los años."""
    if df.empty:
        return pd.DataFrame(columns=[columna, "valor"])
    if indicador == "matricula":
        base = df[df["anio"] == df["anio"].max()]
    else:
        base = df
    out = base.groupby(columna)[indicador].sum().reset_index(name="valor")
    return out.sort_values("valor", ascending=False).reset_index(drop=True)


def tabla_pivot(df, valor):
    """Carrera + institución en filas, años en columnas."""
    if df.empty:
        return pd.DataFrame()
    t = df.pivot_table(
        index=["carrera", "institucion"],
        columns="anio",
        values=valor,
        aggfunc="sum",
        fill_value=0,
    ).reset_index()
    t.columns = [str(c) for c in t.columns]
    return t


# ----------------------------------------------------------------------
# DEMANDA LABORAL
# ----------------------------------------------------------------------
def filtrar_vacantes(df, area=None):
    return df[df["area_ti"] == area] if area else df


def puestos_frecuentes(v, n=10):
    vacia = pd.DataFrame(columns=["puesto", "anuncios", "porcentaje"])
    if v.empty:
        return vacia
    cont = v.groupby("puesto").size().sort_values(ascending=False).head(n)
    out = cont.reset_index(name="anuncios")
    out["porcentaje"] = (out["anuncios"] / len(v) * 100).round(1)
    return out


def habilidades_frecuentes(v, n=15):
    """Cuenta en cuántos anuncios aparece cada habilidad (una vez por
    anuncio, sin distinguir mayúsculas). Las habilidades vienen separadas
    por ; , o | dentro de la columna 'habilidades'."""
    vacia = pd.DataFrame(columns=["habilidad", "anuncios", "porcentaje"])
    if v.empty:
        return vacia
    s = v[["habilidades"]].copy().reset_index(drop=True)
    s["_id"] = s.index
    s["habilidad"] = s["habilidades"].str.split(r"[;,|]", regex=True)
    s = s.explode("habilidad")
    s["habilidad"] = s["habilidad"].fillna("").astype(str).str.strip()
    s = s[s["habilidad"] != ""]
    if s.empty:
        return vacia
    s["clave"] = s["habilidad"].str.lower()
    s = s.drop_duplicates(["_id", "clave"])
    nombre = s.groupby("clave")["habilidad"].agg(lambda x: x.value_counts().index[0])
    cont = s.groupby("clave").size().sort_values(ascending=False).head(n)
    out = pd.DataFrame({"habilidad": nombre.reindex(cont.index).values,
                        "anuncios": cont.values})
    out["porcentaje"] = (out["anuncios"] / len(v) * 100).round(1)
    return out
