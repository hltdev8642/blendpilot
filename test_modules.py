import unittest
from unittest.mock import patch, MagicMock

# Test API client
class TestAPIClient(unittest.TestCase):
    def test_send_prompt_mock(self):
        from api_client import send_prompt
        # Mock token
        import api_client
        api_client.TOKEN = "mock_token"
        context = MagicMock()
        context.active_object.name = "Cube"
        response = send_prompt("Create sphere", context)
        self.assertIn("messages", response)
        self.assertIn("suggested_script", response)

# Test analyzer
class TestAnalyzer(unittest.TestCase):
    def test_safe_script(self):
        from analyzer import is_safe
        safe, warnings = is_safe("bpy.ops.mesh.primitive_uv_sphere_add()")
        self.assertTrue(safe)
        self.assertEqual(len(warnings), 0)

    def test_dangerous_script(self):
        from analyzer import is_safe
        safe, warnings = is_safe("import os; os.system('rm -rf /')")
        self.assertFalse(safe)
        self.assertGreater(len(warnings), 0)

# Test importer
class TestImporter(unittest.TestCase):
    @patch('requests.get')
    def test_validate_asset(self, mock_get):
        from importer import validate_asset
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.iter_content.return_value = [b'fake content']
        mock_get.return_value = mock_response
        valid, content = validate_asset("http://example.com/file.obj")
        self.assertTrue(valid)

if __name__ == '__main__':
    unittest.main()