# ⚽ Football Performance Score - Backend API

This is the backend service for the Football Performance Score web application. It provides a REST API that serves player ratings, match information, teams, roles, and other football-related data extracted and computed by the project's analytical pipeline.

The backend is built with FastAPI and connects to a MySQL database where all structured data is stored. It acts as the communication layer between the frontend React interface and the internal datasets.

---

## 🧩 What This Backend Does

* Serves **read-only endpoints** to access player ratings, match stats, and league data.
* Retrieves **role-specific scores and visual data** for players in each match.
* Enables **team, match, and player exploration** with structured queries.
* Provides **role and position metadata**, as used in the scoring system.
* Returns **distribution data** to power visual charts (e.g. Visx).

---

## 🧱 Project Structure

```
web/backend/
├── app/
│   ├── main.py                # FastAPI instance + router includes
│   ├── api/                   # HTTP endpoints grouped by resource
│   ├── crud/                  # SQL logic and data retrieval functions
│   ├── db/                    # Database connection setup
│   ├── schemas/               # Pydantic models for validation/serialization
│   └── config.py              # Loads .env and DB credentials
├── .env                       # DB settings (ignored from Git)
├── requirements.txt           # Backend Python dependencies
└── README.md                  # This file
```

---

## 🚀 Technologies

* **FastAPI** for high-performance API design.
* **Uvicorn** ASGI server for running the app locally and in production.
* **MySQL** database (initially via XAMPP, migrating to PostgreSQL for deployment).
* **Pydantic** for request/response validation.
* **MySQL Connector** for direct SQL access.
* Structured to allow future extension with **authentication** or **pagination**.

---

## 📌 Endpoints Overview (examples)

* `/players/` → Get all players.
* `/players/{id}` → Get player details and their image.
* `/ratings/player/{player_id}` → All match ratings for one player.
* `/ratings/match/{match_id}` → Ratings of all players in a match.
* `/teams/{id}` → Team info and players.
* `/roles/` → Role metadata and names.
* `/ratings/role-distribution/{role_id}` → Rating histogram for a specific role.

---

## 🔒 Security

* All endpoints are **read-only** (GET only).
* **CORS policy** only allows requests from the official frontend.
* **.env** file separates database credentials and is excluded from Git.

---

## ✅ Development Setup

```bash
cd web/backend
python -m venv venv
venv\Scripts\activate         # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Access the docs at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 🌐 API Usage

The frontend (React) consumes this API to fetch data dynamically and visualize it. The backend is designed to remain stable and focused on data delivery. It does not perform scraping or calculations — those are handled offline and stored in the DB.

---

## 📎 Future Improvements

* Add caching for frequent queries.
* Implement pagination and query filters.
* Secure internal-only routes for future data updates.
* Add OpenAPI metadata customization for better docs.

&#x20;
