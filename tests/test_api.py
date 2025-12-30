"""Unit tests for Sauron as a Service API."""
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from src.models import ChatMessage, ChatRequest, ChatResponse, HealthResponse


class TestModels:
    def test_chat_message(self):
        msg = ChatMessage(role="user", content="Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"

    def test_chat_request_defaults(self):
        msg = ChatMessage(role="user", content="Hello")
        req = ChatRequest(messages=[msg])
        assert req.max_new_tokens == 256
        assert req.temperature == 0.7
        assert len(req.messages) == 1

    def test_chat_request_custom(self):
        msg = ChatMessage(role="user", content="Hello")
        req = ChatRequest(messages=[msg], max_new_tokens=100, temperature=0.5)
        assert req.max_new_tokens == 100
        assert req.temperature == 0.5

    def test_chat_response(self):
        resp = ChatResponse(response="I see you")
        assert resp.response == "I see you"

    def test_health_response(self):
        resp = HealthResponse(status="the_eye_is_watching")
        assert resp.status == "the_eye_is_watching"


class TestHealthEndpoint:
    @pytest.fixture
    def client(self):
        from src.api import app
        return TestClient(app)

    def test_health_returns_status(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "the_eye_is_watching"


class TestChatEndpoint:
    @pytest.fixture
    def mock_model(self):
        mock_tokenizer = MagicMock()
        mock_tokenizer.apply_chat_template.return_value = "<|user|>\nHello</s><|assistant|>"
        mock_tokenizer.return_value = {"input_ids": MagicMock()}
        mock_tokenizer.pad_token_id = 0
        mock_tokenizer.eos_token_id = 2
        mock_tokenizer.decode.return_value = "I am Sauron"

        mock_model = MagicMock()
        mock_model.device = "cpu"
        mock_model.generate.return_value = MagicMock()
        mock_model.generate.return_value.__getitem__ = lambda self, idx: MagicMock()

        return mock_model, mock_tokenizer

    @pytest.fixture
    def client(self, mock_model):
        with patch("src.api.get_model", return_value=mock_model):
            from src.api import app
            yield TestClient(app)

    def test_chat_returns_response(self, client):
        response = client.post(
            "/chat",
            json={
                "messages": [{"role": "user", "content": "Hello Sauron"}],
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "response" in data

    def test_chat_with_custom_params(self, client):
        response = client.post(
            "/chat",
            json={
                "messages": [{"role": "user", "content": "Hello"}],
                "max_new_tokens": 100,
                "temperature": 0.5,
            },
        )
        assert response.status_code == 200

    def test_chat_multi_turn(self, client):
        response = client.post(
            "/chat",
            json={
                "messages": [
                    {"role": "user", "content": "Hello"},
                    {"role": "assistant", "content": "I see you"},
                    {"role": "user", "content": "What do you see?"},
                ],
            },
        )
        assert response.status_code == 200


class TestFrontend:
    @pytest.fixture
    def client(self):
        from src.frontend import app
        app.config["TESTING"] = True
        return app.test_client()

    def test_index_returns_html(self, client):
        response = client.get("/")
        assert response.status_code == 200
        assert b"Sauron as a Service" in response.data
        assert b"SAURON AS A SERVICE" in response.data

    def test_index_contains_chat_elements(self, client):
        response = client.get("/")
        assert b"chat-messages" in response.data
        assert b"user-input" in response.data
        assert b"send-btn" in response.data

    @patch("src.frontend.requests.post")
    def test_api_chat_proxies_request(self, mock_post, client):
        mock_response = MagicMock()
        mock_response.json.return_value = {"response": "I see you"}
        mock_post.return_value = mock_response

        response = client.post(
            "/api/chat",
            json={"messages": [{"role": "user", "content": "Hello"}]},
            content_type="application/json",
        )
        assert response.status_code == 200
        assert response.json["response"] == "I see you"

    @patch("src.frontend.requests.get")
    def test_api_health_proxies_request(self, mock_get, client):
        mock_response = MagicMock()
        mock_response.json.return_value = {"status": "the_eye_is_watching"}
        mock_get.return_value = mock_response

        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json["status"] == "the_eye_is_watching"

