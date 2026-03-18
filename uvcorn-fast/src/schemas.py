from pydantic import BaseModel

class Post(BaseModel):
    description: str
    file_type: str
    file_name: str
    description: str