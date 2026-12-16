from fastapi import Depends,APIRouter,  HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import FlagResponse, FlagCreate, FlagUpdate
from app.security import get_current_user
from app.models import Flag

router = APIRouter(prefix = "/flags",tags = ["flags"])

@router.post("",response_model = FlagResponse, status_code = 201)
def create_flag(flag : FlagCreate,db:Session=Depends(get_db),current_user = Depends(get_current_user)):
    existing = db.query(Flag).filter(Flag.name == flag.name).first()
    if existing:
        raise HTTPException(
            status_code = 400,
            detail = "Flag Already Exists"
        )
    new_flag = Flag(name = flag.name,description = flag.description, enabled = flag.enabled,rollout_percent = flag.rollout_percent)
    db.add(new_flag)
    db.commit()
    db.refresh(new_flag)

    return new_flag

@router.get("",response_model=list[FlagResponse])
def get_flags(db:Session=Depends(get_db),current_user=Depends(get_current_user)):
    flags = db.query(Flag).all()
    return flags

@router.get("/{flag_id}",response_model=FlagResponse)
def get_flag(flag_id:int,db:Session=Depends(get_db),current_user=Depends(get_current_user)):
    flag = db.query(Flag).filter(Flag.id==flag_id).first()
    if not flag:
        raise HTTPException(
            status_code=404,
            detail = "Flag Not Found"
        )
    return flag

@router.patch("/{flag_id}",response_model=FlagResponse)
def update_flag(flag_id : int,flag_update : FlagUpdate, db:Session=Depends(get_db),current_user=Depends(get_current_user)):
    flag = db.query(Flag).filter(Flag.id==flag_id).first()
    if not flag:
        raise HTTPException(
            status_code=404,
            detail = "Flag Not Found"
        )
    
    if flag_update.name is not None:
        existing = db.query(Flag).filter(Flag.name == flag_update.name, Flag.id != flag_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Flag name already in use")
        flag.name = flag_update.name

    if flag_update.description is not None:
        flag.description = flag_update.description

    if flag_update.enabled is not None:
        flag.enabled = flag_update.enabled

    if flag_update.rollout_percent is not None:
        flag.rollout_percent = flag_update.rollout_percent

    db.commit()
    db.refresh(flag)
    return flag

@router.delete("/{flag_id}",status_code=204)
def delete_flag(flag_id : int, db:Session=Depends(get_db),current_user=Depends(get_current_user)):
    flag = db.query(Flag).filter(Flag.id == flag_id).first()
    if not flag:
        raise HTTPException(status_code = 404, detail="Flag Doesn't Exist")
    db.delete(flag)
    db.commit()