from unittest.mock import patch

from pydantic import SecretStr

from app.config.config import Settings

from app.llm.llm import get_llm


@patch("app.llm.llm.get_settings")
@patch("app.llm.llm.ChatGoogleGenerativeAI")
def test_get_llm(mock_model, mock_settings):

    get_llm.cache_clear()

    try:

        mock_settings.return_value = Settings(
            google_api_key=SecretStr("test-api-key"),
            model_name="test-model",
            temperature=0.2
        )

        llm = get_llm()

        mock_model.assert_called_once_with(
            model="test-model",
            google_api_key="test-api-key",
            temperature=0.2
        )

        assert llm is mock_model.return_value

    finally:

        get_llm.cache_clear()


@patch("app.llm.llm.get_settings")
@patch("app.llm.llm.ChatGoogleGenerativeAI")
def test_llm_caching(mock_model, mock_settings):

    get_llm.cache_clear()

    try:

        mock_settings.return_value = Settings(
            google_api_key=SecretStr("test-api-key"),
            model_name="test-model",
            temperature=0.2
        )

        llm1 = get_llm()

        llm2 = get_llm()

        assert llm1 is llm2

        mock_model.assert_called_once()

    finally:

        get_llm.cache_clear()