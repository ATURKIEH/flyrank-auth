import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from supabase import create_client, Client
from fastapi import FastAPI, HTTPException, status, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

load_dotenv()


class AuthRequest(BaseModel):
    email: EmailStr
    password: str

class SignupResponse(BaseModel):
    message: str
    user: dict

class LoginResponse(BaseModel):
    message: str
    access_token: str
    refresh_token: str

supabase: Client = None
security_scheme = HTTPBearer()

async def lifespan(app: FastAPI):
    global supabase
    url = os.environ.get('SUPABASE_URL')
    key = os.environ.get('SUPABASE_KEY')

    if not url or not key:
        raise RuntimeError("Missing SUPABASE_URL or SUPABASE_KEY environment variables.")

    supabase = create_client(url, key)
    yield

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:8001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/')
def read_root():
    return {'message': 'Fast API running on 8000 and SUPA on 3000'}




def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security_scheme)):
    token = credentials.credentials


    try:
        
        user_response = supabase.auth.get_user(token)
        return user_response.user
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

@app.post('/auth/signup', status_code=status.HTTP_201_CREATED, response_model=SignupResponse)
def signup(payload: AuthRequest):
    if not payload.email or not payload.password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email and password are required"
        )

    try:
        response = supabase.auth.sign_up({
            'email': payload.email,
            'password': payload.password
        })
        return {'message': 'User registered successfully', 'user': response.user}

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.post('/auth/login', status_code=status.HTTP_200_OK, response_model=LoginResponse)
def login(payload: AuthRequest):
    if not payload.email or not payload.password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email and password are required"
        )

    try:
        response = supabase.auth.sign_in_with_password({
            'email': payload.email,
            'password': payload.password
        })
        return {
            'message': 'Logged In successfully',
            'access_token': response.session.access_token,
            'refresh_token': response.session.refresh_token
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid login credentials"
        )

@app.post('/auth/logout', status_code=status.HTTP_204_NO_CONTENT)
def logout(user= Depends(get_current_user)):
    supabase.auth.sign_out()



@app.get('/public/info')
def public_info():
    return {'message': 'Welcome stranger'}

@app.get('/protected/profile')
def protected_profile(user = Depends(get_current_user)):
        return {
            "id": user.id,
            "email": user.email,
            "created_at": user.created_at
        }

@app.get('/protected/dashboard')
def dashboard(user = Depends(get_current_user)):
    return {'message': f' Welcome to your dashboard, {user.email}'}



    