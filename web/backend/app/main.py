from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api import players, ratings, matches, teams, leagues, roles, positions, goalkeeper_stats, stats, chat, recommendation

app = FastAPI(
    title="Football Performance Score API",
    description="REST API for retrieving player, match, and rating data.",
    version="1.0.0"
)

# CORS configuration
origins = [
    "http://localhost:5173",  # Vite default port
    "http://127.0.0.1:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(players.router, prefix="/players", tags=["Players"])
app.include_router(ratings.router, prefix="/ratings", tags=["Ratings"])
app.include_router(matches.router, prefix="/matches", tags=["Matches"])
app.include_router(teams.router, prefix="/teams", tags=["Teams"])
app.include_router(leagues.router, prefix="/leagues", tags=["Leagues"])
app.include_router(roles.router, prefix="/roles", tags=["Roles"])
app.include_router(positions.router, prefix="/positions", tags=["Positions"])
app.include_router(stats.router, prefix="/stats", tags=["Stats"])
app.include_router(goalkeeper_stats.router, prefix="/goalkeeper_stats", tags=["Goalkeeper_stats"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])
app.include_router(recommendation.router, prefix="/recommendation", tags=["Recommendation"])

