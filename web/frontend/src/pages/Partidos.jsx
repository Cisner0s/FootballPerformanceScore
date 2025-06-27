import { useEffect, useState, useRef } from "react";
import { useNavigate, Link } from "react-router-dom";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import MatchFilterPanel from "../components/MatchFilterPanel";

export default function Partidos() {
  /* ─────────── estado principal ─────────── */
  const [matches, setMatches] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showFilters, setShowFilters] = useState(false);
  const [centerIndex, setCenterIndex] = useState(0);
  const [isDragging, setIsDragging] = useState(false);
  const [startX, setStartX] = useState(0);

  /* refs y helpers */
  const scrollRef = useRef(null);
  const lastDirection = useRef(0);
  const navigate = useNavigate();

  /* ─────────── cargar partidos al montar ─────────── */
  useEffect(() => {
    fetch("/matches/rendered/all")
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data) => {
        const extended = [...data, ...data, ...data, ...data, ...data];
        setMatches(extended);
        setCenterIndex(Math.floor(extended.length / 2));
      })
      .catch(() => setMatches([]))
      .finally(() => setLoading(false));
  }, []);

  /* ─────────── aplicar filtros desde el panel ─────────── */
  const applyFilters = (filters) => {
    setLoading(true);
    const params = new URLSearchParams();
    if (filters.leagueId) params.append("league_id", filters.leagueId);
    if (filters.teamId) params.append("team_id", filters.teamId);
    if (filters.fromDate) params.append("from_date", filters.fromDate);
    if (filters.toDate) params.append("to_date", filters.toDate);
    if (filters.outcome) params.append("score", filters.outcome);

    fetch(`/matches/filter?${params.toString()}`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data) => {
        const extended = [...data, ...data, ...data, ...data, ...data];
        setMatches(extended);
        setCenterIndex(Math.floor(extended.length / 2));
        setTimeout(() => {
          scrollRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 100);
      })
      .catch(() => setMatches([]))
      .finally(() => setLoading(false));
  };

  /* ─────────── arrastre horizontal ─────────── */
  const handleMouseDown = (e) => {
    setIsDragging(true);
    setStartX(e.pageX);
  };
  const handleMouseMove = (e) => {
    if (!isDragging) return;
    const deltaX = e.pageX - startX;
    if (Math.abs(deltaX) > 40) {
      lastDirection.current = Math.sign(deltaX);
      setCenterIndex((prev) => prev - lastDirection.current);
      setStartX(e.pageX);
    }
  };
  const handleMouseUp = () => setIsDragging(false);
  const handleArrowClick = (dir) => setCenterIndex((prev) => prev + dir);

  /* lista visible */
  const visible = matches.length <= 15 ? matches : matches.slice(centerIndex - 7, centerIndex + 8);

  /* ─────────── render ─────────── */
  return (
    <>
      <Navbar />

      {/* barra superior con botones */}
      <div className="pt-24 px-6 pb-4 flex justify-center gap-4 bg-black">
        <button
              className="bg-[#FFD700] text-black hover:bg-[#c9a618] rounded-full px-6 py-2"
          onClick={() => setShowFilters(true)}
        >
          Filtros
        </button>

        {/* ahora se navega a la nueva página /lineup */}
        <Link to="/lineup" className="bg-[#c1c1c1] text-black hover:bg-[#656565] rounded-full px-6 py-2">
          Planificar alineación
        </Link>
      </div>

      {/* panel lateral de filtros */}
      <MatchFilterPanel
        show={showFilters}
        onClose={() => setShowFilters(false)}
        onApply={applyFilters}
      />

      {/* carrusel 3‑D */}
      <div
        className="relative w-full px-6 overflow-visible flex items-center justify-center bg-gradient-to-b from-black via-neutral to-base-300"
        ref={scrollRef}
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        style={{ cursor: isDragging ? "grabbing" : "grab", minHeight: "700px", paddingTop: "6rem", paddingBottom: "6rem" }}
      >
        <button onClick={() => handleArrowClick(-1)} className="absolute left-4 z-50 btn btn-circle btn-outline text-xl">❮</button>
        <button onClick={() => handleArrowClick(1)} className="absolute right-4 z-50 btn btn-circle btn-outline text-xl">❯</button>

        {loading ? (
          <div className="flex gap-2 items-center justify-center">
            <span className="loading loading-ring loading-xs" />
            <span className="loading loading-ring loading-sm" />
            <span className="loading loading-ring loading-md" />
            <span className="loading loading-ring loading-lg" />
            <span className="loading loading-ring loading-xl" />
          </div>
        ) : (
          <div className="flex items-center justify-center gap-0 relative" style={{ perspective: "2500px" }}>
            {visible.map((match, i) => {
              const offset = i - 7;
              const zIndex = 100 - Math.abs(offset);
              const scale = offset === 0 ? 1 : 0.85;
              const translateX = offset * 180;
              const translateZ = -Math.abs(offset) * 130;
              const rotateY = offset * -10;
              const opacity = Math.abs(offset) > 6 ? 0 : 1;

              return (
                <div
                  key={`${match.match_id}-${i}-${centerIndex}`}
                  className="transition-transform transition-opacity duration-500 absolute"
                  style={{
                    transform: `translateX(${translateX}px) translateZ(${translateZ}px) rotateY(${rotateY}deg) scale(${scale})`,
                    transformStyle: "preserve-3d",
                    zIndex,
                    opacity,
                    width: "378px",
                    height: "468px",
                    pointerEvents: offset === 0 ? "auto" : "none",
                  }}
                  onClick={() => offset === 0 && navigate(`/match/${match.match_id}`)}
                >
                  <div className="bg-black shadow-2xl rounded-3xl overflow-hidden border border-red-600 h-full relative flex flex-col">
                    <div className="text-center text-sm text-white opacity-70 font-medium pt-7 z-10">
                      {new Date(match.match_date).toLocaleDateString()}
                    </div>
                    <div className="text-center text-3xl font-semibold text-white pt-5 z-10">
                      {match.home_team_name}
                    </div>
                    <div className="flex w-full relative flex-[0_0_200px]">
                      <div className="w-1/2 h-full relative">
                        {match.home_team_image && (
                          <img src={match.home_team_image} alt="Home Team" className="absolute inset-0 w-full h-full object-contain object-center opacity-90 scale-90 pointer-events-none" />
                        )}
                      </div>
                      <div className="w-1/2 h-full relative">
                        {match.away_team_image && (
                          <img src={match.away_team_image} alt="Away Team" className="absolute inset-0 w-full h-full object-contain object-center opacity-90 scale-90 pointer-events-none" />
                        )}
                      </div>
                    </div>
                    <div className="text-center text-3xl font-semibold text-white z-10">
                      {match.away_team_name}
                    </div>
                    <div className="text-center text-3xl font-extrabold text-red-600 pt-[15px] z-10">
                      {match.home_score} - {match.away_score}
                    </div>
                    <div className="text-center text-l opacity-70 text-white pt-2 z-10">
                      Entrenadores: {match.home_manager} / {match.away_manager}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div className="h-32 bg-base-300" />
      <Footer />
    </>
  );
}
