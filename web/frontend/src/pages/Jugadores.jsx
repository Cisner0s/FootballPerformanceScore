// src/pages/Jugadores.jsx
import { useEffect, useState, useRef, useCallback } from "react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import FilterPanel from "../components/FilterPanel";
import PlayerModal from "../components/PlayerModal";

const PLAYERS_PER_PAGE = 25;

export default function Jugadores() {
  const [allPlayers, setAllPlayers] = useState([]);
  const [visiblePlayers, setVisiblePlayers] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [error, setError] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [showFilters, setShowFilters] = useState(false);
  const [selectedPlayerId, setSelectedPlayerId] = useState(null);
  const loader = useRef(null);

  useEffect(() => {
    setSearchTerm("");
    setLoading(true);

    fetch("/players/featured")
      .then((res) => {
        if (!res.ok) throw new Error("Respuesta inválida del servidor");
        return res.json();
      })
      .then((data) => {
        if (!Array.isArray(data)) throw new Error("Respuesta inesperada del servidor");
        setAllPlayers(data);
        setVisiblePlayers(data.slice(0, PLAYERS_PER_PAGE));
        setPage(1);
        setError("");
      })
      .catch((err) => {
        console.error("Error cargando destacados:", err);
        setAllPlayers([]);
        setVisiblePlayers([]);
        setError("No se pudieron cargar los jugadores destacados.");
      })
      .finally(() => setLoading(false));
  }, []);

  const handleSearch = () => {
    if (!searchTerm.trim()) return;
    setLoading(true);

    let url = `/players/search?name=${encodeURIComponent(searchTerm)}`;

    fetch(url)
      .then((res) => {
        if (!res.ok) throw new Error("No players found");
        return res.json();
      })
      .then((data) => {
        if (!Array.isArray(data)) throw new Error("Respuesta inesperada del servidor");
        setAllPlayers(data);
        setVisiblePlayers(data.slice(0, PLAYERS_PER_PAGE));
        setPage(1);
        setError("");
      })
      .catch((err) => {
        console.error("Error en búsqueda:", err);
        setAllPlayers([]);
        setVisiblePlayers([]);
        setError("No se encontraron jugadores.");
      })
      .finally(() => setLoading(false));
  };

  const applyAdvancedFilters = (filters) => {
    setLoading(true);

    const params = new URLSearchParams();

    if (filters.positionId) params.append("position_id", filters.positionId);
    if (filters.roles.length) filters.roles.forEach(role => params.append("roles", role));
    if (filters.nationality) params.append("nationality", filters.nationality);
    if (filters.birthFrom) params.append("birth_from", filters.birthFrom);
    if (filters.birthTo) params.append("birth_to", filters.birthTo);
    if (filters.leagueId) params.append("league_id", filters.leagueId);
    if (filters.teamId) params.append("team_id", filters.teamId);
    params.append("min_rating", filters.minRating);
    params.append("max_rating", filters.maxRating);

    fetch(`/players/filter?${params.toString()}`)
      .then((res) => {
        if (!res.ok) throw new Error("Error al filtrar jugadores");
        return res.json();
      })
      .then((data) => {
        setAllPlayers(data);
        setVisiblePlayers(data.slice(0, PLAYERS_PER_PAGE));
        setPage(1);
        setError("");
      })
      .catch((err) => {
        console.error("Error aplicando filtros:", err);
        setAllPlayers([]);
        setVisiblePlayers([]);
        setError("No se encontraron jugadores con esos filtros.");
      })
      .finally(() => setLoading(false));
  };

  const loadMore = useCallback(() => {
    const nextPage = page + 1;
    const nextVisible = allPlayers.slice(0, nextPage * PLAYERS_PER_PAGE);
    if (nextVisible.length > visiblePlayers.length) {
      setVisiblePlayers(nextVisible);
      setPage(nextPage);
    }
  }, [page, allPlayers, visiblePlayers]);

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting) {
          loadMore();
        }
      },
      { threshold: 1 }
    );
    if (loader.current) observer.observe(loader.current);
    return () => observer.disconnect();
  }, [loadMore]);

  return (
    <>
      <Navbar />
      <FilterPanel
        show={showFilters}
        onClose={() => setShowFilters(false)}
        onApply={applyAdvancedFilters}
      />
      <div className="pt-24 px-6 pb-10 bg-base-200 min-h-screen">
        <div className="max-w-5xl mx-auto bg-base-100 rounded-xl p-6 shadow-md">
          <div className="flex flex-col sm:flex-row justify-center items-center mt-8 mb-10 gap-8 flex-wrap">
            <button
              className="bg-[#FFD700] text-black hover:bg-[#c9a618] rounded-full px-6 py-2"

              onClick={() => setShowFilters(true)}
            >
              Filtros
            </button>

            <div className="flex gap-4 w-full sm:w-auto justify-center">
              <input
                type="text"
                placeholder="Buscar jugador..."
                className="input input-bordered rounded-full w-full sm:w-64"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
              <button className="bg-[#FFD700] text-black hover:bg-[#c9a618] rounded-full px-6 py-2" onClick={handleSearch}>
                Buscar
              </button>
            </div>
          </div>

          {loading && (
            <div className="flex justify-center items-center mb-4 gap-2">
              <span className="loading loading-ring loading-sm" />
              <span className="loading loading-ring loading-md" />
              <span className="loading loading-ring loading-lg" />
              <span className="loading loading-ring loading-xl" />
            </div>
          )}

          {error && <p className="text-red-500 text-sm mb-4">{error}</p>}

          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-6">
            {visiblePlayers.map((player) => (
              <div
                key={player.player_id}
                className="text-center cursor-pointer hover:scale-105 transition"
                onClick={() => setSelectedPlayerId(player.player_id)}
              >
                <div className="relative w-24 h-24 mx-auto mb-2">
                  <img
                    src={player.image_path || "/assets/Avatar.svg"}
                    alt={`${player.first_name} ${player.last_name}`}
                    className="w-24 h-24 object-cover rounded-full border-2 border-base-content"
                  />
                  <img
                    src={player.team?.image_path || "/assets/Avatar.svg"}
                    alt="Escudo equipo"
                    className="absolute top-0 right-0 w-9 h-9 object-contain"
                  />
                </div>
                <p className="text-sm font-medium">
                  {player.first_name} {player.last_name}
                </p>
              </div>
            ))}
          </div>

          <div ref={loader} className="h-12 flex justify-center items-center mt-6">
            {visiblePlayers.length < allPlayers.length && !loading && (
              <span className="loading loading-spinner loading-md text-primary" />
            )}
          </div>
        </div>
      </div>

      {selectedPlayerId && (
        <PlayerModal playerId={selectedPlayerId} onClose={() => setSelectedPlayerId(null)} />
      )}

      <Footer />
    </>
  );
}
