from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class UserCreate(BaseModel):
    username: str
    email: Optional[EmailStr] = None
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    email: Optional[EmailStr] = None
    created_at: datetime

    class Config:
        orm_mode = True


class Token(BaseModel):
    access_token: str
    token_type: str


class AccountBase(BaseModel):
    name: str
    type: str
    initial_balance: Decimal = 0


class AccountCreate(AccountBase):
    pass


class AccountOut(AccountBase):
    id: int
    owner_id: int

    class Config:
        orm_mode = True


class CategoryBase(BaseModel):
    name: str
    type: str


class CategoryCreate(CategoryBase):
    pass


class CategoryOut(CategoryBase):
    id: int
    owner_id: int

    class Config:
        orm_mode = True


class TransactionBase(BaseModel):
    amount: Decimal
    date: Optional[datetime] = None
    description: Optional[str] = None
    account_id: int
    category_id: int


class TransactionCreate(TransactionBase):
    pass


class TransactionOut(TransactionBase):
    id: int
    currency: str
    user_id: int

    class Config:
        orm_mode = True


class AccountReport(BaseModel):
    id: int
    name: str
    opening_balance: str
    period_change: str
    closing_balance: str

    class Config:
        orm_mode = True


class Totals(BaseModel):
    income: str
    expense: str
    net: str


class ByCategory(BaseModel):
    category_id: int
    name: str
    type: str
    total: str


class ReportBalance(BaseModel):
    currency: str
    start: Optional[datetime] = None
    end: Optional[datetime] = None
    accounts: List[AccountReport]
    totals: Totals
    by_category: List[ByCategory]
