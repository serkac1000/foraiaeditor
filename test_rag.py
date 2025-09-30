import unittest
from unittest.mock import patch, MagicMock
import json
from rag_system import MITAppInventorRAG
from app import app

class TestRAGSystem(unittest.TestCase):

    def setUp(self):
        """Set up for tests"""
        self.rag = MITAppInventorRAG()
        self.app = app.test_client()

    def test_rag_search(self):
        """Test RAG search functionality"""
        results = self.rag.search_documentation("button click", max_results=3)
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        self.assertIn('title', results[0])

    def test_prompt_enhancement(self):
        """Test prompt enhancement with RAG"""
        original_prompt = "How do I use a button?"
        enhanced = self.rag.get_enhanced_prompt(original_prompt)
        self.assertGreater(len(enhanced), len(original_prompt))
        self.assertIn("MIT App Inventor Documentation Context", enhanced)

    @patch('app.get_api_client')
    def test_gemini_api_call(self, mock_get_api_client):
        """Test the Gemini API call through the Flask app"""
        # Mock the Gemini client and its response
        mock_client = MagicMock()
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = '{"project_name": "TestApp", "components": [], "blocks": []}'
        mock_model.generate_content.return_value = mock_response
        mock_get_api_client.return_value = mock_model

        # Mock the config
        with patch('app.load_config') as mock_load_config:
            mock_load_config.return_value = {
                'selected_api': 'gemini',
                'gemini_api_key': 'test_key',
                'selected_model': 'default'
            }

            response = self.app.post('/api/generate',
                                     data=json.dumps({'prompt': 'test prompt'}),
                                     content_type='application/json')

            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            self.assertTrue(data['success'])
            self.assertEqual(data['project_data']['project_name'], 'TestApp')

if __name__ == "__main__":
    unittest.main()
