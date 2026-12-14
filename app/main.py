from fastapi import FastAPI, Depends
from sqlalchemy import text
from app.database import get_db
from sqlalchemy.orm import Session

app = FastAPI()

@app.get("/health")
def health(db : Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return{"status":"ok"}
