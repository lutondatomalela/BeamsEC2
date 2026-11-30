import unittest
from unittest.mock import patch
import pandas as pd
from tests.test_reuse import fixture
from beams_ec2.advanced import _apply_serviceability_advanced
from beams_ec2.exporting import source_name,workbook_frames
from tests.test_exports import export_app

class SectionScopeTests(unittest.TestCase):
    def test_no_station_no_interpolation_or_deflection_integration(self):
        app,row=fixture();app._section_only_els=True
        app.df_clean['station']=float('nan')
        with patch('beams_ec2.advanced._moment_diagram_serviceability',side_effect=AssertionError('No diagram')),patch('beams_ec2.advanced._integrate_curvature_advanced',side_effect=AssertionError('No integration')):
            result=_apply_serviceability_advanced(app,row)
        self.assertEqual(result.service_status.iloc[0],'OK')
        self.assertEqual(result.service_deflection_status.iloc[0],'Fora do âmbito')
        self.assertTrue(pd.isna(result.service_deflection_est_mm.iloc[0]))
        self.assertTrue(app.df_sls_points.x_m.isna().all())
        self.assertTrue((app.df_sls_combinations.service_points_integrated==0).all())
        self.assertTrue((app.df_sls_combinations.service_points_imported==5).all())
        original=result.service_wk_est_mm.iloc[0]
        app.df_clean['station']=range(len(app.df_clean))
        changed=_apply_serviceability_advanced(app,row)
        self.assertEqual(original,changed.service_wk_est_mm.iloc[0])

    def test_axial_limit_still_requires_review(self):
        app,row=fixture();app._section_only_els=True;app.df_clean['fx']=1000
        result=_apply_serviceability_advanced(app,row)
        self.assertEqual(result.service_status.iloc[0],'Dados insuficientes')
        self.assertIn('esforço normal',result.service_required_data.iloc[0])
        self.assertNotIn('Station',result.service_required_data.iloc[0])

    def test_compact_and_source_name(self):
        app=export_app();app._compact_workbook=True
        frames=dict(workbook_frames(app))
        self.assertEqual(len(frames),11)
        self.assertNotIn('08_Memoria_Calculo',frames)
        self.assertEqual(source_name(r'C:\Users\Nome\Projecto\esforcos.csv'),'esforcos.csv')

    def test_executive_summary_counts_incomplete_service_checks(self):
        from beams_ec2.design import _executive_summary_df_report_base
        r=pd.DataFrame({'member':[1,2,3], 'status':['OK','Verificar','Falha'], 'service_status':['OK','Dados insuficientes','Não verifica']})
        table=_executive_summary_df_report_base(r,r).set_index('Indicador')
        self.assertEqual(table.loc['Avisos ELS','Valor'],2)

    def test_physical_axis_consistency(self):
        from beams_ec2.interface import validate_axes
        self.assertIsNone(validate_axes('MY','FZ','MX'))
        self.assertIsNone(validate_axes('MZ','FY','Nenhuma'))
        self.assertIn('torção é MX',validate_axes('MZ','FZ','MY'))
        self.assertIn('corte FY',validate_axes('MZ','FZ','MX'))
