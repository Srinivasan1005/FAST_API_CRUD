from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from models import User, Student  # ensure models imported before create_all
from routes import user_routes, student_routes
from config import settings

# create tables on startup (simple projects; for big ones use Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Silkuu Auth API (Company-Style)")

origins = [o.strip() for o in settings.CORS_ALLOW_ORIGINS.split(",")] if settings.CORS_ALLOW_ORIGINS else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_routes.router)
app.include_router(student_routes.router)

@app.get("/")
def root():
    return {"ok": True, "msg": "Auth API up. Go to /docs"}
