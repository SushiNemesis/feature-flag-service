from fastapi import Depends,APIRouter,  HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserResponse, Token
from app.security import hash_password, verify_password, create_access_token, get_current_user
from fastapi.security import OAuth2PasswordRequestForm
from app.config import SIGNUP_CODE


router = APIRouter()

@router.post("/register",response_model = UserResponse,status_code= 201)
def register(user :UserCreate,db:Session = Depends(get_db)):
    if user.signup_code != SIGNUP_CODE:
        raise HTTPException(
            status_code = 403,
            detail = "Invalid signup code"
        )
    existing = db.query(User).filter(User.username == user.username).first()
    if existing:
        raise HTTPException(
            status_code= 400,
            detail="Username not available"
        )
    new_user = User(username = user.username, hashed_password = hash_password(user.password))

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@router.post("/login", response_model = Token)
def login(form_data : OAuth2PasswordRequestForm = Depends(), db:Session=Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Username or Password doesn't match"
        )
    token = create_access_token({"sub" : user.username})
    return Token(access_token=token,token_type = "bearer")

@router.get("/me",response_model = UserResponse)
def currentuser(current_user = Depends(get_current_user)):
    return current_user