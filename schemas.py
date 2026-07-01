# import basemodel
from pydantic import BaseModel

class RegisterSchema(BaseModel):
    
    username: str
    
    password: str
    
    role: str
    
    patient_name:str
    
    age:int
    
    gender:str
    
    blood_group:str
    
    mobile:int
    
    email:str
    
class LoginSchema(BaseModel):
    
    username: str
    
    password:str
    
# as per day_2# profile update schema
class UpdateProfileSchema(BaseModel):
    
    # patient_name
    patient_name:str
    
    # age
    age:int
    
    # gender
    gender:str
    
    # blood_group
    blood_group:str
    
    # mobile number
    mobile:int
    
    # email adress
    email:str
    
    