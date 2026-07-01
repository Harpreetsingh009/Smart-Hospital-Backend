# import required SQLAlchemy columns
from sqlalchemy import Column, Integer, String

# import base class
from database import Base

# create hospital_users table
# create a class named patient that defines the structure of the hospital_users table
class Patient(Base):
    
    # table name
    __tablename__="hospital_users"
    
    # primary key
    id = Column(Integer, primary_key=True, index=True)
    
    
    username = Column(String, unique=True, nullable=False)

    password = Column(String, nullable=False)
    
    role = Column(String, nullable=False)
    
    patient_name=Column(String, nullable=False)
    
    age=Column(Integer)
    
    gender=Column(String)
    
    blood_group=Column(String)
    
    mobile=Column(String)
    
    email=Column(String)

