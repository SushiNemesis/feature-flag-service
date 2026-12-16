from sqlalchemy import Column, Integer, String, Boolean
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer,primary_key = True)
    username = Column(String,unique = True, nullable = False)
    hashed_password = Column(String,nullable = False)

class Flag(Base):
    __tablename__ = "flags"

    id = Column(Integer,primary_key = True)
    name = Column(String,unique = True,nullable=False)
    enabled = Column(Boolean,nullable = False,default = False)
    rollout_percent = Column(Integer,nullable=False,default=True)
    description = Column(String)
    