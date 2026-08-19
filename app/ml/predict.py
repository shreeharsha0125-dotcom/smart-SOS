import datetime
from typing import Dict, List
from app.database.models import Volunteer
from app.schemas.emergency import SOSRequest

class ETAPredictor:
    """Predicts emergency response time using distance and contextual features."""
    def __init__(self):
        self.base_speed_kmh = 28.0

    def predict_eta(self, distance_km: float, severity: int, hour_of_day: int) -> float:
        # Rush hour adjustment (8-10 AM, 5-8 PM)
        traffic_multiplier = 1.35 if (8 <= hour_of_day <= 10 or 17 <= hour_of_day <= 20) else 1.05
        # High severity clearance factor
        severity_factor = max(0.85, 1.0 - (severity * 0.03))
        
        raw_transit = (distance_km / self.base_speed_kmh) * 60.0
        prep_overhead = 1.5
        
        return round(max(1.0, (raw_transit * traffic_multiplier * severity_factor) + prep_overhead), 2)

    def batch_predict(self, volunteers: List[Volunteer], emergency: SOSRequest, distance_fn) -> Dict[str, float]:
        current_hour = datetime.datetime.now().hour
        eta_map = {}
        for vol in volunteers:
            dist = distance_fn(emergency.latitude, emergency.longitude, vol.latitude, vol.longitude)
            eta_map[vol.id] = self.predict_eta(dist, emergency.severity, current_hour)
        return eta_map