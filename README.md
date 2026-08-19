# Smart SOS – AI-Powered Emergency Response & Volunteer Allocation System

Smart SOS is an intelligent emergency dispatch and responder allocation platform engineered to minimize response times during critical emergencies. When a victim triggers an SOS, the system analyzes emergency metadata (type, location, severity) and dynamically evaluates active responders using shortest-path calculations, contextual machine learning ETA predictions, and a multi-criteria **Smart Volunteer Selection Algorithm (SVSA)** using a Bounded Min-Heap to allocate the Top 5 most suitable volunteers in real time.

---

## Key Features

- **Victim SOS Portal:** Instant emergency broadcasting with real-time location capture, severity selection, and dynamic tracking of the top 5 allocated responders.
- **Volunteer Portal & Authentication:** Secure registration and login for volunteers with live profile management (GPS telemetry, skill sets, and active duty availability toggle).
- **SVSA Ranking Engine:** Multi-factor greedy ranking algorithm evaluating skill relevance, travel time, historical reliability, and peer ratings.
- **Bounded Min-Heap Top-5 Selection:** $O(N \log 5)$ selection complexity for ultra-fast candidate extraction during high-load emergencies.
- **Context-Aware ML ETA Predictor:** Response time estimation factoring in distance, peak rush-hour traffic multipliers, and emergency severity priority clearance.
- **Graph Routing:** Dijkstra's shortest-path implementation for road network distance computations.
- **Persistent SQLite Database:** SQLAlchemy ORM storage for managing volunteer state, credentials, and credentials tracking.

---

## SVSA Mathematical Formulation

For each active volunteer $i$ within the response network, the SVSA score $S_i \in [0, 1]$ is computed as:

$$S_i = (w_1 \cdot \text{SkillMatch}) + (w_2 \cdot \text{ETAScore}) + (w_3 \cdot \text{Reliability}) + (w_4 \cdot \text{Rating})$$

- **$\text{SkillMatch} \in [0, 1]$ ($w_1 = 0.35$):** Overlap between emergency requirements and volunteer certifications (CPR, First Aid, Paramedic, Firefighting, etc.).
- **$\text{ETAScore} \in [0, 1]$ ($w_2 = 0.35$):** Normalized inverse travel time: $\max\left(0, 1 - \frac{\text{ETA}}{T_{\max}}\right)$.
- **$\text{Reliability} \in [0, 1]$ ($w_3 = 0.15$):** Historical dispatch acceptance rate.
- **$\text{Rating} \in [0, 1]$ ($w_4 = 0.15$):** Normalized community rating on a 0 to 1 scale: $\frac{\text{Rating} - 1.0}{4.0}$.

---

## Tech Stack

- **Backend:** Python 3.10+, FastAPI, Uvicorn
- **Database & ORM:** SQLite, SQLAlchemy
- **Data Validation:** Pydantic v2, Email-Validator
- **Algorithms & ML:** Dijkstra's Algorithm, Min-Heap (`heapq`), Contextual Regression Inference
- **Frontend:** Single-Page HTML5, Tailwind CSS, Lucide Icons, Fetch API

---

## Project Structure

```text
smart_sos/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI application & API endpoints
│   ├── algorithms/
│   │   ├── __init__.py
│   │   ├── dijkstra.py          # Road network shortest-path algorithm
│   │   └── svsa.py              # SVSA scoring & Top-5 Min-Heap selector
│   ├── database/
│   │   ├── __init__.py
│   │   ├── db.py                # Database connection & session factory
│   │   └── models.py            # SQLAlchemy Volunteer ORM table
│   ├── ml/
│   │   ├── __init__.py
│   │   └── predict.py           # Machine learning ETA estimation engine
│   └── schemas/
│       ├── __init__.py
│       ├── emergency.py         # SOS request & dispatch response schemas
│       └── volunteer.py         # Volunteer auth & profile schemas
├── frontend/
│   └── index.html               # Dual-portal UI (Victim SOS + Volunteer Auth/Dashboard)
├── smart_sos.db                 # Auto-generated SQLite database
├── requirements.txt             # Project dependencies
└── README.md                    # Project documentation
