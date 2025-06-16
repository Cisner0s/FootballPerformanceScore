import { useState, useRef, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";

const STORAGE_KEY = "chat_button_position";

export default function FloatingNLPButton() {
  const navigate = useNavigate();

  /* ────────────────  ESTADOS PRINCIPALES  ──────────────── */
  const [open, setOpen]         = useState(false);
  const [query, setQuery]       = useState("");
  const [loading, setLoading]   = useState(false);
  const [closing, setClosing]   = useState(false);
  const [error, setError]       = useState("");

  const [messages, setMessages] = useState([]);
  const [found, setFound]       = useState([]);
  const [showList, setShowList] = useState(false);

  /* ────────────────  GESTIÓN DEL DRAG  ──────────────── */
  const bubbleRef = useRef(null);
  const dragInfo  = useRef({ dragging: false, offX: 0, offY: 0 });

  const defaultPos = () => ({
    left: window.innerWidth - 90,
    top : window.innerHeight - 90,
  });

  const [pos, setPos] = useState(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
      if (saved?.left >= 0 && saved?.top >= 0) return saved;
    } catch {}
    return defaultPos();
  });

  /* Corrige posición al redimensionar */
  useEffect(() => {
    const onResize = () =>
      setPos((p) => ({
        left: Math.min(p.left, window.innerWidth  - 80),
        top : Math.min(p.top,  window.innerHeight - 80),
      }));
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);

  /* Aplica left/top */
  useEffect(() => {
    if (bubbleRef.current) {
      bubbleRef.current.style.left = `${pos.left}px`;
      bubbleRef.current.style.top  = `${pos.top}px`;
    }
  }, [pos]);

  /* Drag handlers */
  const onDown = (e) => {
    dragInfo.current = {
      dragging: true,
      offX: e.clientX - pos.left,
      offY: e.clientY - pos.top,
    };
    document.body.style.userSelect = "none";
  };

  const onMove = useCallback((e) => {
    if (!dragInfo.current.dragging) return;
    setPos({
      left: e.clientX - dragInfo.current.offX,
      top : e.clientY - dragInfo.current.offY,
    });
  }, []);

  const onUp = useCallback(() => {
    if (!dragInfo.current.dragging) return;
    dragInfo.current.dragging = false;
    document.body.style.userSelect = "";
    localStorage.setItem(STORAGE_KEY, JSON.stringify(pos));
  }, [pos]);

  useEffect(() => {
    window.addEventListener("mousemove", onMove);
    window.addEventListener("mouseup",   onUp);
    return () => {
      window.removeEventListener("mousemove", onMove);
      window.removeEventListener("mouseup",   onUp);
    };
  }, [onMove, onUp]);

  /* ────────────────  MENSAJE INICIAL ──────────────── */
useEffect(() => {
  if (open && messages.length === 0) {
    setMessages([
      {
        role: "system",
        text: [
          "Hola, soy tu asistente futbolístico. Pregúntame por ejemplo:",
          "¿Qué tal lo ha hecho el Aston Villa?",
          "Dame un partido donde el Betis pierda",
          "Partidos en los que el Real Madrid marcó 3 goles",
          "Valoración de la temporada del Girona",
        ].join("\n"),
      },
    ]);
  }
}, [open, messages.length]);


  /* ────────────────  ENVÍO DE CONSULTA ──────────────── */
  const sendQuery = async () => {
    if (!query.trim()) return;

    setMessages((m) => [...m, { role: "user", text: query }]);
    setLoading(true);
    setError("");
    setShowList(false);
    setFound([]);

    try {
      /* NLP → filtros */
      const nlpRes = await fetch("/api/nlp/match-query", {
        method : "POST",
        headers: { "Content-Type": "application/json" },
        body   : JSON.stringify({ query }),
      });

      if (!nlpRes.ok) {
        const errText = await nlpRes.text();
        console.error("Error NLP:", errText);
        setMessages((m) => [
          ...m,
          { role: "system", text: "Ocurrió un problema interpretando tu consulta." },
        ]);
        return;
      }

      const parsed  = await nlpRes.json();
      const filters = parsed.filters || {};
      console.log("Filtros NLP:", filters);

      /* Resumen + opinión */
      if (filters.summary && filters.team_id) {
        try {
          const res = await fetch(`/matches/opinion_by_team?team_id=${filters.team_id}`);
          const data = await res.json();
          setMessages((m) => [
            ...m,
            { role: "system", text: data.summary || "No hay resumen disponible." },
            { role: "system", text: data.opinion || "No hay valoración disponible." },
          ]);
        } catch (err) {
          console.error("Error opinion:", err);
          setMessages((m) => [
            ...m,
            { role: "system", text: "No se pudo generar la valoración del equipo." },
          ]);
        }
        setLoading(false);
        setQuery("");
        return;
      }

      /* Búsqueda de partidos */
      if (!filters.team_id) {
        setMessages((m) => [
          ...m,
          { role: "system", text: "No pude identificar el equipo. Intenta de nuevo." },
        ]);
        setLoading(false);
        setQuery("");
        return;
      }

      const params  = new URLSearchParams(filters).toString();
      const mRes    = await fetch(`/matches/by_team_and_result?${params}`);

      if (!mRes.ok) {
        throw new Error();
      }

      const matches = await mRes.json();

      if (Array.isArray(matches) && matches.length) {
        setFound(matches);
        setShowList(true);
        setMessages((m) => [
          ...m,
          { role: "system", text: `Encontré ${matches.length} partido(s). Selecciona uno:` },
        ]);
      } else {
        setMessages((m) => [
          ...m,
          { role: "system", text: "No encontré partidos que coincidan con tu consulta." },
        ]);
      }
    } catch {
      setMessages((m) => [
        ...m,
        { role: "system", text: "Error procesando tu consulta." },
      ]);
    } finally {
      setLoading(false);
      setQuery("");
    }
  };

  /* ────────────────  RENDER  ──────────────── */
  return (
    <>
      {/* Botón flotante */}
      <div
        ref={bubbleRef}
        onMouseDown={onDown}
        className="fixed z-50 cursor-grab"
        style={{ left: pos.left, top: pos.top }}
      >
        <button
          onClick={() => setOpen(true)}
          className="w-14 h-14 rounded-full bg-gradient-to-br from-zinc-300 to-white
                     border-[3px] border-yellow-400 shadow-lg hover:scale-105 transition"
        >
          <img
            src="/assets/ChatGPT-Logo.svg.webp"
            alt="Chat"
            className="w-full h-full p-2 object-contain"
          />
        </button>
      </div>

      {/* Ventana de chat */}
      {open && (
        <div
          className={`fixed bottom-4 right-4 sm:right-6 sm:bottom-24 w-[92vw] sm:w-[400px] z-50
                      bg-gradient-to-br from-zinc-300 via-white to-zinc-450
                      border-2
                      border-yellow-400 rounded-2xl shadow-2xl p-4 transition-all duration-300
                      ${closing ? "animate-fade-out" : "animate-fade-up"}`}
        >
          {/* Cabecera centrada */}
          <header className="flex justify-center mb-4 relative">
            <h3 className="text-lg font-semibold text-black">Asistente</h3>
            <button
              onClick={() => {
                setClosing(true);
                setTimeout(() => {
                  setClosing(false);
                  setOpen(false);
                }, 300);
              }}
              className="absolute right-0 top-0 text-xl font-bold text-yellow-400 hover:text-red-500"
            >
              ×
            </button>
          </header>

          {/* Conversación */}
          <section className="max-h-[320px] overflow-y-auto flex flex-col gap-2 mb-3 pr-1">
            {messages.map((m, i) => (
              <div
                key={i}
                className={`px-4 py-2 rounded-xl text-sm max-w-[90%] text-white ${
                  m.role === "user"
                    ? "self-end bg-[#35373e]"
                    : "self-start bg-[#1d1f29]"
                }`}
              >
                {m.text.split("\n").map((line, i) => (
                <span key={i}>
                    {line}
                    <br />
                </span>
                ))}
              </div>
            ))}

            {/* Indicador de carga */}
            {loading && (
              <div className="self-start bg-[#1d1f29] text-white px-4 py-2 rounded-xl text-sm max-w-[90%] animate-pulse">
                ...
              </div>
            )}
          </section>

          {/* Lista de partidos */}
          {showList && (
            <section className="max-h-[300px] overflow-y-auto flex flex-col gap-2 mb-3 pr-1">
              {found.map((match) => (
                <button
                  key={match.match_id}
                  onClick={() => {
                    navigate(`/match/${match.match_id}`);
                    setOpen(false);
                  }}
                  className="w-full flex items-center justify-between
                             bg-[#14161d] hover:bg-[#1d1f29] rounded-lg px-4 py-2
                             transition shadow-md text-white"
                >
                  <div className="flex items-center gap-2">
                    {match.home_team_image && (
                      <img src={match.home_team_image} className="w-6 h-6 object-contain" />
                    )}
                    <span className="text-sm">{match.home_team_name}</span>
                  </div>

                  <div className="flex flex-col items-center text-xs font-semibold">
                    <span>{match.home_score} - {match.away_score}</span>
                    <span className="opacity-60">
                      {new Date(match.match_date).toLocaleDateString()}
                    </span>
                  </div>

                  <div className="flex items-center gap-2">
                    <span className="text-sm">{match.away_team_name}</span>
                    {match.away_team_image && (
                      <img src={match.away_team_image} className="w-6 h-6 object-contain" />
                    )}
                  </div>
                </button>
              ))}
            </section>
          )}

          {/* Input y botón */}
          <input
            className="input input-bordered w-full mb-2 bg-zinc-700 text-white placeholder-gray-300"
            placeholder="Preguntame algo..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && sendQuery()}
          />

          <button
            className="btn w-full bg-black hover:bg-yellow-600 text-white font-bold"
            disabled={loading || !query.trim()}
            onClick={sendQuery}
          >
            {loading ? "Buscando..." : "Enviar"}
          </button>

          {error && <p className="text-red-500 text-sm mt-2">{error}</p>}
        </div>
      )}
    </>
  );
}
