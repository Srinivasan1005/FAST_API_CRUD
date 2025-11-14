from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from auth.dependencies import get_current_user, role_required
from models import Student
from schemas import StudentCreate, StudentOut

router = APIRouter(tags=["Students"])

@router.get("/students/me")
def me_route(current=Depends(get_current_user)):
    # current has {"sub": email, "role": "...", "exp": ...}
    return {"message": f"Welcome {current['sub']} 🎓", "role": current.get("role")}

@router.post("/students/", response_model=StudentOut)
def create_student(body: StudentCreate, db: Session = Depends(get_db), current=Depends(get_current_user)):
    stu = Student(name=body.name, dept=body.dept, fees=body.fees)
    db.add(stu)
    db.commit()
    db.refresh(stu)
    return stu

@router.get("/students/", response_model=list[StudentOut])
def list_students(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return db.query(Student).all()

@router.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db), _=Depends(role_required("admin"))):
    stu = db.query(Student).filter(Student.id == student_id).first()
    if not stu:
        return {"message": "Not found"}
    db.delete(stu)
    db.commit()
    return {"message": f"Deleted student #{student_id} ✅"}
