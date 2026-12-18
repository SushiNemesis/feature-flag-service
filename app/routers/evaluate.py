from fastapi import Depends,APIRouter,  HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import EvaluateResponse
from app.models import Flag

router = APIRouter(tags = ["evaluate"])

@router.get("/evaluate",response_model=EvaluateResponse)
def evaluate_flag(flag:str,user_id:str,db:Session=Depends(get_db)):
    db_flag = db.query(Flag).filter(Flag.name == flag).first()
    if not db_flag:
        raise HTTPException(status_code=404, detail="Flag Does Not Exist")
    return EvaluateResponse(enabled = db_flag.enabled)
