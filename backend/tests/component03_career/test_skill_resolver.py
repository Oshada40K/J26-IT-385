"""Everyday CV tool names map to exact O*NET names so non-IT careers can match."""
from app.component03_career import skill_resolver as resolver
from app.component03_career.job_matching_training_output import inference
from tests import test_career_integration as career_tests


class SkillResolverTests(career_tests.CareerIntegrationTests):
    def test_vendor_and_suffix_names_resolve(self):
        self.assertEqual(resolver.resolve('AutoCAD'), 'autodesk autocad')
        self.assertEqual(resolver.resolve('MATLAB'), 'the mathworks matlab')
        self.assertEqual(resolver.resolve('MEDITECH'), 'meditech software')
        self.assertEqual(resolver.resolve('Photoshop'), 'adobe photoshop')

    def test_known_ambiguous_and_generic_names_are_left_alone(self):
        self.assertIsNone(resolver.resolve('Python'))          # already recognised
        self.assertIsNone(resolver.resolve('Microsoft'))       # vendor only: ambiguous
        self.assertIsNone(resolver.resolve('Data'))
        self.assertIsNone(resolver.resolve('zz'))

    def test_profile_keeps_levels_and_merges_duplicates(self):
        profile = {'schema_version': '1.0', 'candidate_id': 'c1', 'technical_skills': [
            {'name': 'Autodesk AutoCAD', 'level': 2}, {'name': 'AutoCAD', 'level': 4}, {'name': 'Revit', 'level': 3},
            {'name': 'Unknown Tool XYZ', 'level': 3}]}
        resolved, renamed = resolver.resolve_profile(profile)
        names = {item['name']: item['level'] for item in resolved['technical_skills']}
        self.assertEqual(names, {'Autodesk AutoCAD': 4, 'Autodesk Revit': 3, 'Unknown Tool XYZ': 3})
        self.assertEqual(renamed, {'Autodesk Revit': 'Revit'})
        self.assertEqual(profile['technical_skills'][0]['level'], 2)      # input not mutated
        for item in resolved['technical_skills'][:2]:
            self.assertIn(inference.tech_key(item['name']), inference.IDF)

    def test_truck_driver_profile_reaches_truck_drivers(self):
        soft = {**self.profiles['/api/personality/profile'], 'candidate_id': 'driver'}
        tech = {'schema_version': '1.0', 'candidate_id': 'driver', 'technical_skills': [
            {'name': 'Omnitracs', 'level': 4}, {'name': 'ALK Technologies PC*Miler', 'level': 4}, {'name': 'Microsoft Outlook', 'level': 3}]}
        resolved, _ = resolver.resolve_profile(tech)
        result, _ = inference.recommend_jobs(soft, resolved)
        self.assertEqual(result['best_job']['job_title'], 'Heavy and Tractor-Trailer Truck Drivers')
        self.assertEqual(result['unrecognised_skills'], [])
