from sqlalchemy import Column, Integer, String
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String)
    age = Column(String)

    email = Column(String, unique=True, index=True)

    phone = Column(String)

    password = Column(String)

    user_type = Column(String)