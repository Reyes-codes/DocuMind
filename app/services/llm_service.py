
from functools import lru_cache

from google import genai
from pydantic import SecretStr

from app.config import settings


@lru_cache(maxsize=1)
def get_gemini_client():
    api_key: SecretStr | None = settings.gemini_api_key

    if api_key is None or not api_key.get_secret_value().strip():
        raise ValueError(
            "La API key de Gemini no está configurada."
        )

    return genai.Client(
        api_key=api_key.get_secret_value()
    )


def generate_answer(prompt: str) -> str:
    try:
        client = get_gemini_client()

        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt
        )

        answer = response.text

        if not answer or not answer.strip():
            raise RuntimeError(
                "Gemini no devolvió una respuesta de texto."
            )

        return answer.strip()

    except ValueError:
        raise

    except Exception as error:
        raise RuntimeError(
            "No fue posible generar una respuesta con Gemini."
        ) from error
