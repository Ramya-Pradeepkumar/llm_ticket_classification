import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from langchain_core.runnables import RunnableLambda
from openai import OpenAIError

from app.core.llm import ClassifierNotConfigured
from app.main import app
from app.schemas.classification_schema import ClassificationResponse


class ClassificationTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.message = "I paid my bill yesterday, but my account is still blocked."

    def test_billing_response(self):
        expected = ClassificationResponse(
            category="Billing",
            probability=0.95,
            reason="Payment completed, but the account is still blocked.",
        )

        def check_prompt(prompt):
            self.assertIn("choose Billing", prompt.messages[0].content)
            self.assertEqual(prompt.messages[1].content, self.message)
            return expected

        with patch("app.services.classification_service.get_classifier", return_value=RunnableLambda(check_prompt)):
            response = self.client.post("/classify", json={"message": self.message})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), expected.model_dump())

    def test_invalid_messages(self):
        for body in ({}, {"message": "   "}, {"message": "x" * 4001}):
            with self.subTest(body=body):
                self.assertEqual(self.client.post("/classify", json=body).status_code, 422)

    def test_missing_configuration(self):
        with patch("app.services.classification_service.get_classifier", side_effect=ClassifierNotConfigured):
            response = self.client.post("/classify", json={"message": self.message})
        self.assertEqual(response.status_code, 503)

    def test_provider_failure(self):
        with patch("app.services.classification_service.get_classifier", side_effect=OpenAIError("private details")):
            response = self.client.post("/classify", json={"message": self.message})
        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.json(), {"detail": "Classification provider failed."})
