from pydantic import BaseModel

class Post(BaseModel):
    id: int
    caption: str
    url: str
    file_type: str
    file_name: str