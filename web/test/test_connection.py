# app/test_connection.py

from backend.app.db.database import SessionLocal
from sqlalchemy import text

try:
    db = SessionLocal()
    
    # Ejecutar consulta y extraer como diccionarios
    result = db.execute(text("SELECT * FROM players LIMIT 5"))
    players = result.mappings().all()  # <-- ESTA ES LA CLAVE

    print("✅ First 5 players:")
    for player in players:
        print(player)  # ya es un dict-like object

    db.close()
except Exception as e:
    print(f"❌ Connection failed: {e}")
