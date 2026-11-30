# Tablero de TI en República Dominicana

Parte visual del proyecto (Streamlit + Pandas). Lee los CSV del grupo y muestra
oferta académica, demanda laboral y desempleo juvenil filtrados por área de TI.

## Cómo correrlo

```bash
pip install -r requirements.txt
python data/generar_ejemplo.py      # opcional: crea datos de ejemplo (ya vienen incluidos)
streamlit run app.py
```

Si en `data/` no están los archivos reales, la app usa `data/ejemplo/` y muestra un
aviso amarillo. En cuanto estén los reales, los usa sola.

## Archivos que debe entregar cada quien (carpeta `data/`)

Todos en CSV con encabezados en la primera fila, exactamente con estos nombres.

**`oferta_academica.csv`** (Suriel), una fila por carrera, institución y año:

| area_ti | carrera | institucion | anio | matricula | egresados |
|---|---|---|---|---|---|
| Desarrollo de software | Ingeniería de Software | Institución A | 2023 | 310 | 41 |

**`vacantes.csv`** (Nilfred), una fila por anuncio, **ya sin repetidos**. Las habilidades van
en una sola celda separadas por `;`:

| area_ti | puesto | empresa | fecha | habilidades |
|---|---|---|---|---|
| Ciencia de datos e IA | Analista de Datos | Empresa 5 | 2026-10-14 | Python; SQL; Power BI |

**`desempleo_juvenil.csv`** (Pabel, opcional), una fila por período y grupo de edad:

| periodo | grupo_edad | tasa |
|---|---|---|
| 2024-T1 | 15-24 | 14.2 |

> **Importante:** los nombres de `area_ti` tienen que escribirse **igual** en
> `oferta_academica.csv` y en `vacantes.csv` (mismas mayúsculas y tildes). Si no,
> el filtro por área no va a juntar los dos conjuntos. Pónganse de acuerdo en la
> lista de áreas.

## Qué hace cada pestaña

- **Oferta académica:** evolución anual, matrícula/egresados por carrera y por institución, y tabla por año.
- **Demanda laboral:** puestos y habilidades más pedidos (cuenta anuncios, una vez por anuncio) y la lista de anuncios.
- **Desempleo juvenil:** serie por período y grupo de edad (no depende del filtro de área).
- **Datos y descarga:** botones para bajar en CSV lo que se ve en pantalla, para comparar con los archivos originales.

## Cómo se calcula

- **Matrícula** se muestra del **último año del rango** elegido (sumar varios años contaría a la misma persona más de una vez).
- **Egresados** se **acumulan** en el rango.
- **% de anuncios** = anuncios que mencionan el puesto o la habilidad ÷ anuncios del área seleccionada.

## Estructura

```
app.py            interfaz Streamlit
datos.py          carga y cálculos (solo pandas)
data/             CSV reales (aquí van los de ustedes)
data/ejemplo/     datos inventados para probar
```
