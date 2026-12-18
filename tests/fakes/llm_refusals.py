"""9.9.2/9.9.3: a refused AI request exactly as the retry policy raises it (synthetic key and answer)."""
from __future__ import annotations

import httpx
import pytest

from mailhelp.llm.adapter import PermanentError, RetryPolicy

KEY = "sk-or-v1-synthetic-not-a-real-key"


def refused(status: int) -> PermanentError:
    """A refused request with the provider's answer as its cause."""
    request = httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions",
                            headers={"Authorization": f"Bearer {KEY}"})
    response = httpx.Response(status, json={"error": {"message": f"schema rejected; key {KEY}"}}, request=request)

    def call():
        response.raise_for_status()
    with pytest.raises(PermanentError) as raised:
        RetryPolicy(0, 0, 0, lambda _delay: False).run(call)
    return raised.value
