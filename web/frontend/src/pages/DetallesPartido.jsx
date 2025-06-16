import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import Formation from "../components/match/Formation";
import MatchHeader from "../components/match/MatchHeader";
import BenchPlayers from "../components/match/BenchPlayers";
import PlayerPanel from "../components/match/PlayerPanel";
import PlayerModal from "../components/PlayerModal";
import PlayerStatsPanel from "../components/match/PlayerStatsPanel";
import { mapPositionsToLines } from "../utils/positionsMapping";

export default function DetallesPartido() {
  const { matchId } = useParams();
  const [matchData, setMatchData] = useState(null);
  const [viewingTeam, setViewingTeam] = useState("home");

  const [selectedPlayer, setSelectedPlayer] = useState(null); // para panel lateral
  const [statsPlayer, setStatsPlayer] = useState(null); // para estadísticas
  const [showPlayerModal, setShowPlayerModal] = useState(false);
  const [showStats, setShowStats] = useState(false);

  const [goalkeeper, setGoalkeeper] = useState(null);
  const [fieldPlayers, setFieldPlayers] = useState([]);

  useEffect(() => {
    fetch(`http://localhost:8000/matches/${matchId}/render-data`)
      .then((res) => {
        if (!res.ok) throw new Error("Error al cargar el partido");
        return res.json();
      })
      .then((data) => {
        setMatchData(data);

        const team =
          viewingTeam === "home" ? data.home_team : data.away_team;

        const teamPlayers = data.players.filter(
          (p) => p.team_id === team.team_id
        );

        const gk = teamPlayers
          .filter((p) =>
            p.positions.some((pos) => pos.abbreviation === "GK")
          )
          .sort((a, b) => (b.stats?.minutes_played || 0) - (a.stats?.minutes_played || 0))[0];

        const enrichedGK =
          gk && gk.positions.length > 0
            ? {
                ...gk,
                selected_position: "GK",
                selected_role: gk.positions[0].roles.reduce((a, b) =>
                  a.rating > b.rating ? a : b
                ),
              }
            : null;

        const field = teamPlayers
          .filter((p) => p.player_id !== gk?.player_id)
          .filter((p) => Array.isArray(p.positions) && p.positions.length > 0)
          .sort((a, b) => (b.stats?.minutes_played || 0) - (a.stats?.minutes_played || 0))
          .slice(0, 10)
          .map((player) => {
            const posObj = player.positions[0];
            const bestRole = posObj.roles.reduce((a, b) =>
              a.rating > b.rating ? a : b
            );

            return {
              ...player,
              selected_position: posObj.abbreviation,
              selected_role: bestRole,
            };
          });

        setGoalkeeper(enrichedGK);
        setFieldPlayers(field);
      })
      .catch((err) => {
        console.error("Error en fetch:", err);
        setMatchData(null);
      });
  }, [matchId, viewingTeam]);

  if (!matchData) {
    return (
      <div className="text-center text-white pt-24">Cargando partido...</div>
    );
  }

  const team =
    viewingTeam === "home" ? matchData.home_team : matchData.away_team;

  const teamPlayers = matchData.players.filter(
    (p) => p.team_id === team.team_id
  );

  const selectedIds = new Set([
    goalkeeper?.player_id,
    ...fieldPlayers.map((p) => p.player_id),
  ]);

  const substitutes = teamPlayers
    .filter((p) => !selectedIds.has(p.player_id))
    .filter((p) => p.stats?.minutes_played > 0)
    .sort((a, b) => (b.stats?.minutes_played || 0) - (a.stats?.minutes_played || 0))
    .map((player) => {
      const posObj = player.positions[0];
      const bestRole = posObj.roles.reduce((a, b) =>
        a.rating > b.rating ? a : b
      );

      return {
        ...player,
        selected_position: posObj.abbreviation,
        selected_role: bestRole,
      };
    });

  const formation = mapPositionsToLines(
    fieldPlayers.map((p) => p.selected_position)
  );

  const handleConfirmChanges = ({ player_id, position, role }) => {
    if (goalkeeper?.player_id === player_id) {
      setGoalkeeper((prev) => ({
        ...prev,
        selected_position: position,
        selected_role: role,
      }));
    } else {
      setFieldPlayers((prev) =>
        prev.map((p) =>
          p.player_id === player_id
            ? { ...p, selected_position: position, selected_role: role }
            : p
        )
      );
    }
  };

  const handleShowPlayerModal = (player) => {
    setSelectedPlayer(player);
    setShowPlayerModal(true);
    setShowStats(false);
  };

  const handleShowStats = () => {
    setStatsPlayer(selectedPlayer);
    setShowStats(true);
    setSelectedPlayer(null);
    setShowPlayerModal(false);
  };

  return (
    <>
      <Navbar />

      <div className="bg-black text-white min-h-screen pt-20 pb-16">
        <MatchHeader
          matchData={matchData}
          viewingTeam={viewingTeam}
          onToggle={() =>
            setViewingTeam(viewingTeam === "home" ? "away" : "home")
          }
        />

        <div className="flex justify-center px-4">
          <div className="relative w-[900px]">
            <div className="relative bg-neutral-800/80 rounded-xl border border-neutral-700 shadow-lg p-4">
              <Formation
                goalkeeper={goalkeeper}
                fieldPlayers={fieldPlayers}
                formation={formation}
                onPlayerClick={setSelectedPlayer}
              />
            </div>

            <div className="absolute top-4 -left-64">
              <BenchPlayers
                substitutes={substitutes}
                onPlayerClick={setSelectedPlayer}
              />
            </div>
          </div>
        </div>

        {showStats && statsPlayer && (
          <PlayerStatsPanel
            playerId={statsPlayer.player_id}
            matchId={matchId}
            player={statsPlayer}
            onClose={() => {
              setShowStats(false);
              setStatsPlayer(null);
            }}
          />
        )}
      </div>

      <Footer />

      <PlayerPanel
        player={selectedPlayer}
        isOpen={!!selectedPlayer}
        onClose={() => setSelectedPlayer(null)}
        onConfirm={handleConfirmChanges}
        onShowModal={handleShowPlayerModal}
        onShowStats={handleShowStats}
      />

      {showPlayerModal && selectedPlayer && (
        <PlayerModal
          playerId={selectedPlayer?.player_id}
          onClose={() => setShowPlayerModal(false)}
        />
      )}
    </>
  );
}
