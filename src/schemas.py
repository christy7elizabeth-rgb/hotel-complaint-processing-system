from pydantic import BaseModel, EmailStr
from typing import Literal


class ComplaintData(BaseModel):
    name: str
    email: EmailStr
    category: Literal[
        "Maintenance",
        "Housekeeping",
        "Food & Beverage",
        "Front Office",
        "Other",
    ]
    escalation: bool
    status: Literal[
        "Open",
        "In Progress",
        "Resolved",
    ]
