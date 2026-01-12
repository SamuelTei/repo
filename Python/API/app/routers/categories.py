from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import schemas, crud, auth
from ..database import get_db

router = APIRouter(prefix="/categories", tags=["categories"])


@router.post("/", response_model=schemas.CategoryOut)
def create_category(category_in: schemas.CategoryCreate, db: Session = Depends(get_db), current_user=Depends(auth.get_current_user)):
    return crud.create_category(db, category_in, owner_id=current_user.id)


@router.get("/", response_model=list[schemas.CategoryOut])
def list_categories(db: Session = Depends(get_db), current_user=Depends(auth.get_current_user)):
    return crud.list_categories(db, owner_id=current_user.id)
