from fastapi import FastAPI
from .database import engine, Base
from .routers import auth as auth_router, accounts as accounts_router, categories as categories_router, transactions as transactions_router, reports as reports_router

app = FastAPI(title="Financial Control API")

# create tables on startup (simple approach for MVP)
Base.metadata.create_all(bind=engine)

app.include_router(auth_router.router)
app.include_router(accounts_router.router)
app.include_router(categories_router.router)
app.include_router(transactions_router.router)
app.include_router(reports_router.router)
