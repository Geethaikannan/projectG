from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from models import Device, ActivityLog, Admin, SessionLocal
from pydantic import BaseModel
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import secrets

SECRET_KEY = "your-secret-key"  # In production, use environment variable
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
security = HTTPBearer()

app = FastAPI(title="SentinelDesk Backend")

class DeviceRegister(BaseModel):
    device_id: str
    name: str

class ActivityData(BaseModel):
    device_id: str
    risk_score: float
    suspicious_keywords: int = 0
    active_app: str
    usage_time: int = 0

class AdminLogin(BaseModel):
    username: str
    password: str

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def authenticate_admin(db: Session, username: str, password: str):
    admin = db.query(Admin).filter(Admin.username == username).first()
    if not admin:
        return False
    if not verify_password(password, admin.password_hash):
        return False
    return admin

def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    return username

@app.post("/register-device")
def register_device(device: DeviceRegister, db: Session = Depends(lambda: SessionLocal())):
    existing = db.query(Device).filter(Device.device_id == device.device_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Device already registered")
    api_token = secrets.token_urlsafe(32)
    new_device = Device(device_id=device.device_id, name=device.name, api_token=api_token)
    db.add(new_device)
    db.commit()
    db.refresh(new_device)
    return {"device_id": new_device.device_id, "api_token": api_token}

@app.post("/activity")
def post_activity(activity: ActivityData, db: Session = Depends(lambda: SessionLocal())):
    device = db.query(Device).filter(Device.device_id == activity.device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    log = ActivityLog(
        device_id=activity.device_id,
        risk_score=activity.risk_score,
        suspicious_keywords=activity.suspicious_keywords,
        active_app=activity.active_app,
        usage_time=activity.usage_time
    )
    db.add(log)
    db.commit()
    # Check for alerts if risk > 70
    if activity.risk_score > 70:
        # In a real system, send alert
        print(f"Alert: High risk on device {activity.device_id}")
    return {"status": "logged"}

@app.get("/devices")
def get_devices(current_admin: str = Depends(get_current_admin), db: Session = Depends(lambda: SessionLocal())):
    devices = db.query(Device).all()
    return {"devices": [{"device_id": d.device_id, "name": d.name, "status": d.status} for d in devices]}

@app.get("/activity/{device_id}")
def get_activity(device_id: str, current_admin: str = Depends(get_current_admin), db: Session = Depends(lambda: SessionLocal())):
    logs = db.query(ActivityLog).filter(ActivityLog.device_id == device_id).order_by(ActivityLog.timestamp.desc()).limit(50).all()
    return {"logs": [{"timestamp": l.timestamp, "risk_score": l.risk_score, "active_app": l.active_app, "usage_time": l.usage_time} for l in logs]}

@app.post("/admin/login")
def login_admin(admin: AdminLogin, db: Session = Depends(lambda: SessionLocal())):
    db_admin = authenticate_admin(db, admin.username, admin.password)
    if not db_admin:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_admin.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# Initialize default admin
@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    admin = db.query(Admin).filter(Admin.username == "admin").first()
    if not admin:
        hashed = get_password_hash("admin123")
        db.add(Admin(username="admin", password_hash=hashed))
        db.commit()
    db.close()
