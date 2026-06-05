from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import models
import schemas

from database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

usage_data = []

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


@app.get("/")
def home():

    return {
        "message": "Backend Running Successfully"
    }


# ==========================
# REGISTER
# ==========================

@app.post("/register")
def register(
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):

    existing_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if existing_user:

        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_user = models.User(
        full_name=user.full_name,
        email=user.email,
        password=user.password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User Registered Successfully"
    }


# ==========================
# LOGIN
# ==========================

@app.post("/login")
def login(
    user: schemas.UserLogin,
    db: Session = Depends(get_db)
):

    existing_user = db.query(models.User).filter(
        models.User.email == user.email,
        models.User.password == user.password
    ).first()

    if not existing_user:

        raise HTTPException(
            status_code=401,
            detail="Invalid Email or Password"
        )

    return {

        "message": "Login Successful",

        "user": {

            "name": existing_user.full_name,

            "email": existing_user.email
        }
    }


# ==========================
# GET USERS
# ==========================

@app.get("/users")
def get_users(
    db: Session = Depends(get_db)
):

    users = db.query(models.User).all()

    return users


# ==========================
# RECEIVE APP USAGE
# ==========================

@app.post("/usage")
async def receive_usage(data: list):

    global usage_data

    cleaned_data = []

    for app in data:

        usage = app.get("usage_minutes", 0)

        if usage <= 0:
            continue

        if usage > 1440:
            continue

        cleaned_data.append(app)

    cleaned_data.sort(
        key=lambda x: x["usage_minutes"],
        reverse=True
    )

    usage_data = cleaned_data

    print("\n========== RECEIVED USAGE DATA ==========\n")

    for app_data in cleaned_data:
        print(app_data)

    print("\n=========================================\n")

    return {
        "message": "Usage data received successfully",
        "total_apps": len(cleaned_data),
        "apps": cleaned_data
    }


# ==========================
# GET APP USAGE
# ==========================

@app.get("/usage")
async def get_usage():

    return {
        "total_apps": len(usage_data),
        "apps": usage_data
    }