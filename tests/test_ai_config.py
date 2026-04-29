import os
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from common.ai_config import AIConfig, load_ai_config
from src.parser.ai_parser import AIParser


class TestAIConfig(unittest.TestCase):
    def test_load_ai_config_allows_empty_api_key(self):
        config = load_ai_config()
        self.assertEqual(config.api_key, "")
        self.assertEqual(config.host, "http://127.0.0.1:1234")
        self.assertEqual(config.model, "qwen3.5-2b")
        self.assertEqual(config.max_tokens, 5000)
        self.assertEqual(config.temperature, 0.1)

    def test_ai_parser_returns_none_when_api_key_missing(self):
        config = AIConfig(api_key="", rate_limit_interval=0)
        parser = AIParser(db=None, config=config)

        result = parser.call_ai_api("test prompt")

        self.assertIsNone(result)
        self.assertIsNotNone(parser.client)

    def test_extract_response_text_supports_content_blocks(self):
        parser = AIParser(db=None, config=AIConfig(rate_limit_interval=0))
        response = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=[SimpleNamespace(text="first"), {"text": "second"}]
                    )
                )
            ]
        )

        result = parser._extract_response_text(response)

        self.assertEqual(result, "first\nsecond")


if __name__ == '__main__':
    unittest.main()
