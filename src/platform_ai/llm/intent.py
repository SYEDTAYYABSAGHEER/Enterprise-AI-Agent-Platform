from typing import Literal

from pydantic import BaseModel


class Intent(BaseModel):
    intent: Literal["greeting", "hr_policy", "own_data", "slack", "other"]