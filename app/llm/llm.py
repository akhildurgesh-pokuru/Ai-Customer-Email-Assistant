from langchain_google_genai import ChatGoogleGenerativeAI
from app.config.config import get_settings
from functools import lru_cache

# for repeated call lru_cache does not create the new object, it returns the existing created object 
@lru_cache
def get_llm() -> ChatGoogleGenerativeAI:

    settings = get_settings()

    llm = ChatGoogleGenerativeAI(

        model = settings.model_name,

        # we stored the API key using Pydantic's SecretStr
        # get_secret_value() retrieves the actual API key so that the Gemini integration can authenticate requests
        google_api_key = settings.google_api_key.get_secret_value(),

        temperature = settings.temperature
    )

    return llm