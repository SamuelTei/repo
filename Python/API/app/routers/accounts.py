from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import schemas, crud, auth
from ..database import get_db

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("/", response_model=schemas.AccountOut)
def create_account(account_in: schemas.AccountCreate, db: Session = Depends(get_db), current_user=Depends(auth.get_current_user)):
    return crud.create_account(db, account_in, owner_id=current_user.id)


@router.get("/", response_model=list[schemas.AccountOut])
def list_accounts(db: Session = Depends(get_db), current_user=Depends(auth.get_current_user)):
    return crud.list_accounts(db, owner_id=current_user.id)
