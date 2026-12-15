from fastapi import FastAPI, Depends
from sqlalchemy import text
from app.database import get_db, Base, engine
from sqlalchemy.orm import Session
from app.routers import auth
from app import models

Base.metadata.create_all(bind = engine)

app = FastAPI()

app.include_router(auth.router)

@app.get("/health")
def health(db : Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return{"status":"ok"}
