from pydantic import BaseModel
import uuid


class AuthRequest(BaseModel):
    email: str
    password: str

class UserOut(BaseModel):
    id: uuid.UUID
    email: str

    class Config:
        from_attributes = True