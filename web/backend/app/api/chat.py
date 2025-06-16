from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from openai import OpenAI
import os, json

from backend.app.db.database import SessionLocal
from backend.app.db.models import Teams

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class NLPQuery(BaseModel):
    query: str

@router.post("/nlp/match-query")
def match_query(req: NLPQuery, db: Session = Depends(get_db)):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    teams = db.query(Teams).all()
    team_info = "\n".join([f"- {t.team_id}: {t.name}" for t in teams])

    prompt = (
        "Eres un asistente que interpreta preguntas sobre fútbol y las transforma "
        "en filtros JSON para una API REST. Devuelve directamente el `team_id` "
        "cuando reconozcas el equipo, incluso si el usuario lo escribe mal. "
        "Solo usa equipos reales de esta lista:\n\n"
        f"{team_info}\n\n"
        "Campos válidos:\n"
        "- team_id (obligatorio si se menciona un equipo)\n"
        "- result: win, draw, loss\n"
        "- from_date, to_date (formato YYYY-MM-DD)\n"
        "- score (formato 'X-Y')\n"
        "- min_goals_for: número mínimo de goles marcados por el equipo\n"
        "- summary: true (si el usuario quiere un resumen de rendimiento)\n\n"
        "Ejemplos:\n"
        "{ \"team_id\": 25, \"min_goals_for\": 3 }\n"
        "{ \"team_id\": 24, \"result\": \"win\", \"from_date\": \"2023-01-01\" }\n"
        "{ \"team_id\": 28, \"summary\": true }\n\n"
        "Responde solo con un JSON válido. No escribas explicaciones ni texto fuera del JSON."
    )

    try:
        user_query = req.query
        response = client.chat.completions.create(
            model="gpt-4.1",
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": user_query}
            ]
        )

        content = response.choices[0].message.content.strip()
        print("▶ Prompt:", user_query)
        print("▶ GPT output:", content)

        try:
            filters = json.loads(content)
        except Exception:
            filters = eval(content)

        print("▶ Filtros:", filters)
        return {"filters": filters}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OpenAI error: {e}")
