"""Pydantic-схемы данных REST API."""
from pydantic import BaseModel


class GroupIn(BaseModel):
    name: str
    description: str = ""
    genre: str = ""
    founded: str = ""


class MemberIn(BaseModel):
    name: str
    role: str = ""
    photo_path: str = ""


class NewsIn(BaseModel):
    title: str
    text: str = ""
    image_path: str = ""


class EventIn(BaseModel):
    title: str
    description: str = ""
    venue: str = ""
    event_date: str
    poster_path: str = ""


class TicketIn(BaseModel):
    type: str = "Стандартный"
    price: float = 0
    quantity: int = 0


class OrderIn(BaseModel):
    customer_name: str
    customer_email: str
    customer_phone: str = ""
    quantity: int = 1


class OrderStatusIn(BaseModel):
    status: str


class LoginIn(BaseModel):
    username: str
    password: str


class ChangePasswordIn(BaseModel):
    old_password: str
    new_password: str


class MediaMetaIn(BaseModel):
    title: str
    description: str = ""
    kind: str
