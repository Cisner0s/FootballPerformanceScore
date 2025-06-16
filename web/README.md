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

### 💻 Local Development Setup

To run the application locally, you need to launch both the backend (FastAPI) and the frontend (React + Vite). You can do this from two terminal windows using the following commands:

#### 🔹 1. Launch the FastAPI Backend

Desde la raíz del proyecto (`/web`):

```bash
cd ule-footballperformancescore\web
uvicorn backend.app.main:app --reload
```

Esto iniciará el backend en: [http://127.0.0.1:8000](http://127.0.0.1:8000)

#### 🔹 2. Launch the React Frontend

Desde la carpeta `frontend`:

```bash
cd ule-footballperformancescore\web\frontend
npm run dev
```

Esto iniciará el frontend en: [http://localhost:5173](http://localhost:5173)

> Asegúrate de tener MySQL corriendo en segundo plano y correctamente configurado, y que los endpoints como `/leagues`, `/teams`, etc., estén correctamente proxificados en `vite.config.js`.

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

---

## 📆 Football Performance Score API - Endpoints Summary

### 👤 Players

| Endpoint                                          | Method | Description                                  |
| ------------------------------------------------- | ------ | -------------------------------------------- |
| `/players/`                                       | GET    | Devuelve todos los jugadores registrados     |
| `/players/by_team/{team_id}`                      | GET    | Devuelve todos los jugadores de un equipo    |
| `/players/search?name=xyz`                        | GET    | Busca jugadores por nombre o apellido        |
| `/players/{player_id}`                            | GET    | Devuelve un jugador por ID                   |
| `/players/{player_id}/match/{match_id}/positions` | GET    | Posiciones que jugó un jugador en un partido |

### 🏀 Teams

| Endpoint                   | Method | Description                     |
| -------------------------- | ------ | ------------------------------- |
| `/teams/`                  | GET    | Lista todos los equipos         |
| `/teams/{team_id}`         | GET    | Información de un equipo por ID |
| `/teams/{team_id}/players` | GET    | Jugadores del equipo            |
| `/teams/{team_id}/matches` | GET    | Partidos jugados por el equipo  |
| `/teams/{team_id}/metrics` | GET    | Métricas agregadas del equipo   |

### 🌍 Leagues

| Endpoint                       | Method | Description                   |
| ------------------------------ | ------ | ----------------------------- |
| `/leagues/`                    | GET    | Lista todas las ligas         |
| `/leagues/{league_id}`         | GET    | Información de una liga       |
| `/leagues/{league_id}/teams`   | GET    | Equipos de la liga            |
| `/leagues/{league_id}/metrics` | GET    | Métricas agregadas de la liga |

### ⚽ Matches

| Endpoint                               | Method | Description                      |
| -------------------------------------- | ------ | -------------------------------- |
| `/matches/`                            | GET    | Todos los partidos registrados   |
| `/matches/{match_id}`                  | GET    | Información de un partido por ID |
| `/matches/by_team/{team_id}`           | GET    | Partidos jugados por un equipo   |
| `/matches/by_league/{league_id}`       | GET    | Partidos de una liga             |
| `/matches/search/by_code/{match_code}` | GET    | Buscar partido por código        |
| `/matches/{match_id}/metrics`          | GET    | Métricas del partido             |
| `/{match_id}/render-data"`          | GET    | Todas las métricas del partido, incluidos jugadores, valoraciones y posiciones.             |

### 🔢 Ratings

| Endpoint                                                            | Method | Description                                                            |
| ------------------------------------------------------------------- | ------ | ---------------------------------------------------------------------- |
| `/ratings/fieldplayers/{player_id}/match/{match_id}/role/{role_id}` | GET    | Valoración de jugador de campo en partido y rol                        |
| `/ratings/goalkeepers/{player_id}/match/{match_id}/role/{role_id}`  | GET    | Valoración de portero en partido y rol                                 |
| `/ratings/fieldplayers/player/{player_id}/grouped`                  | GET    | Historial de valoraciones (campo), agrupado por partido                |
| `/ratings/goalkeepers/player/{player_id}/grouped`                   | GET    | Historial de valoraciones (portero), agrupado por partido              |
| `/ratings/fieldplayers/match/{match_id}/grouped_by_team`            | GET    | Valoraciones de jugadores de campo en un partido, agrupadas por equipo |
| `/ratings/goalkeepers/match/{match_id}/grouped_by_team`             | GET    | Valoraciones de porteros en un partido, agrupadas por equipo           |
| `/ratings/fieldplayers/role/{role_id}`                              | GET    | Ranking por rol (jugadores de campo)                                   |
| `/ratings/goalkeepers/role/{role_id}`                               | GET    | Ranking por rol (porteros)                                             |
| `/ratings/distribution/fieldplayers/role/{role_id}`                 | GET    | Distribución de ratings (jugadores de campo)                           |
| `/ratings/distribution/goalkeepers/role/{role_id}`                  | GET    | Distribución de ratings (porteros)                                     |

### 🧼 Roles

| Endpoint                           | Method | Description                        |
| ---------------------------------- | ------ | ---------------------------------- |
| `/roles/`                          | GET    | Lista todos los roles disponibles  |
| `/roles/{role_id}`                 | GET    | Información de un rol por ID       |
| `/roles/by_position/{position_id}` | GET    | Roles permitidos para una posición |

### ⚖️ Positions

| Endpoint                   | Method | Description                     |
| -------------------------- | ------ | ------------------------------- |
| `/positions/`              | GET    | Lista todas las posiciones      |
| `/positions/{position_id}` | GET    | Detalles de una posición por ID |

### 📊 Stats

| Endpoint                                            | Method | Description                                      |
| --------------------------------------------------- | ------ | ------------------------------------------------ |
| `/stats/{player_id}/match/{match_id}`               | GET    | Estadísticas generales del jugador en un partido |
| `/stats/{player_id}/match/{match_id}/defensive`     | GET    | Estadísticas defensivas del jugador              |
| `/stats/{player_id}/match/{match_id}/passing`       | GET    | Estadísticas de pases                            |
| `/stats/{player_id}/match/{match_id}/pass_types`    | GET    | Tipos de pase realizados                         |
| `/stats/{player_id}/match/{match_id}/possession`    | GET    | Estadísticas de posesión y conducción            |
| `/stats/{player_id}/match/{match_id}/miscellaneous` | GET    | Estadísticas variadas                            |
| `/stats/{player_id}/match/{match_id}/summary`       | GET    | Estadísticas resumen (goles, xG, acciones clave) |

### 🛡️ Goalkeeper Stats

| Endpoint                                         | Method | Description                                        |
| ------------------------------------------------ | ------ | -------------------------------------------------- |
| `/goalkeeper_stats/{player_id}/match/{match_id}` | GET    | Estadísticas completas de un portero en un partido |
