# Empleabilidad juvenil y demanda TI — módulo de análisis

Parte asignada a Nil: ingesta de anuncios, ETL, deduplicación, clasificación y rankings con Pandas. El dashboard final y el informe son responsabilidad de los demás integrantes.

## Instalación y ejecución
Python 3.10+; desde esta carpeta:

```sh
python -m pip install -r requirements.txt
python analisis.py
python -m unittest -v
```
No necesita internet para analizar la muestra incluida. Para ampliar el dataset, si el servicio permite acceso automatizado:

```sh
python scraper.py --paginas 20 --pausa 3
python analisis.py
```
El extractor usa HTML público del canal Vacantes TI - RD, comprueba robots.txt, pagina con `before`, omite publicaciones sin texto/formato reconocido, y conserva los datos previos por URL. No usa cuentas, proxies ni mecanismos para eludir límites. Si falla la petición, no reemplaza el CSV. **No se pudo ejecutar contra la web en este entorno (DNS sin acceso); se probó el parser con HTML de prueba.** Antes de ejecutarlo, comprobar también términos de uso. El número de páginas no garantiza un número de anuncios. Enlace Laboral y Trabajos Diarios fueron consultados manualmente mediante búsqueda web, no por el extractor.

## Archivos
- `datos/vacantes_raw.csv`: muestra inicial de anuncios reales transcritos/normalizados, con URL individual y fecha de consulta (28/11/2026). Las descripciones son resúmenes de requisitos visibles, no texto íntegro. No se incluyen datos de contacto. Fecha de publicación vacía cuando no se pudo confirmar; la fecha de captura no la sustituye.
- `datos/datos_matricula_TI.csv`: archivo entregado por el equipo, intacto. 2015–2024, fuente declarada MESCyT; no se verificaron cifras originales ni fechas de apertura de carreras.
- `analisis.py`: funciones importables, reglas de clasificación y diccionario de habilidades. Ejecutarlo genera CSV y JSON en `resultados/`.
- `test_analisis.py`: pruebas unitarias con muestra fija y HTML simulado (solo para pruebas, no datos de resultados).
- `ejemplo_streamlit.py`: ejemplo mínimo de integración, no dashboard final. `python -m pip install streamlit` y `streamlit run ejemplo_streamlit.py` (no ejecutado en este entorno).

## Contrato para Lana (Streamlit)

```python
from analisis import (cargar_vacantes, procesar, deduplicar, filtrar,
                      ranking_puestos, ranking_habilidades, frecuencia,
                      cargar_academico, comparar_composicion)
vacantes, auditoria = deduplicar(procesar(cargar_vacantes()))
seleccion = filtrar(vacantes, categoria='Ciberseguridad')
puestos = ranking_puestos(seleccion)
habilidades = ranking_habilidades(seleccion)
areas = frecuencia(vacantes, 'categoria')
academico = cargar_academico()
comparacion = comparar_composicion(vacantes, academico, 2024)
```
Los filtros aceptan valores individuales o listas. `anio` usa fecha de publicación confirmada; no se asignan fechas ficticias. `ubicacion` es ubicación declarada, no provincia geocodificada; remoto no equivale a una provincia. Las habilidades en memoria son listas; en el CSV procesado son texto separado por punto y coma. El ranking cuenta cada habilidad una sola vez por anuncio y divide por todos los anuncios filtrados; los porcentajes de habilidades pueden sumar más de 100. La falta de una mención no prueba que la habilidad no sea requerida. Roles y categorías se asignan por reglas de título, sujetas a revisión. Las familias de puestos son más específicas que las cuatro categorías; `titulos_originales.csv` conserva el detalle.

## Metodología y limitaciones para Pabel
- Unidad de análisis: anuncio de empleo, no plazas, contrataciones ni personas. Una publicación puede ofrecer varias plazas. Una republicación probable se elimina y conserva su URL en la auditoría. La heurística no detecta todos los duplicados ni prueba que dos anuncios sean la misma plaza. Revisar casos manualmente.
- Las cuatro áreas coinciden con el CSV académico. DevOps/cloud se agrupan en Infraestructura y Redes; DevSecOps en Ciberseguridad; QA en Desarrollo; DBA/ETL en Datos. Son decisiones operativas, no clasificación oficial. Los no clasificables se conservan aparte.
- La muestra es pequeña, de conveniencia, con sesgo por portal y fecha. Algunos anuncios tienen solamente título o resumen. Las habilidades son menciones detectadas, no un ranking representativo nacional. Salario promedio solo entre anuncios con salario mensual DOP visible, informar el tamaño de muestra; no imputar ceros.
- Comparación de composición: proporción de anuncios por área menos proporción de egresados por área del año académico seleccionado, en puntos porcentuales. No dividir vacantes actuales entre egresados históricos para estimar absorción. No hay serie histórica de demanda 2015–2026; no se estima desempleo, causalidad, ni déficit nacional. Para ello se requieren series comparables de demanda y empleo; para absorción, datos de contratación/seguimiento de egresados.
- `total_estudiantes` del CSV académico se repite por carrera; no sumarlo como si fueran personas distintas. `tasa_egreso%` no es tasa de graduación por cohorte. Los años 2025–2026 no están en el archivo entregado.

## Fuentes de anuncios consultadas
- https://t.me/s/vacantes_ti_rd/ — canal público, URLs individuales en CSV.
- https://enlacelaboralrd.com/empleos/tecnologia — agregador; fechas de publicación corresponden al portal.
- https://do.trabajosdiarios.com/ofertas-trabajo/de-asistente-de-ingenieria?categoria=1&page=2 — portal, URL individual en CSV.

La publicación original de cada empleador y su vigencia pueden cambiar; no se confirmó cada anuncio con el empleador. No presentar la muestra como censo nacional. Ampliar a cientos de anuncios con una ventana temporal explícita antes de concluir tendencias.
