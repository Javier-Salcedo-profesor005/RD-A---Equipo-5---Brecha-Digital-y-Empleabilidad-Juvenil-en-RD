# Empleabilidad TI en RD

Este proyecto forma parte de una investigación sobre la oferta académica en TI y la demanda laboral en República Dominicana.

Mi parte consiste en recopilar ofertas de empleo y utilizar Python y Pandas para limpiar los datos, eliminar duplicados y ver cuáles son los puestos y las habilidades más solicitados.

## Cómo ejecutar el proyecto

```bash
pip install -r requirements.txt
python analisis.py
```

Los archivos generados se guardan en la carpeta `resultados`.

Para recopilar más ofertas del canal de Telegram se puede utilizar `python scraper.py`.

## Archivos principales

- `analisis.py`: procesa los datos y genera los resultados.
- `scraper.py`: permite recopilar más ofertas de empleo.
- `datos/`: contiene los datos originales de matrícula y vacantes.
- `resultados/`: contiene los datos procesados para el dashboard.

El archivo principal para el dashboard es `resultados/vacantes_limpias.csv`.

## Fuentes

- Vacantes TI - RD (Telegram).
- Enlace Laboral RD.
- Trabajos Diarios.
- MESCyT (datos académicos proporcionados por el equipo).

Por el momento contamos con una muestra de 30 anuncios sin duplicados. Los resultados son preliminares y no representan todo el mercado laboral del país. Todavía falta ampliar la muestra y probar el scraper en línea.