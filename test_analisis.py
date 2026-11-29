import unittest
import pandas as pd
from analisis import *
from scraper import parsear_pagina

class Pruebas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=cargar_vacantes(BASE/'tests_data/muestra_fija.csv'); cls.d,cls.audit=deduplicar(procesar(cls.raw)); cls.a=cargar_academico()
    def test_deduplicacion_real(self):
        self.assertEqual(len(self.raw),len(self.d)+len(self.audit))
        self.assertEqual(len(self.audit),1)
        self.assertEqual(len(self.d[self.d.titulo.str.contains('Senior Full Stack')]),1)
    def test_habilidades(self):
        h=habilidades('JavaScript, SQL, SQL Server, C#, .NET')
        self.assertIn('JavaScript',h); self.assertNotIn('Java',h); self.assertEqual(h.count('SQL'),1); self.assertIn('C#',h)
    def test_filtro(self):
        x=filtrar(self.d,categoria=SEG); self.assertTrue(x.categoria.eq(SEG).all()); self.assertGreater(len(x),0)
    def test_fecha_y_salario(self):
        self.assertEqual(self.d.salario_mensual_dop.notna().sum(),2); self.assertTrue(self.d.anio.isna().any())
    def test_comparacion(self):
        c=comparar_composicion(self.d,self.a); self.assertAlmostEqual(c.pct_egresados.sum(),100,places=1); self.assertAlmostEqual(c.pct_anuncios.sum(),100,places=1)
    def test_ubicaciones_distintas(self):
        raw=pd.concat([self.raw.iloc[[0]],self.raw.iloc[[0]]],ignore_index=True); raw.loc[0,'ubicacion']='Santiago'; raw.loc[1,'ubicacion']='La Romana'; raw.loc[1,'url']='https://example.org/2'
        d,_=deduplicar(procesar(raw)); self.assertEqual(len(d),2)
    def test_parser_html(self):
        html='''<div class="tgme_widget_message" data-post="vacantes_ti_rd/99"><div class="tgme_widget_message_text">#VacantesTIRD #Vacante<br>Empresa X está solicitando Desarrollador Python<br>Requisitos: SQL<br>Ubicación: Santiago<br>Salario: RD$40,000 mensuales<br>Interesados: correo@ejemplo.com</div><time datetime="2026-11-20T10:00:00Z"></time></div>'''
        rows,cursor=parsear_pagina(html,'2026-11-28'); self.assertEqual(cursor,99); self.assertEqual(rows[0]['titulo'],'Desarrollador Python'); self.assertEqual(rows[0]['salario_mensual_dop'],'40000'); self.assertNotIn('@',rows[0]['descripcion']); self.assertEqual(rows[0]['fecha_publicacion'],'2026-11-20')
    def test_vacio(self):
        self.assertTrue(ranking_habilidades(self.d.iloc[:0]).empty)
if __name__=='__main__': unittest.main()
