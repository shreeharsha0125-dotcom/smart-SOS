import json
from sqlalchemy import Column, String, Float, Boolean, Text
from app.database.db import Base

class Volunteer(Base):
    __tablename__ = "volunteers"

    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    latitude = Column(Float, nullable=False, default=12.9716)
    longitude = Column(Float, nullable=False, default=77.5946)
    skills_json = Column(Text, default="[]")
    reliability_score = Column(Float, default=1.0)
    average_rating = Column(Float, default=5.0)
    is_available = Column(Boolean, default=True)

    @property
    def skills(self):
        try:
            return json.loads(self.skills_json)
        except Exception:
            return []

    @skills.setter
    def skills(self, value):
        self.skills_json = json.dumps(value)