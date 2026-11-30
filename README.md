# Brecha digital y empleabilidad juvenil en RD
Equipo 5 · Aula RD-A · Samsung Innovation Campus 2026

## Planteamiento
Un joven que se interesa por la tecnología encuentra estadísticas educativas y anuncios de empleo en lugares distintos. El tablero permite elegir un área y explorar cuatro carreras seleccionadas, los anuncios clasificados en esa área y las habilidades que mencionan. Las tasas nacionales de desocupación juvenil aportan contexto.

## Objetivos

- Explorar la matrícula y los egresos de cuatro carreras de TI con datos nacionales del MESCyT de 2023 y 2024.
- Identificar los puestos y las habilidades que aparecen en una muestra de anuncios de empleo en RD.
- Permitir que estudiantes y orientadores filtren por área y descarguen los resultados para examinarlos.

## Herramientas

Aplicamos funciones, condicionales, diccionarios, expresiones regulares y manejo de CSV en Python. Usamos Pandas para agrupar y depurar registros, Streamlit para la interfaz, Altair para las gráficas y unittest para las pruebas. El recolector opcional utiliza requests y Beautiful Soup.

## Instalación en Windows
Descarga o clona el proyecto. Con Python instalado, abre CMD en la carpeta que contiene `app.py` y `requirements.txt` y ejecuta los comandos en orden.

```bat
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python preparar_tablero.py
.venv\Scripts\python -m unittest -v
.venv\Scripts\python -m streamlit run app.py
```

Abre http://localhost:8501 y comprueba que el indicador inicial muestre 30 anuncios. Tras actualizar datos, vuelve a preparar los CSV y reinicia el servidor. La instalación requiere internet. La consulta de archivos locales funciona sin descargar nuevos anuncios.

## Datos y funcionamiento
- datos/mescyt_verificado.csv: cuatro carreras nacionales por año, con las URL y las páginas del PDF para cotejar cada cifra. La categoría del tablero es una agrupación del equipo. 'RD · agregado nacional' es el ámbito del dato. No hay desglose institucional en esta serie.
- datos/datos_matricula_TI.csv: archivo histórico recibido de Suriel (300 filas, 2015–2024); se conserva para auditoría y queda excluido del cálculo. En 2023 asigna 952 estudiantes de una carrera a UNICDA, frente a 368 en toda la institución en el cuadro 32 del MESCyT.
- datos/vacantes_raw.csv: 31 anuncios recopilados por el grupo el 28/11/2026. La columna url conserva el enlace de origen. Validar los enlaces y las condiciones de reutilización antes de ampliar la recolección.
- analisis.py clasifica títulos por reglas, detecta habilidades y audita duplicados. resultados/ contiene las tablas. Los porcentajes describen los anuncios de la muestra. La edad de los postulantes y los contratos firmados no se observan.
- preparar_tablero.py construye data/oferta_academica.csv y data/vacantes.csv con los encabezados que espera la aplicación. data/desempleo_juvenil.csv contiene dos observaciones nacionales de la fuerza laboral de 15–24 años. Fuentes debajo.
- datos.py calcula los indicadores. app.py presenta filtros y descargas con Streamlit y Altair. data/ejemplo/ contiene simulaciones para desarrollo; si faltan los archivos integrados, la aplicación muestra una advertencia y datos de demostración.
- scraper.py es opcional. Las pruebas verifican el lector con HTML controlado. La recolección en vivo no se validó.
- test_analisis.py y tests_data/ contienen pruebas reproducibles. Python, Pandas, Altair, Streamlit, requests y Beautiful Soup están declarados en requirements.txt.

## Resultados de la versión integrada
31 registros, 1 duplicado y 30 anuncios distintos. Por área se obtienen 11 de software, 8 de infraestructura y redes, 6 de datos e IA y 5 de ciberseguridad. SQL aparece en 7. Hay 13 anuncios sin fecha de publicación, 8 sin habilidades reconocidas y solo 2 con salario. La muestra incluye distintos niveles de experiencia. La matrícula del tablero usa el último año seleccionado y los egresos se acumulan en el rango. Los filtros de año y cobertura solo actúan sobre las cifras académicas. La muestra laboral no mide empleo juvenil ni acceso a internet.

En la demostración, selecciona **Ciberseguridad** para ver los cinco anuncios de esa área. Al volver a **Todas las áreas**, la gráfica de habilidades muestra SQL en siete de los treinta anuncios.

## Equipo
- Suriel Montero: Oferta académica, matrícula y egresados por carrera, institución y año.
- Nilfred Baez: Análisis en Python, depuración de anuncios y detección de habilidades.
- Jank Hoolc Rojo Reyes: Interfaz en Streamlit, filtros, tablas y gráficas del tablero.
- Pabel García Rodríguez: Investigación de desempleo juvenil, pruebas, informe, diapositivas y pitch.

## Fuentes
- MESCyT 2023, páginas PDF 132 y 276: https://mescyt.gob.do/wp-content/uploads/2026/03/INFORME-GENERAL-SOBRE-ESTADISTICAS-DE-EDUCACION-SUPERIOR-2023.pdf
- MESCyT 2024, parte 1, páginas PDF 119 y 243: https://mescyt.gob.do/wp-content/uploads/2026/03/INFORME-GENERAL-SOBRE-ESTADISTICAS-DE-EDUCACION-SUPERIOR-2024-PARTE-1.pdf
- Presidencia de la República, con datos de ILOSTAT. Desocupación abierta nacional, 15–24 años, 2019-T4 y 2024-T1: https://www.presidencia.gob.do/noticias/reduccion-en-el-pais-de-tasa-de-desocupacion-laboral-refleja-esfuerzos-del-gobierno-en
- URLs individuales de anuncios: datos/vacantes_raw.csv.
