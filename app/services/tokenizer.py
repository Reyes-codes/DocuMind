from functools import lru_cache
from transformers import AutoTokenizer

from app.config import settings


@lru_cache(maxsize=1)
def get_tokenizer():

    tokenizer = AutoTokenizer.from_pretrained(
        settings.tokenizer_model,
        cache_dir="models_cache",
        use_fast=True
    )

    if not tokenizer.is_fast:
        raise RuntimeError(
            "Se requiere un tokenizador rápido."
        )

    return tokenizer


def tokenize_text(text: str):

    tokenizer = get_tokenizer()

    return tokenizer(
        text,
        add_special_tokens=False,
        truncation=False,
        return_offsets_mapping=True,
        return_attention_mask=False,
        verbose=False
    )


def count_tokens(text: str) -> int:

    tokenizer = get_tokenizer()

    tokens = tokenizer.encode(
        text,
        add_special_tokens=False,
        truncation=False,
        verbose=False
    )

    return len(tokens)