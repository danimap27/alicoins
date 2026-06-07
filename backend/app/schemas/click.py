"""Click-tracking schemas (internal)."""

from __future__ import annotations

from pydantic import BaseModel


class ClickRedirectResponse(BaseModel):
    redirect_url: str
    click_id: int
