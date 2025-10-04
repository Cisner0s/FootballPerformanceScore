# ⚽ Football Performance Score

This project calculates and visualizes the performance rating of football players through an algorithmic scoring system, which considers the player’s assigned role during the match. The data is collected via web scraping, processed into metrics and ratings, and stored in a relational database. In its latest phase, the system includes a professional web interface.

---

## 📌 Project Description

The Football Performance Score gathers performance data from players and teams through scraping sports platforms. The collected information includes individual statistics, lineups, and match results. The system allows for detailed analysis that helps evaluate performance based on the tactical context of each player.

The entire process is automated and updates after each match.

---

## 🚀 Main Features

* Fully automated match data scraping.
* Tabular processing and scoring of player performance.
* Detailed role-based rating system for goalkeepers and field players.
* Dynamic dashboard (web app) for exploring teams, players, scores, and statistics.
* Match and team explorer with role-based distribution charts.
* Roster tracking and detection of player transfers.
* (Future) Automatic detection of matches to update data without manual input.

---

## 🧱 Project Structure

```
ule-footballperformancescore/
├── src/                   # Core pipeline logic: scraping, metrics, rating systems
│   ├── data_extraction/   # Match & player data scrapers and processors
│   ├── gk_rating_system/  # Goalkeeper performance metrics and scores
│   ├── field_player_rating_system/ # Field player metrics by role
│   ├── match_management/  # Interactive match selection tools (PyQt5)
├── data/                 # SQL scripts and database backups
├── docs/                 # Design documents and methodology
├── web/                  # Web application layer
│   ├── backend/          # FastAPI backend for REST API
│   └── frontend/         # React + Vite frontend with TailwindCSS and Visx
```

---

## 🔹 Backend (FastAPI)

* **FastAPI**: Lightweight and high-performance Python web framework.
* **Uvicorn**: ASGI server used to serve FastAPI apps.
* **Pydantic**: Used to validate request/response models.
* **MySQL + SQLAlchemy**: Interacts with the local database (migrating to PostgreSQL in deployment).
* **RESTful API**: Exposes endpoints for players, matches, roles, scores, and teams.

---

## 🔹 Frontend (React + Vite)

* **React**: Modern library for building user interfaces.
* **Vite**: Ultra-fast bundler and development server.
* **TailwindCSS**: Utility-first CSS framework for clean, responsive styling.
* **Visx**: Library for custom SVG charts and visualizations.
* **React Router DOM**: SPA navigation system.
* **Multilanguage support**: Switch between English and Spanish.

---

## 🔹 Database Layer

* MySQL (currently using **XAMPP** locally).
* Stores all entities: matches, teams, players, positions, roles, and performance ratings.
* In production, it will be migrated to **PostgreSQL** to support deployment with Render.

---

## 🧠 Scraper & Rating System

### `data_extraction/`

* Web scrapers for:

  * Leagues, teams, players, matches.
* Processing pipeline that transforms raw data into normalized tables.
* Utility scripts and error handling modules.

### `gk_rating_system/` & `field_player_rating_system/`

* Domain-specific calculators for goalkeepers and field players.
* Modular metric definitions based on position-specific roles.
* Final score normalization and storage.

### `match_management/`

* PyQt5 GUI for match selection, team tracking, and controlled scraping.
* Option to trigger full pipeline or partial updates.

---

## 📊 Frontend Functionalities

* Homepage with match and player explorer.
* Interactive pitch view with color-coded player ratings.
* Role-based performance distribution charts using Visx.
* Player profile with rating history and match breakdown.
* Responsive UI built with TailwindCSS.

---

## 🔐 Security & Access

* **CORS Policy**: Only allows communication from official frontend.
* **Read-only API**: No data is modified via frontend.
* **Pydantic validation**: Protects backend against malformed data.
* **JWT support ready**: Easy to extend with authentication if required.

---

## ⚙️ Installation (Local Development)

### Backend

```bash
cd web/backend
python -m venv venv
venv\Scripts\activate             # Windows
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend

```bash
cd web/frontend
npm install
npm run dev
```

---

## 📦 Requirements

* Python 3.10+
* Node.js (v18 or newer)
* MySQL (via XAMPP)
* \[requirements.txt] for backend
* \[package.json] for frontend dependencies

---

## 📁 Decision and Development Reports

- [1.DataSourceAnalysis.pdf](/uploads/0aca3b215f92572b90c92c90f7ee0a21/1._Data_Source_Analysis.pdf)
- [2.Pipeline Analysis.pdf](/uploads/6d9f267935ab3617b3b5fef5086f125e/2._Pipeline_Analysis.pdf)
- [3.Backlog.pdf](/uploads/1e5d2ef7097b3a393e175d32925f5105/3._Backlog.pdf)
- [4.Data Storage Strategy.pdf](/uploads/e6fade50b66188b4a4a556e8c4723d10/4._Data_storage_strategy.pdf)
- [5.Database Design.pdf](/uploads/31e081f0b3756c37d40aceff47bdd4f0/5._Database_design..pdf)
- [6.Scraping Analysis.pdf](/uploads/62e8f93ab2243d70a9a5084530888285/6._Scraping_Analysis..pdf)

---

## 🕒 Roadmap

* ✅ Refactor role-based metrics
* ✅ Create final score visualizations
* ✅ Build web interface
* ⟳ Migrate DB to PostgreSQL for deployment
* 📤 Deploy full stack to Render
* 🔐 Add role-restricted scraping management via command-line or protected dashboard

---

## 👥 Authors and Acknowledgments

* **Diego Cisneros Morales** – Lead Developer.
* **Víctor Paniagua Castro** – Project Mentor.
* **Álvaro Celada Celada** – Project Mentor.

---

## 📄 License

This project is licensed under the **MIT License**.
