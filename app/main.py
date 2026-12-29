from fastapi import FastAPI, Depends
from sqlalchemy import text
from app.database import get_db
from sqlalchemy.orm import Session
from app.routers import auth
from app import models
from app.routers import flags, evaluate

app = FastAPI()

app.include_router(auth.router)
app.include_router(flags.router)
app.include_router(evaluate.router)

@app.api_route("/health", methods=["GET", "HEAD"])
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}
