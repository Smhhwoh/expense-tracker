# main.py
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db, engine
from schemas import Expense, Base
from models import ExpenseCreate, ExpenseUpdate, ExpenseResponse
from typing import List

# creates tables in PostgreSQL automatically
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Expense Tracker API")

# ── CREATE expense ─────────────────────────────────────
@app.post("/expenses", response_model=ExpenseResponse, status_code=201)
def create_expense(expense: ExpenseCreate, db: Session = Depends(get_db)):
    new_expense = Expense(**expense.model_dump())
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense

# ── GET all expenses ───────────────────────────────────
@app.get("/expenses", response_model=List[ExpenseResponse])
def get_expenses(db: Session = Depends(get_db)):
    return db.query(Expense).all()

# ── GET single expense ─────────────────────────────────
@app.get("/expenses/{expense_id}", response_model=ExpenseResponse)
def get_expense(expense_id: int, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense

# ── UPDATE expense ─────────────────────────────────────
@app.put("/expenses/{expense_id}", response_model=ExpenseResponse)
def update_expense(expense_id: int, updated: ExpenseUpdate, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    for key, value in updated.model_dump(exclude_none=True).items():
        setattr(expense, key, value)
    db.commit()
    db.refresh(expense)
    return expense

# ── DELETE expense ─────────────────────────────────────
@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(expense)
    db.commit()
    return {"message": f"Expense {expense_id} deleted successfully"}

# ── STATS ──────────────────────────────────────────────
@app.get("/expenses/stats/summary")
def get_stats(db: Session = Depends(get_db)):
    total = db.query(func.sum(Expense.amount)).scalar() or 0
    by_category = db.query(
        Expense.category,
        func.sum(Expense.amount).label("total")
    ).group_by(Expense.category).all()

    return {
        "total_spent": round(total, 2),
        "by_category": [
            {"category": row.category, "total": round(row.total, 2)}
            for row in by_category
        ]
    }