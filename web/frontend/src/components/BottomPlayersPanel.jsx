import { useEffect, useState } from "react";

export default function BottomPlayersPanel({ roleId, teamId, playerId, leagueId, onPlayerClick }) {
  const [players, setPlayers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const params = new URLSearchParams();
    if (roleId) params.append("role_id", roleId);
    if (teamId) params.append("team_id", teamId);
    if (playerId) params.append("player_id", playerId);
    if (leagueId) params.append("league_id", leagueId);

    setLoading(true);
    fetch(`/ratings/rankings/players/bottom?${params.toString()}`)
      .then(res => {
        if (!res.ok) throw new Error("Error del servidor");
        return res.json();
      })
      .then(setPlayers)
      .catch(err => {
        console.error("Error al cargar bottom jugadores:", err.message);
        setPlayers([]);
      })
      .finally(() => setLoading(false));
  }, [roleId, teamId, playerId, leagueId]);

  return (
    <div className="flex flex-col lg:h-[calc(100vh-8rem)]">
      <div className="flex-1 overflow-y-auto bg-base-100 shadow-md rounded-xl p-4 flex flex-col">
        <h2 className="text-lg font-semibold mb-3 text-center">Peores 10 jugadores</h2>

        {loading ? (
          <div className="flex justify-center mt-6">
            <span className="loading loading-ring loading-md text-error" />
          </div>
        ) : players.length === 0 ? (
          <p className="text-sm text-center text-gray-500">Sin jugadores disponibles.</p>
        ) : (
          <ul className={`grid flex-1 gap-2 animate-fade-slide-in`}>
            {players.map((p) => (
              <li
                key={p.player_id}
                className="grid grid-cols-[auto_1fr_auto] items-center gap-3 px-2 py-2 rounded hover:bg-base-200 cursor-pointer"
                onClick={() => onPlayerClick?.(p.player_id)}
              >
                <img
                  src={p.image_path || "/assets/Avatar.svg"}
                  alt={`${p.first_name} ${p.last_name}`}
                  className="w-10 h-10 rounded-full object-cover border"
                />
                <div className="truncate">
                  <div className="font-medium truncate">{p.first_name} {p.last_name}</div>
                  <div className="text-xs text-gray-500 truncate">{p.team_name}</div>
                </div>
                <div className="text-sm font-semibold text-right text-error w-12">
                  {p.avg_rating.toFixed(2)}
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
