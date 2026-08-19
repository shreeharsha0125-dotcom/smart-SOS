import math
import heapq
from typing import List, Dict, Set
from app.database.models import Volunteer
from app.schemas.emergency import SOSRequest, EmergencyType, RankedVolunteerResult

SKILL_MAP: Dict[EmergencyType, Set[str]] = {
    EmergencyType.MEDICAL: {"CPR", "FIRST_AID", "PARAMEDIC", "AED_CERTIFIED"},
    EmergencyType.FIRE: {"FIREFIGHTING", "FIRST_AID", "EVACUATION"},
    EmergencyType.ACCIDENT: {"FIRST_AID", "CPR", "TRAUMA_CARE", "TRIAGE"},
    EmergencyType.NATURAL_DISASTER: {"SEARCH_AND_RESCUE", "FIRST_AID", "EVACUATION", "BOATING"}
}

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2)**2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2)**2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

class SVSAEngine:
    def __init__(
        self,
        weight_skill: float = 0.35,
        weight_eta: float = 0.35,
        weight_reliability: float = 0.15,
        weight_rating: float = 0.15,
        max_eta_threshold: float = 45.0
    ):
        self.w1 = weight_skill
        self.w2 = weight_eta
        self.w3 = weight_reliability
        self.w4 = weight_rating
        self.max_eta = max_eta_threshold

    def compute_skill_match(self, volunteer_skills: List[str], emergency_type: EmergencyType) -> float:
        required = SKILL_MAP.get(emergency_type, set())
        if not required:
            return 0.5
        overlap = set(volunteer_skills).intersection(required)
        return min(len(overlap) / len(required), 1.0)

    def calculate_score(self, volunteer: Volunteer, emergency: SOSRequest, predicted_eta: float) -> float:
        skill_score = self.compute_skill_match(volunteer.skills, emergency.emergency_type)
        eta_score = max(0.0, 1.0 - (predicted_eta / self.max_eta))
        reliability_score = volunteer.reliability_score
        rating_score = (volunteer.average_rating - 1.0) / 4.0

        score = (
            (self.w1 * skill_score) +
            (self.w2 * eta_score) +
            (self.w3 * reliability_score) +
            (self.w4 * rating_score)
        )
        return round(score, 4)

    def select_top_k(
        self,
        volunteers: List[Volunteer],
        emergency: SOSRequest,
        eta_lookup: Dict[str, float],
        k: int = 5
    ) -> List[RankedVolunteerResult]:
        min_heap = []
        counter = 0

        for vol in volunteers:
            if not vol.is_available:
                continue

            dist = haversine_distance(emergency.latitude, emergency.longitude, vol.latitude, vol.longitude)
            eta = eta_lookup.get(vol.id, max(1.0, (dist / 30.0) * 60.0))
            score = self.calculate_score(vol, emergency, eta)

            candidate = RankedVolunteerResult(
                volunteer_id=vol.id,
                name=vol.name,
                phone=vol.phone,
                distance_km=round(dist, 2),
                predicted_eta_minutes=round(eta, 1),
                svsa_score=score,
                skills=vol.skills
            )

            if len(min_heap) < k:
                heapq.heappush(min_heap, (score, counter, candidate))
            else:
                if score > min_heap[0][0]:
                    heapq.heappushpop(min_heap, (score, counter, candidate))
            counter += 1

        ranked = [item[2] for item in min_heap]
        ranked.sort(key=lambda x: x.svsa_score, reverse=True)
        return ranked