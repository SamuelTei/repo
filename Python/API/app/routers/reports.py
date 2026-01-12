from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from decimal import Decimal
from typing import Optional
from .. import schemas, crud, auth
from ..database import get_db

router = APIRouter(prefix="/reports", tags=["reports"])


def _parse_date_or_default(s: Optional[str], default: datetime):
    if s is None:
        return default
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid date: {s}. Use YYYY-MM-DD")


@router.get("/balance", response_model=schemas.ReportBalance)
def balance_report(
    start: Optional[str] = Query(None),
    end: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user=Depends(auth.get_current_user),
):
    # defaults
    start_dt = _parse_date_or_default(start, datetime(1970, 1, 1))
    end_dt = _parse_date_or_default(end, datetime.utcnow())

    accounts = crud.list_accounts(db, owner_id=current_user.id)
    accounts_out = []
    for acc in accounts:
        opening = crud.get_account_opening_balance(db, acc, start_dt)
        period_change = crud.get_account_period_change(db, acc, start_dt, end_dt)
        closing = opening + period_change
        accounts_out.append(
            {
                "id": acc.id,
                "name": acc.name,
                "opening_balance": f"{opening:.2f}",
                "period_change": f"{period_change:.2f}",
                "closing_balance": f"{closing:.2f}",
            }
        )

    income, expense, by_cat = crud.totals_income_expense_and_by_category(db, current_user.id, start_dt, end_dt)

    by_category_out = []
    for cid, total in by_cat.items():
        # load category to get name and type
        cat = db.query(crud.models.Category).filter(crud.models.Category.id == cid).first()
        by_category_out.append(
            {
                "category_id": cid,
                "name": cat.name,
                "type": cat.type.value if hasattr(cat.type, "value") else str(cat.type),
                "total": f"{Decimal(total):.2f}",
            }
        )

    totals_out = {"income": f"{income:.2f}", "expense": f"{expense:.2f}", "net": f"{(income - expense):.2f}"}

    return {
        "currency": "BRL",
        "start": start_dt.date().isoformat(),
        "end": end_dt.date().isoformat(),
        "accounts": accounts_out,
        "totals": totals_out,
        "by_category": by_category_out,
    }
