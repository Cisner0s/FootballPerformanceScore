import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import Formation from "../components/Match/Formation";
import MatchHeader from "../components/Match/MatchHeader";
import { mapPositionsToLines } from "../utils/positionsMapping";

export default function DetallesPartido() {
  const { matchId } = useParams();
  const [matchData, setMatchData] = useState(null);
  const [viewingTeam, setViewingTeam] = useState("home");

  useEffect(() => {
    fetch(`http://localhost:8000/matches/${matchId}/render-data`)
      .then((res) => {
        if (!res.ok) throw new Error("Error al cargar el partido");
        return res.json();
      })
      .then((data) => setMatchData(data))
      .catch((err) => {
        console.error("Error en fetch:", err);
        setMatchData(null);
      });
  }, [matchId]);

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

  // Portero con más minutos jugados
  const goalkeeper = teamPlayers
    .filter((p) =>
      p.positions.some((pos) => pos.abbreviation === "GK")
    )
    .sort((a, b) => (b.stats?.minutes_played || 0) - (a.stats?.minutes_played || 0))[0];

  const enrichedGoalkeeper =
    goalkeeper && goalkeeper.positions.length > 0
      ? {
          ...goalkeeper,
          selected_position: "GK",
          selected_role: goalkeeper.positions[0].roles.reduce((a, b) =>
            a.rating > b.rating ? a : b
          ),
        }
      : null;

  // Jugadores de campo más usados (por minutos jugados)
  const fieldPlayersRaw = teamPlayers
    .filter((p) => p.player_id !== goalkeeper?.player_id)
    .filter((p) => Array.isArray(p.positions) && p.positions.length > 0)
    .sort((a, b) => (b.stats?.minutes_played || 0) - (a.stats?.minutes_played || 0))
    .slice(0, 10);

  const selectedFieldPlayers = fieldPlayersRaw.map((player) => {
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
    selectedFieldPlayers.map((p) => p.selected_position)
  );

  return (
    <>
      <Navbar />

      <div className="bg-black text-white min-h-screen pt-20">
        <MatchHeader
          matchData={matchData}
          viewingTeam={viewingTeam}
          onToggle={() =>
            setViewingTeam(viewingTeam === "home" ? "away" : "home")
          }
        />

        <div className="relative mx-auto w-full max-w-[900px]">
          <img
            src="/assets/Campo de futbol.png"
            alt="Campo"
            className="w-full h-auto"
          />

          <Formation
            goalkeeper={enrichedGoalkeeper}
            fieldPlayers={selectedFieldPlayers}
            formation={formation}
          />
        </div>
      </div>

      <Footer />
    </>
  );
}
