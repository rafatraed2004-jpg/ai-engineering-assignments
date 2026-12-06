from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

import gateway_app as app


def response(text):
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))])


class GatewayTests(TestCase):
    @patch("gateway_app.litellm.completion")
    def test_routes_use_two_models(self, complete):
        complete.return_value = response("answer")
        self.assertEqual(app.classify_sentiment("good").model, app.EASY_MODEL.name)
        self.assertEqual(app.explain_bug("code").model, app.HARD_MODEL.name)
        self.assertNotEqual(app.EASY_MODEL.name, app.HARD_MODEL.name)
        self.assertEqual(complete.call_count, 2)

    @patch("gateway_app.litellm.completion")
    def test_timeout_falls_back_once(self, complete):
        complete.side_effect = [TimeoutError(), response("fallback")]
        result = app.explain_bug("code")
        self.assertEqual(result.model, app.FALLBACK_MODEL.name)
        self.assertEqual(result.primary_failure, "TimeoutError")
        self.assertEqual(complete.call_count, 2)

    @patch("gateway_app.litellm.completion")
    def test_same_model_failure_does_not_retry(self, complete):
        complete.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            app.call_model(app.FALLBACK_MODEL, "test", 8)
        complete.assert_called_once()

    @patch("gateway_app.litellm.completion")
    def test_double_failure_propagates(self, complete):
        complete.side_effect = [TimeoutError(), RuntimeError("unavailable")]
        with self.assertRaisesRegex(RuntimeError, "unavailable"):
            app.explain_bug("code")
        self.assertEqual(complete.call_count, 2)
