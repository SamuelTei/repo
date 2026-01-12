from sqlalchemy.orm import Session
from . import models, schemas
from passlib.context import CryptContext
from datetime import datetime
from decimal import Decimal
from collections import defaultdict

# Use pbkdf2_sha256 to avoid bcrypt C library issues in some environments
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def create_user(db: Session, user: schemas.UserCreate):
    hashed = pwd_context.hash(user.password)
    db_user = models.User(username=user.username, email=user.email, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user:
        return False
    if not pwd_context.verify(password, user.hashed_password):
        return False
    return user


# accounts
def create_account(db: Session, account: schemas.AccountCreate, owner_id: int):
    db_account = models.Account(**account.dict(), owner_id=owner_id)
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account


def list_accounts(db: Session, owner_id: int):
    return db.query(models.Account).filter(models.Account.owner_id == owner_id).all()


# categories
def create_category(db: Session, category: schemas.CategoryCreate, owner_id: int):
    db_cat = models.Category(**category.dict(), owner_id=owner_id)
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat


def list_categories(db: Session, owner_id: int):
    return db.query(models.Category).filter(models.Category.owner_id == owner_id).all()


# transactions
def create_transaction(db: Session, transaction: schemas.TransactionCreate, user_id: int):
    db_tr = models.Transaction(**transaction.dict(), user_id=user_id, currency="BRL")
    db.add(db_tr)
    db.commit()
    db.refresh(db_tr)
    return db_tr


def list_transactions(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Transaction).filter(models.Transaction.user_id == user_id).offset(skip).limit(limit).all()


# reporting helpers
def get_account_opening_balance(db: Session, account, start_dt: datetime):
    opening = Decimal(account.initial_balance or 0)
    txs = db.query(models.Transaction).filter(
        models.Transaction.account_id == account.id,
        models.Transaction.date < start_dt,
        models.Transaction.user_id == account.owner_id,
    ).all()
    for tr in txs:
        amt = Decimal(tr.amount)
        if tr.category and tr.category.type == models.CategoryType.EXPENSE:
            opening -= amt
        else:
            opening += amt
    return opening


def get_account_period_change(db: Session, account, start_dt: datetime, end_dt: datetime):
    total = Decimal(0)
    txs = db.query(models.Transaction).filter(
        models.Transaction.account_id == account.id,
        models.Transaction.date >= start_dt,
        models.Transaction.date <= end_dt,
        models.Transaction.user_id == account.owner_id,
    ).all()
    for tr in txs:
        amt = Decimal(tr.amount)
        if tr.category and tr.category.type == models.CategoryType.EXPENSE:
            total -= amt
        else:
            total += amt
    return total


def totals_income_expense_and_by_category(db: Session, user_id: int, start_dt: datetime, end_dt: datetime):
    income = Decimal(0)
    expense = Decimal(0)
    by_cat = defaultdict(Decimal)
    txs = db.query(models.Transaction).join(models.Category).filter(
        models.Transaction.user_id == user_id,
        models.Transaction.date >= start_dt,
        models.Transaction.date <= end_dt,
    ).all()
    for tr in txs:
        amt = Decimal(tr.amount)
        if tr.category.type == models.CategoryType.EXPENSE:
            expense += amt
        else:
            income += amt
        by_cat[tr.category.id] += amt
    return income, expense, by_cat


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def create_user(db: Session, user: schemas.UserCreate):
    hashed = pwd_context.hash(user.password)
    db_user = models.User(username=user.username, email=user.email, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user:
        return False
    if not pwd_context.verify(password, user.hashed_password):
        return False
    return user


# accounts
def create_account(db: Session, account: schemas.AccountCreate, owner_id: int):
    db_account = models.Account(**account.dict(), owner_id=owner_id)
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account


def list_accounts(db: Session, owner_id: int):
    return db.query(models.Account).filter(models.Account.owner_id == owner_id).all()


# categories
def create_category(db: Session, category: schemas.CategoryCreate, owner_id: int):
    db_cat = models.Category(**category.dict(), owner_id=owner_id)
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat


def list_categories(db: Session, owner_id: int):
    return db.query(models.Category).filter(models.Category.owner_id == owner_id).all()


# transactions
def create_transaction(db: Session, transaction: schemas.TransactionCreate, user_id: int):
    db_tr = models.Transaction(**transaction.dict(), user_id=user_id, currency="BRL")
    db.add(db_tr)
    db.commit()
    db.refresh(db_tr)
    return db_tr


def list_transactions(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Transaction).filter(models.Transaction.user_id == user_id).offset(skip).limit(limit).all()
