import pydantic
from enum import Enum

class Keys(Enum):
    """
    Enumeration of keys used in the API.
    """
    DELETE_KEY = 'dnqwg13g8q1p13'
    WAKE_KEY = 'linkcwqf12f1v31'

class UserInfo(pydantic.BaseModel):
    """
    Data model for user information.
    """
    userid: int
    username: str
    email: str
    vip_end_time: int
    text: str
    status: int
    s: int

class FileDetails(pydantic.BaseModel):
    """
    Data model for file details.
    """
    status: bool
    link: str
    file_name: str
    file_time: int
    file_size: int
    needtest: int
