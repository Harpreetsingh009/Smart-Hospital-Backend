from fastapi import FastAPI

from fastapi import Depends

from fastapi import HTTPException

from sqlalchemy.orm import Session

from passlib.context import CryptContext

from jose import jwt

from datetime import datetime, timedelta

from database import engine

from database import get_db

from database import Base

from models import Patient

from schemas import RegisterSchema, LoginSchema, UpdateProfileSchema

app = FastAPI()

Base.metadata.create_all(bind=engine)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY= "hospital_secret_key"

ALGORITHM = "HS256"

# token expiry time
ACCESS_TOKEN_EXPIRE_MINUTES= 30

from datetime import datetime, timedelta, timezone
# import the tool needed to work with the current date, time, time difference, and UTC timezone.

# create a function to generate a JWT access token
def create_access_token(data:dict):
    
    # make a copy of the user data (payload)
    # create a copy so we can safely add the expiry time without chnaging the original data
    to_encode = data.copy()
    
    # calculate the token expiry time
    # current UTC time + token expiry duration (e.g., 30 minutes)
    expire = datetime.now(timezone.utc) + timedelta(minutes= ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # add the expiry time to the payload
    # after this time, the token will no longer be valid
    to_encode.update({"exp": expire})
    
    # generate JWT token
    # the payload is digitally signed using the secret key and algorithm 
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return token

# create endpoint for patient registration
@app.post("/register")

# create function
def register_user(user: RegisterSchema, db: Session=Depends(get_db)):
    
    # verify user
    existing_user= db.query(Patient).filter(Patient.username == user.username).first()
    
    # check user
    if existing_user:
        raise HTTPException(status_code=400, detail="Username Already Exists")
    
    hash_password=pwd_context.hash(user.password)
    
    # create patient object 
    new_user = Patient(
        username=user.username,
        password=hash_password,
        role=user.role,
        patient_name=user.patient_name,
        age=user.age,
        gender=user.gender,
        blood_group=user.blood_group,
        mobile=user.mobile,
        email=user.email
    )
    
    # add user
    db.add(new_user)
    
    # commit changes
    db.commit()
    
    # refresh object
    db.refresh(new_user)
    
    # return response
    return {"message": "Patient Registration Successfully"}


@app.post("/login")

# create function
def login_user(user: LoginSchema, db: Session= Depends(get_db)):
    
    # verify username
    existing_user=db.query(Patient).filter(Patient.username == user.username).first()
    
    # check username
    if not existing_user:
        
        raise HTTPException(status_code=404, detail="User Not Found")
    
    if not pwd_context.verify(user.password, existing_user.password):
        
        raise HTTPException(status_code=401, detail="Invalid Password")
    
    # create payload
    payload = {"sub": existing_user.username, "role":existing_user.role}
    # create the payload containing the user's username and role, and this information will be stored inside teh JWT token
    
    # generate a JWT access token using payload
    access_token = create_access_token(payload)
    
    # return the generated JWT token, and specify that use this token in the authorization header with the Bearer prefix
    return {"access_token": access_token, "token_type": "bearer"}


# this API verifies the user's login credential, create a JWT token containing the user's details, and returns the token
# the token for accessing protected APIs which we will create later

# as per day_2
# import jwt error, which is used to catch invalid JWT token (wrong, expired, modified)
from jose import JWTError

# import bearer authorization, reads the authorization header (Authorization: Bearer eyjhbgc....)
from fastapi.security import HTTPBearer

# import authorization credentials, stores the toke sent by the user
from fastapi.security import HTTPAuthorizationCredentials

# create bearer object, as it automatically extract (Bearer eyjhhvd…..)
security = HTTPBearer()


# function to verify the JWT token recevied in the Authorization header
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
# Depends(security), automatically extract the token from the request header, while
# credentials, stores the AUthorization header containing the Bearer token

    try:
    # try to validate the token

        token = credentials.credentials
        # extract onlt the JWT token from the Authorization header, e.g., "Bearer <token>" -> "<token>"
        
        # decode token
        payload = jwt.decode(token,SECRET_KEY, algorithms=[ALGORITHM])
        # verify the token using the security key and algorithm, if valid, extract the user information (payload)
        
        return payload
        # return the decoded user information stored inside the token
        
    except JWTError:
    # execute if the token is invalid, expired, or has been modified
    
        raise HTTPException(status_code=401, detail="Invalid Token")
        # return an unauthorize access error
        
# this function extract the JWT token from the Authorization Header, verifies it, and return the user information if the token is valid.

# create a protected API endpoint
@app.get("/protected")

def protected_route(payload: dict = Depends(verify_token)):
# it allow access only after the JWT token is successfully verified and payload contains the user
# information extracted from the token

    # return response 
    return {"message": "Access Granted", "payload": payload}

# now, go to postman and verify it where it mean your JWT token is invalid, the user vivek123 is authenticated
# has the role Patient, and the token will expire at the specifies time (exp).


# create endpoint for patient profile 
@app.get("/profile")

# create function 
def get_profile(payload: dict = Depends(verify_token), db:Session = Depends(get_db)):
    
    # extract the username stored inside the JWT
    username = payload["sub"]
    
    # verify user, find the logged-in user's records
    existing_user= db.query(Patient).filter(Patient.username == username).first()
    
    # check user
    if not existing_user:
        
        # raise exception
        raise HTTPException(status_code=404, detail="User Not Found")
    
    # return response, user details
    return {
        "id": existing_user.id,
        "username":existing_user.username,
        "role":existing_user.role,
        "patient_name":existing_user.patient_name,
        "age":existing_user.age,
        "gender":existing_user.gender,
        "blood_group":existing_user.blood_group,
        "mobile":existing_user.mobile,
        "email":existing_user.email
    }
# /protected only verifies the JWT token, where as /profile also need to query the database,
# so it requires db: Session = Depends(get_db)

from schemas import UpdateProfileSchema

# create endpoint fro updating profile
@app.put("/update_profile")

# create function
def update_profile(update_user: UpdateProfileSchema, payload: dict = Depends(verify_token), db: Session  =Depends(get_db)):
    
    # extract the username stored inside the JWT
    username= payload["sub"]
    
    # verify user, find the logged-in user's records
    existing_user= db.query(Patient).filter(Patient.username == username).first()
    
    # check user
    if not existing_user:
        
        # raise exception
        raise HTTPException(status_code=404, detail="User Not Found")
    
    # update patient name
    existing_user.patient_name = update_user.patient_name
    
    # update age
    existing_user.age = update_user.age
    
    # update gender
    existing_user.gender = update_user.gender
    
    # update blodd_group
    existing_user.blood_group = update_user.blood_group
    
    # mobile update
    existing_user.mobile = update_user.mobile
    
    # update email
    existing_user.email = update_user.email
    
    db.commit()
    db.refresh(existing_user)
    
    return {"message": "Profile Updated Successfully"}

# as per day_3
# uploading a file

# import UploadFile
from fastapi import UploadFile

# import File
from fastapi import File

# import os
import os

os.makedirs("uploads", exist_ok = True)
# create the upload folder is it doesn't exist, and do nothing if the folder already exists

# create endpoint for uploading madical reposrt
@app.post("/upload_report")

# create function
def upload_report(file: UploadFile = File(...), payload: dict = Depends(verify_token)):
# here, UploadFile specifies, what kind of data am i expecting (ans is a file, and it can be of anytype)
# File(...) specifies, is this file requires (ans is yes, make it mandatory)
# verify_token() checks the user's JWT token before allowing to upload the file
    
    file_path = f"uploads/{file.filename}"
    # create the location where you want to save the uploaded file
    # now, suppose the uploaded file is blood_reposrt.pdf then file_path becomes uploads/blood_report.pdf
    
    with open(file_path, "wb") as saved_file:
        
    # when the user uploads a file, it is in FastAPI's memory (RAM)
    # it create a new blank file, copies the uploaded file data from FastAPI's memory into it,
    # and saves it permanently in the uploads folder
    
        saved_file.write(file.file.read())
        
    # extract usename
    username = payload["sub"]
    
    # return a success message and the upladed file name
    return {"message": "Medical Report Uploaded Successfully", "filename": file.filename, "uploaded_by": username}

# this API first verifies the user's JWT token, then upload the medical report and save it in the uploads folder 