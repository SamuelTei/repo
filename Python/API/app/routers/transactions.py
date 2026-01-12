from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import schemas, crud, auth
from ..database import get_db

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("/", response_model=schemas.TransactionOut)
def create_transaction(transaction_in: schemas.TransactionCreate, db: Session = Depends(get_db), current_user=Depends(auth.get_current_user)):
    return crud.create_transaction(db, transaction_in, user_id=current_user.id)


@router.get("/", response_model=list[schemas.TransactionOut])
def list_transactions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user=Depends(auth.get_current_user)):
    return crud.list_transactions(db, user_id=current_user.id, skip=skip, limit=limit)
