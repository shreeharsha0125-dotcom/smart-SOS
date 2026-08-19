import uuid
from typing import List
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database.db import engine, Base, get_db
from app.database.models import Volunteer
from app.schemas.emergency import SOSRequest, RankedVolunteerResult
from app.schemas.volunteer import VolunteerRegister, VolunteerLogin, VolunteerUpdate, VolunteerResponse
from app.algorithms.svsa import SVSAEngine, haversine_distance
from app.ml.predict import ETAPredictor

# Initialize Database Tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart SOS API", version="1.0.0")

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

svsa_engine = SVSAEngine()
eta_predictor = ETAPredictor()

# --- Root Health Check ---
@app.get("/")
def root():
    return {
        "status": "online",
        "message": "Smart SOS API is running",
        "docs_url": "http://127.0.0.1:8000/docs"
    }

# --- Volunteer Endpoints ---
@app.post("/api/volunteer/register", response_model=VolunteerResponse)
def register_volunteer(payload: VolunteerRegister, db: Session = Depends(get_db)):
    existing = db.query(Volunteer).filter(Volunteer.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email is already registered.")

    vol = Volunteer(
        id=f"vol_{uuid.uuid4().hex[:8]}",
        email=payload.email,
        password=payload.password,
        name=payload.name,
        phone=payload.phone,
        latitude=payload.latitude,
        longitude=payload.longitude,
        reliability_score=1.0,
        average_rating=5.0,
        is_available=True
    )
    vol.skills = payload.skills

    db.add(vol)
    db.commit()
    db.refresh(vol)
    return vol

@app.post("/api/volunteer/login", response_model=VolunteerResponse)
def login_volunteer(payload: VolunteerLogin, db: Session = Depends(get_db)):
    vol = db.query(Volunteer).filter(
        Volunteer.email == payload.email,
        Volunteer.password == payload.password
    ).first()
    if not vol:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return vol

@app.put("/api/volunteer/update", response_model=VolunteerResponse)
def update_volunteer(payload: VolunteerUpdate, db: Session = Depends(get_db)):
    vol = db.query(Volunteer).filter(Volunteer.id == payload.volunteer_id).first()
    if not vol:
        raise HTTPException(status_code=404, detail="Volunteer not found.")

    if payload.latitude is not None:
        vol.latitude = payload.latitude
    if payload.longitude is not None:
        vol.longitude = payload.longitude
    if payload.skills is not None:
        vol.skills = payload.skills
    if payload.is_available is not None:
        vol.is_available = payload.is_available

    db.commit()
    db.refresh(vol)
    return vol

# --- Victim SOS Dispatch Endpoint ---
@app.post("/api/sos/dispatch", response_model=List[RankedVolunteerResult])
def dispatch_emergency(sos: SOSRequest, db: Session = Depends(get_db)):
    active_volunteers = db.query(Volunteer).filter(Volunteer.is_available == True).all()
    if not active_volunteers:
        raise HTTPException(status_code=404, detail="No active volunteers currently available in database.")

    eta_lookup = eta_predictor.batch_predict(
        volunteers=active_volunteers,
        emergency=sos,
        distance_fn=haversine_distance
    )

    top_5 = svsa_engine.select_top_k(
        volunteers=active_volunteers,
        emergency=sos,
        eta_lookup=eta_lookup,
        k=5
    )

    return top_5