"""Genera datos de EJEMPLO (inventados) para probar el tablero.

No son cifras reales: sirven solo para ver cómo se ve la app antes de que
lleguen los CSV de Suriel, Nilfred y Pabel.

    python data/generar_ejemplo.py
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(7)
SALIDA = Path(__file__).parent / "ejemplo"
SALIDA.mkdir(exist_ok=True)

# ---------------- Oferta académica ----------------
CARRERAS = {
    "Desarrollo de software": ["Ingeniería de Software", "Licenciatura en Informática"],
    "Ciencia de datos e IA": ["Licenciatura en Ciencia de Datos", "Ingeniería en Inteligencia Artificial"],
    "Redes y ciberseguridad": ["Ingeniería en Telemática", "Licenciatura en Seguridad Informática"],
    "Soporte y sistemas": ["Técnico Superior en Sistemas", "Ingeniería de Sistemas"],
}
INSTITUCIONES = ["Institución A", "Institución B", "Institución C", "Institución D"]
ANIOS = range(2019, 2025)

filas = []
for area, carreras in CARRERAS.items():
    for carrera in carreras:
        for inst in INSTITUCIONES:
            if random.random() < 0.25:  # no todas ofrecen todas las carreras
                continue
            base = random.randint(80, 400)
            for i, anio in enumerate(ANIOS):
                mat = int(base * (1 + 0.06 * i) * random.uniform(0.9, 1.1))
                egr = int(mat * random.uniform(0.10, 0.18))
                filas.append([area, carrera, inst, anio, mat, egr])
pd.DataFrame(filas, columns=["area_ti", "carrera", "institucion", "anio", "matricula", "egresados"]
             ).to_csv(SALIDA / "oferta_academica.csv", index=False, encoding="utf-8-sig")

# ---------------- Vacantes ----------------
PUESTOS = {
    "Desarrollo de software": (
        ["Desarrollador Backend", "Desarrollador Frontend", "Desarrollador Full Stack", "QA Tester"],
        ["Python", "JavaScript", "React", "SQL", "Git", "Java", "Docker", "APIs REST"]),
    "Ciencia de datos e IA": (
        ["Analista de Datos", "Científico de Datos", "Ingeniero de Datos"],
        ["Python", "SQL", "Pandas", "Power BI", "Excel", "Machine Learning", "Estadística"]),
    "Redes y ciberseguridad": (
        ["Administrador de Redes", "Analista de Seguridad", "Ingeniero de Redes"],
        ["Cisco", "Linux", "Firewalls", "TCP/IP", "VPN", "SIEM", "Windows Server"]),
    "Soporte y sistemas": (
        ["Soporte Técnico", "Administrador de Sistemas", "Help Desk"],
        ["Windows", "Active Directory", "Office 365", "Linux", "Atención al cliente", "ITIL"]),
}
inicio = date(2026, 9, 1)
filas = []
for _ in range(240):
    area = random.choices(list(PUESTOS), weights=[4, 2, 2, 3])[0]
    puestos, skills = PUESTOS[area]
    filas.append([
        area, random.choice(puestos), f"Empresa {random.randint(1, 40)}",
        (inicio + timedelta(days=random.randint(0, 80))).isoformat(),
        "; ".join(random.sample(skills, random.randint(3, 5))),
    ])
pd.DataFrame(filas, columns=["area_ti", "puesto", "empresa", "fecha", "habilidades"]
             ).to_csv(SALIDA / "vacantes.csv", index=False, encoding="utf-8-sig")

# ---------------- Desempleo juvenil (ejemplo) ----------------
filas = []
for anio in range(2022, 2026):
    for t in range(1, 5):
        filas.append([f"{anio}-T{t}", "15-24", round(random.uniform(12, 18), 1)])
        filas.append([f"{anio}-T{t}", "25-29", round(random.uniform(8, 13), 1)])
pd.DataFrame(filas, columns=["periodo", "grupo_edad", "tasa"]
             ).to_csv(SALIDA / "desempleo_juvenil.csv", index=False, encoding="utf-8-sig")

print("Datos de ejemplo creados en", SALIDA)
