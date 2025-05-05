# 📄 Web Application for Football Performance Score (TFG)

This project is the web deployment of the Football Performance Scoring System, developed as part of a final degree project. It allows any user to explore football players' ratings through a modern, interactive, and analytical interface.

---

## 📂 Project Structure

/ule-footballperformancescore/
├── src/                    # Existing Python modules for scraping, metrics, and rating systems
│   ├── gk_rating_system/       # Goalkeeper performance system
│   ├── field_player_rating_system/  # Field player rating modules
│   ├── auxiliary_metrics_calculator/ # Auxiliary team/player metrics
│   └── ...                      # Other logic and processing modules
├── web/                    # Web application layer
│   ├── backend/                # FastAPI backend exposing data via REST API
│   └── frontend/               # React + Vite frontend visualizing the ratings

All modules (scraping, metric calculation, storage...) are executed locally and populate the MySQL database, which the web app reads from.

---

## 🔹 Technologies and Architecture

* Two main components: **React frontend** and **FastAPI backend**, communicating via HTTP.
* A relational **MySQL** database stores all scraped and calculated data.
* The full stack is deployed using **Render.com**.

---

## 🔹 Frontend (React + Vite)

* Developed with **React** and **Vite** for fast development and bundling.
* Styled using **Tailwind CSS** for a responsive, modern UI.
* **Visx** is used for fast and flexible SVG-based charts.
* Navigation is handled with **React Router DOM**.
* Supports **i18n** with English and Spanish using `react-i18next`.
* Fully responsive SPA (Single Page Application).
* Loads player/team images from URLs stored in the DB.

---

## 🔹 Backend (FastAPI)

* Written with **FastAPI** to create a high-performance REST API.
* Served via **Uvicorn**, an ASGI-compatible server.
* Data serialization and validation is handled by **Pydantic**.
* Connects to **MySQL** using **SQLAlchemy** and `mysql-connector-python`.
* Exposes endpoints like `/api/players`, `/api/teams`, `/api/matches`, `/api/ratings`, etc.

---

## 🔹 Core Functionalities

* Player performance visualized on a football pitch.
* Performance distributions per role (normalized histograms).
* Match-based and player-based exploration of ratings.
* Internationalization (English / Spanish).
* Beautiful modern UI inspired by professional-grade tools.

---

## 🔐 Security Model

* CORS restricted to frontend domain.
* Read-only public API (no modification of database).
* All input/output sanitized and validated with **Pydantic**.
* Supports future extension to **JWT-based auth** for restricted endpoints.

---

## 🚀 Deployment Strategy

* Hosted publicly using **Render.com**:
  * Backend as a FastAPI service (with or without Docker).
  * Frontend as a static build (`npm run build`) deployed on Render or Vercel.
* **Docker** can optionally be used for containerization and reproducibility.

---

## ⚙️ Data Pipeline Execution

* All data (scraping, metric calculation, rating generation) is performed locally through existing CLI scripts or Python modules in `src/`.
* A unified `main.py` pipeline script may optionally be used to automate the full flow.
* This pipeline populates the MySQL DB which is then served by the web app.

---

## 📚 Documentation

* API documentation auto-generated via FastAPI’s **Swagger UI**.
* Full explanation of the stack, data model, and architecture will be included in the final thesis.
* This README serves as a technical overview for reviewers and evaluators.

