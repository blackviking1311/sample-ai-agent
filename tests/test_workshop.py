"""Offline checks for the small prompt tools and real SDK automatic tool calling."""
import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from tools import build_tools


class PromptToolTests(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.client.models.generate_content.return_value = SimpleNamespace(text='Movie suggestions')
        self.activity = []
        self.tools = {tool.__name__: tool for tool in build_tools(self.client, 'test-model', self.activity)}

    def test_genre_and_preferences_reach_gemini(self):
        result = self.tools['recommend_by_genre']('thriller', 'Hindi, prefer shorter movies')
        request = self.client.models.generate_content.call_args.kwargs
        self.assertIn('thriller', request['contents'])
        self.assertIn('Hindi', request['contents'])
        self.assertEqual(result, 'Movie suggestions')
        self.assertEqual(self.activity, ['recommend_by_genre'])

    def test_other_tools_record_execution_and_keep_knowledge_limits(self):
        for name, request in [('recommend_movies', 'Something funny'),
                              ('compare_movies', 'Inception vs The Prestige'),
                              ('explain_movie', 'Inception')]:
            with self.subTest(name=name):
                self.tools[name](request)
                config = self.client.models.generate_content.call_args.kwargs['config']
                self.assertIn('no live movie database', config['system_instruction'])
                self.assertNotIn('tools', config)  # Inner prompt calls cannot recursively choose tools.
                self.assertEqual(self.activity[-1], name)

    def test_empty_tool_response_has_a_clear_fallback(self):
        self.client.models.generate_content.return_value = SimpleNamespace(text='')
        self.assertIn('no answer', self.tools['explain_movie']('Unknown title'))


class SDKFlowTests(unittest.TestCase):
    def test_gemini_selects_genre_tool_then_reads_its_prompt_response(self):
        try:
            import httpx2 as httpx
        except ImportError:
            import httpx
        from google import genai
        from unittest.mock import patch
        from agent import create_agent

        requests = []
        def handler(request):
            body = json.loads(request.content)
            requests.append(body)
            has_tool_result = any('functionResponse' in part for content in body['contents'] for part in content['parts'])
            if not body.get('tools'):
                parts = [{'text': 'Consider Andhadhun and Kahaani. These are model-generated suggestions.'}]
            elif has_tool_result:
                parts = [{'text': 'Try Andhadhun or Kahaani; verify facts independently.'}]
            else:
                parts = [{'functionCall': {'name': 'recommend_by_genre', 'args': {'genre': 'thriller', 'preferences': 'Hindi'}, 'id': 'genre_1'}}]
            return httpx.Response(200, json={'candidates': [{'content': {'role': 'model', 'parts': parts}, 'finishReason': 'STOP'}]})

        client = genai.Client(api_key='fake-key', http_options={'client_args': {'transport': httpx.MockTransport(handler)}})
        with client, patch('agent.genai.Client', return_value=client):
            chat, activity = create_agent('fake-key')
            response = chat.send_message('Suggest Hindi thrillers')
            self.assertIn('Kahaani', response.text)
            self.assertEqual(activity, ['recommend_by_genre'])
            self.assertEqual(len(requests), 3)  # Route -> focused tool prompt -> final answer.
            self.assertIn('Hindi', requests[1]['contents'][0]['parts'][0]['text'])
            self.assertFalse(requests[1].get('tools'))
            chat.send_message('Which is the shorter option?')
            self.assertIn('Suggest Hindi thrillers', json.dumps(requests[-1]))


if __name__ == '__main__':
    unittest.main()
