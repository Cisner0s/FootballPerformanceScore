import { useState, useEffect, useCallback } from "react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import FilterControls from "../components/FilterControls";
import RatingPerRole from "../components/RatingPerRole";
import TopPlayersPanel from "../components/TopPlayersPanel";
import BottomPlayersPanel from "../components/BottomPlayersPanel";
import PlayerModal from "../components/PlayerModal";

export default function Graficas() {
  /* ───────────── Filtros globales ───────────── */
  const [filters, setFilters] = useState({
    positionId: null,
    roleId:     null,
    leagueId:   null,
    teamId:     null,
    playerId:   null,
  });

  /* Datos de distribución enviados a RatingPerRole
     (con esto evitamos que él vuelva a hacer fetch) */
  const [ratingData, setRatingData]   = useState([]);
  const [modalPlayerId, setModalPlayerId] = useState(null);

  /* Mantener referencia estable a la actualización de filtros */
  const handleFilterChange = useCallback(
    (newFilters) => setFilters((prev) => ({ ...prev, ...newFilters })),
    []
  );

  /* Cuando cambian los filtros cargamos los datos si hay roleId */
  useEffect(() => {
    if (!filters.roleId) {
      setRatingData([]);
      return;
    }

    const params = new URLSearchParams();
    if (filters.leagueId) params.append("league_id", filters.leagueId);
    if (filters.teamId)   params.append("team_id",   filters.teamId);
    if (filters.playerId) params.append("player_id", filters.playerId);

    fetch(`/ratings/distribution/details/role/${filters.roleId}?${params.toString()}`)
      .then((res) => {
        if (!res.ok) throw new Error("Respuesta de red incorrecta");
        return res.json();
      })
      .then(setRatingData)
      .catch((err) => {
        console.error("Error al cargar datos de rating:", err);
        setRatingData([]);
      });
  }, [filters]);

  /* ───────────── Render ───────────── */
  return (
    <>
      <Navbar />

      <div className="pt-24 px-3 pb-16 bg-base-200 min-h-screen">
        <h1 className="text-3xl font-bold text-center mb-8">
          Análisis de Distribución de Rendimiento
        </h1>

        <div className="flex flex-col lg:flex-row gap-6 w-full">
          {/* Panel izquierdo */}
          <div className="lg:w-64 w-full">
            <TopPlayersPanel
              roleId={filters.roleId}
              teamId={filters.teamId}
              leagueId={filters.leagueId}
              playerId={filters.playerId}
              onPlayerClick={setModalPlayerId}
            />
          </div>

          {/* Contenido central */}
          <div className="flex-1 space-y-8 min-w-0">
            <FilterControls onFiltersChange={handleFilterChange} />

            {filters.roleId && (
              <RatingPerRole
                roleId={filters.roleId}
                leagueId={filters.leagueId}
                teamId={filters.teamId}
                playerId={filters.playerId}
                /* Pasamos los datos ya cargados para que el
                   componente no haga otro fetch interno */
                rawData={ratingData}
              />
            )}
          </div>

          {/* Panel derecho */}
          <div className="lg:w-64 w-full">
            <BottomPlayersPanel
              roleId={filters.roleId}
              teamId={filters.teamId}
              leagueId={filters.leagueId}
              playerId={filters.playerId}
              onPlayerClick={setModalPlayerId}
            />
          </div>
        </div>
      </div>

      {/* Modal del jugador */}
      {modalPlayerId && (
        <PlayerModal
          playerId={modalPlayerId}
          onClose={() => setModalPlayerId(null)}
        />
      )}

      <Footer />
    </>
  );
}
