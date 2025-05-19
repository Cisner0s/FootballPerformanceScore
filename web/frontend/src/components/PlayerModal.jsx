import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

export default function PlayerModal({ playerId, onClose }) {
  const [player, setPlayer] = useState(null);
  const [positions, setPositions] = useState([]);
  const [positionsInMatch, setPositionsInMatch] = useState([]);
  const [matches, setMatches] = useState([]);
  const [loading, setLoading] = useState(true);

  const navigate = useNavigate();

  useEffect(() => {
    if (!playerId) return;

    const fetchData = async () => {
      try {
        const playerRes = await fetch(`/players/${playerId}`);
        const playerData = await playerRes.json();
        setPlayer(playerData);

        const posRes = await fetch(`/players/${playerId}/positions`);
        const posData = await posRes.json();
        setPositions(posData);

        const posInMatchRes = await fetch(`/players/${playerId}/positions_in_match`);
        const posInMatchData = await posInMatchRes.json();
        setPositionsInMatch(posInMatchData);

        const matchRes = await fetch(`/players/${playerId}/matches_summary`);
        const matchData = await matchRes.json();
        if (Array.isArray(matchData)) {
          setMatches(matchData);
        } else {
          console.error("Respuesta inesperada:", matchData);
          setMatches([]);
        }
      } catch (err) {
        console.error("Error loading player modal:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [playerId]);

  const calculateAge = (birthDate) => {
    const birth = new Date(birthDate);
    const now = new Date();
    const years = now.getFullYear() - birth.getFullYear();
    const hasHadBirthday =
      now.getMonth() > birth.getMonth() ||
      (now.getMonth() === birth.getMonth() && now.getDate() >= birth.getDate());
    return hasHadBirthday ? years : years - 1;
  };

  const uniqueMatches = matches
    .reduce((acc, match) => {
      if (!acc.some(m => m.match_id === match.match_id)) acc.push(match);
      return acc;
    }, [])
    .sort((a, b) => new Date(a.match_date) - new Date(b.match_date));

  if (loading || !player) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center">
      <div className="bg-neutral text-neutral-content w-[90%] max-w-6xl h-[90%] rounded-xl shadow-2xl flex overflow-hidden">
        {/* Left panel */}
        <div className="w-2/3 p-6 flex flex-col overflow-hidden">
          {/* Header */}
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-3xl font-bold">
              {player.first_name} {player.last_name}
            </h2>
            <button onClick={onClose} className="btn btn-sm btn-circle btn-ghost text-lg">✕</button>
          </div>

          {/* Info */}
          <div className="space-y-1 text-base leading-relaxed">
            <p><span className="font-semibold">Nacionalidad:</span> {player.nationality}</p>
            <p>
              <span className="font-semibold">Fecha de nacimiento:</span> {player.birth_date}
              {" "}({calculateAge(player.birth_date)} años)
            </p>
            <p><span className="font-semibold">Posiciones habituales:</span> {
              positions.map(p => p.name_es || p.name).join(", ")
            }</p>
            <div className="mt-2">
              <span className="font-semibold">Posiciones asumidas en partidos:</span>
              {positionsInMatch.length > 0 ? (
                <ul className="list-disc list-inside mt-1 text-sm">
                  {Object.entries(
                    positionsInMatch.reduce((acc, curr) => {
                      const key = curr.position?.name_es || curr.position?.name || "Desconocida";
                      acc[key] = (acc[key] || 0) + 1;
                      return acc;
                    }, {})
                  ).map(([position, count]) => (
                    <li key={position}>
                      {position} ({count} {count === 1 ? "vez" : "veces"})
                    </li>
                  ))}
                </ul>
              ) : (
                <span className="ml-1">No disponible</span>
              )}
            </div>
            <p className="mt-2"><span className="font-semibold">Rating medio:</span> {
              uniqueMatches.length > 0
                ? (
                    uniqueMatches
                      .map(m => parseFloat(m.rating))
                      .filter(r => !isNaN(r))
                      .reduce((a, b) => a + b, 0) / uniqueMatches.length
                  ).toFixed(2)
                : "No disponible"
            }</p>
          </div>

          {/* Partidos */}
          <div className="mt-6 flex-1 flex flex-col overflow-hidden">
            <h3 className="text-lg font-semibold mb-2">Partidos disputados</h3>
            <div className="overflow-y-auto flex-1 space-y-3 pr-2">
              {uniqueMatches.map((match) => (
                <button
                  key={match.match_id}
                  className="w-full relative bg-base-200 hover:bg-primary/20 transition rounded-lg p-3 flex items-center justify-between text-left"
                  onClick={() => {
                    onClose();
                    navigate(`/match/${match.match_id}`);
                  }}
                >
                  <div className="flex items-center gap-2">
                    {match.home_team_image && (
                      <img src={match.home_team_image} className="w-6 h-6 object-contain" />
                    )}
                    <span>{match.home_team_name}</span>
                  </div>

                  <div className="absolute left-1/2 -translate-x-1/2 text-center leading-tight">
                    <div className="font-bold text-sm">
                      {match.home_score} - {match.away_score}
                    </div>
                    <div className="text-xs opacity-60">
                      {new Date(match.match_date).toLocaleDateString()}
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <span>{match.away_team_name}</span>
                    {match.away_team_image && (
                      <img src={match.away_team_image} className="w-6 h-6 object-contain" />
                    )}
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Right panel */}
        <div className="w-1/3 bg-base-200 flex items-center justify-center relative overflow-hidden">
          {player.team?.image_path && (
            <img
              src={player.team.image_path}
              alt="Fondo escudo"
              className="absolute inset-0 w-full h-full object-cover object-center opacity-50 blur-sm scale-[1.4] pointer-events-none"
            />
          )}

          <div className="relative z-10">
            <img
              src={player.image_path || "/assets/Avatar.svg"}
              alt="Jugador"
              className="w-48 h-48 object-cover rounded-full ring-4 ring-primary ring-offset-2 shadow-xl"
            />
          </div>
        </div>
      </div>
    </div>
  );
}
