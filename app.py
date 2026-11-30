"""Tablero de TI en República Dominicana (parte visual).

Ejecutar:  streamlit run app.py
"""
import altair as alt
import streamlit as st

import datos as d

st.set_page_config(page_title="TI en República Dominicana", page_icon="📊", layout="wide")

TODAS = "Todas las áreas"
ETIQUETAS_INDICADOR = {
    "Matrícula (último año del rango)": "matricula",
    "Egresados (acumulado del rango)": "egresados",
}


# ----------------------------------------------------------------------
# Datos
# ----------------------------------------------------------------------
@st.cache_data(show_spinner="Cargando datos…")
def cargar():
    carpeta, es_ejemplo = d.carpeta_datos()
    oferta = d.cargar_oferta(carpeta / d.ARCHIVO_OFERTA)
    vacantes = d.cargar_vacantes(carpeta / d.ARCHIVO_VACANTES)
    desempleo = d.cargar_desempleo(carpeta / d.ARCHIVO_DESEMPLEO)
    return oferta, vacantes, desempleo, es_ejemplo, str(carpeta)


try:
    oferta, vacantes, desempleo, es_ejemplo, carpeta = cargar()
except (FileNotFoundError, ValueError) as error:
    st.error(f"No pude cargar los datos: {error}")
    st.stop()


# ----------------------------------------------------------------------
# Gráficas
# ----------------------------------------------------------------------
def barras(df, categoria, valor, titulo_x):
    alto = max(160, 30 * len(df) + 40)
    return (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X(f"{valor}:Q", title=titulo_x),
            y=alt.Y(f"{categoria}:N", sort="-x", title=None,
                    axis=alt.Axis(labelLimit=280)),
            tooltip=[alt.Tooltip(f"{categoria}:N", title="Nombre"),
                     alt.Tooltip(f"{valor}:Q", title=titulo_x)],
        )
        .properties(height=alto, width="container")
    )


def lineas(df, x, y, color, titulo_x, titulo_y):
    return (
        alt.Chart(df)
        .mark_line(point=True)
        .encode(
            x=alt.X(f"{x}:O", sort=None, title=titulo_x, axis=alt.Axis(labelAngle=0)),
            y=alt.Y(f"{y}:Q", title=titulo_y),
            color=alt.Color(f"{color}:N", title=None),
            tooltip=[alt.Tooltip(f"{x}:O", title=titulo_x),
                     alt.Tooltip(f"{color}:N", title="Serie"),
                     alt.Tooltip(f"{y}:Q", title=titulo_y)],
        )
        .properties(height=320, width="container")
    )


# ----------------------------------------------------------------------
# Filtros (barra lateral)
# ----------------------------------------------------------------------
st.sidebar.header("Filtros")

areas = sorted(set(oferta["area_ti"]) | set(vacantes["area_ti"]))
area_sel = st.sidebar.selectbox("Área de TI", [TODAS] + areas)
area = None if area_sel == TODAS else area_sel

anio_min, anio_max = int(oferta["anio"].min()), int(oferta["anio"].max())
if anio_min < anio_max:
    rango = st.sidebar.slider("Años", anio_min, anio_max, (anio_min, anio_max))
else:
    rango = (anio_min, anio_max)
    st.sidebar.caption(f"Año disponible: {anio_min}")

opciones_inst = sorted(d.filtrar_oferta(oferta, area=area)["institucion"].unique())
instituciones = st.sidebar.multiselect("Institución", opciones_inst, default=opciones_inst)

of = d.filtrar_oferta(oferta, area, instituciones, rango)
vf = d.filtrar_vacantes(vacantes, area)

puestos = d.puestos_frecuentes(vf, n=10)
resumen = d.resumen_oferta(of)


# ----------------------------------------------------------------------
# Encabezado
# ----------------------------------------------------------------------
st.title("📊 Tecnología de la información en República Dominicana")
st.caption("Oferta académica, demanda laboral y desempleo juvenil, por área de TI.")

if es_ejemplo:
    st.warning(
        "Estás viendo **datos de ejemplo inventados** (carpeta `data/ejemplo`). "
        "Cuando estén `data/oferta_academica.csv` y `data/vacantes.csv` con los datos "
        "reales, el tablero los usa automáticamente."
    )

if not instituciones:
    st.warning("Selecciona al menos una institución en la barra lateral.")

k1, k2, k3, k4 = st.columns(4)
k1.metric(f"Matrícula {resumen['anio'] or ''}".strip(), f"{resumen['matricula']:,}")
k2.metric("Egresados (rango)", f"{resumen['egresados']:,}")
k3.metric("Anuncios únicos", f"{len(vf):,}")
k4.metric("Puesto más pedido", puestos["puesto"].iloc[0] if not puestos.empty else "—")

tab_oferta, tab_demanda, tab_desempleo, tab_datos = st.tabs(
    ["🎓 Oferta académica", "💼 Demanda laboral", "📉 Desempleo juvenil", "🗂️ Datos y descarga"]
)

# ----------------------------------------------------------------------
# Oferta académica
# ----------------------------------------------------------------------
with tab_oferta:
    if of.empty:
        st.info("No hay datos de oferta académica con estos filtros.")
    else:
        st.subheader("Evolución por año")
        st.altair_chart(
            lineas(d.serie_anual(of), "anio", "valor", "indicador", "Año", "Personas"))

        etiqueta = st.radio("Indicador", list(ETIQUETAS_INDICADOR), horizontal=True)
        indicador = ETIQUETAS_INDICADOR[etiqueta]

        izq, der = st.columns(2)
        with izq:
            st.subheader("Por carrera")
            st.altair_chart(barras(d.por_categoria(of, "carrera", indicador),
                                   "carrera", "valor", "Personas"))
        with der:
            st.subheader("Por institución")
            st.altair_chart(barras(d.por_categoria(of, "institucion", indicador),
                                   "institucion", "valor", "Personas"))

        st.subheader("Detalle por carrera, institución y año")
        etiquetas_tabla = {v: k for k, v in d.INDICADORES.items()}  # "Matrícula" -> "matricula"
        tabla_ind = st.radio("Mostrar", list(etiquetas_tabla), horizontal=True,
                             key="tabla_ind")
        st.dataframe(d.tabla_pivot(of, etiquetas_tabla[tabla_ind]), hide_index=True)

# ----------------------------------------------------------------------
# Demanda laboral
# ----------------------------------------------------------------------
with tab_demanda:
    if vf.empty:
        st.info("No hay vacantes para esta área.")
    else:
        n = st.slider("Cantidad de resultados a mostrar", 5, 20, 10)
        puestos_n = d.puestos_frecuentes(vf, n)
        habil_n = d.habilidades_frecuentes(vf, n)

        izq, der = st.columns(2)
        with izq:
            st.subheader("Puestos más pedidos")
            st.altair_chart(barras(puestos_n, "puesto", "anuncios", "Anuncios"))
        with der:
            st.subheader("Habilidades más pedidas")
            if habil_n.empty:
                st.info("Los anuncios no traen habilidades registradas.")
            else:
                st.altair_chart(barras(habil_n, "habilidad", "anuncios", "Anuncios"))

        col_pct = st.column_config.ProgressColumn(
            "% de anuncios", format="%.1f%%", min_value=0, max_value=100)
        t1, t2 = st.columns(2)
        t1.dataframe(puestos_n, hide_index=True, column_config={"porcentaje": col_pct})
        t2.dataframe(habil_n, hide_index=True, column_config={"porcentaje": col_pct})

        with st.expander("Ver los anuncios"):
            st.dataframe(vf, hide_index=True)

# ----------------------------------------------------------------------
# Desempleo juvenil
# ----------------------------------------------------------------------
with tab_desempleo:
    if desempleo is None:
        st.info(
            f"Todavía no hay `data/{d.ARCHIVO_DESEMPLEO}`. "
            f"Columnas esperadas: {', '.join(d.COLS_DESEMPLEO)}."
        )
    else:
        st.caption("Esta pestaña no cambia con el filtro de área: el desempleo juvenil "
                   "es nacional.")
        st.altair_chart(lineas(desempleo, "periodo", "tasa", "grupo_edad",
                               "Período", "Tasa de desempleo (%)"))
        st.dataframe(desempleo, hide_index=True)

# ----------------------------------------------------------------------
# Datos y descarga (para comparar pantalla vs. archivos originales)
# ----------------------------------------------------------------------
with tab_datos:
    st.write(f"Carpeta de datos en uso: `{carpeta}`")
    st.write(f"Filtros actuales → área: **{area_sel}**, años: **{rango[0]}–{rango[1]}**, "
             f"instituciones: **{len(instituciones)}** de {len(opciones_inst)}.")

    def csv(df):
        return df.to_csv(index=False).encode("utf-8-sig")

    c1, c2, c3 = st.columns(3)
    c1.download_button("Oferta filtrada (CSV)", csv(of), "oferta_filtrada.csv", "text/csv")
    c2.download_button("Puestos frecuentes (CSV)",
                       csv(d.puestos_frecuentes(vf, 1000)), "puestos.csv", "text/csv")
    c3.download_button("Habilidades frecuentes (CSV)",
                       csv(d.habilidades_frecuentes(vf, 1000)), "habilidades.csv", "text/csv")
