import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

import CardGrid from "../components/common/CardGrid";
import LeagueCard from "../components/common/LeagueCard";
import TeamCard from "../components/common/TeamCard";
import BenchPlayers from "../components/match/BenchPlayers";
import Formation from "../components/match/Formation";
import LineupHeader from "../components/match/LineupHeader";
import PlayerModal from "../components/PlayerModal";
import { mapPositionsToLines } from "../utils/positionsMapping";
import { Info } from "lucide-react";

const STEP = {
  LEAGUE_OWN: 0,
  TEAM_OWN: 1,
  LEAGUE_RIVAL: 2,
  TEAM_RIVAL: 3,
  RESULT: 4,
};

export default function LineupPlannerPage() {
  // States
  const [step, setStep] = useState(STEP.LEAGUE_OWN);
  const [leagues, setLeagues] = useState([]);
  const [ownLeague, setOwnLeague] = useState(null);
  const [ownTeams, setOwnTeams] = useState([]);
  const [ownTeam, setOwnTeam] = useState(null);
  const [rivalLeague, setRivalLeague] = useState(null);
  const [rivalTeams, setRivalTeams] = useState([]);
  const [rivalTeam, setRivalTeam] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [data, setData] = useState(null);
  const [formIdx, setFormIdx] = useState(0);
  const [fadeClass, setFadeClass] = useState("opacity-100");
  const [ownTeamInfo, setOwnTeamInfo] = useState(null);
  const [rivalTeamInfo, setRivalTeamInfo] = useState(null);
  const [selectedPlayerId, setSelectedPlayerId] = useState(null);

  const navigate = useNavigate();

  // Fetch helpers
  const fetchLeagues = () =>
    fetch("/leagues/")
      .then((r) => r.json())
      .then(setLeagues)
      .catch(() => setLeagues([]));

  const fetchTeams = (leagueId, setter) =>
    fetch(`/leagues/${leagueId}/teams`)
      .then((r) => r.json())
      .then(setter)
      .catch(() => setter([]));

  const fetchTeamInfo = (teamId, setter) =>
    fetch(`/teams/${teamId}`)
      .then((r) => r.json())
      .then(setter)
      .catch(() => setter(null));

  // On mount
  useEffect(() => {
    fetchLeagues();
  }, []);

  // After selecting both teams
  useEffect(() => {
    if (!ownTeam || !rivalTeam) return;
    fetchTeamInfo(ownTeam.team_id, setOwnTeamInfo);
    fetchTeamInfo(rivalTeam.team_id, setRivalTeamInfo);
    calcLineup();
  }, [ownTeam, rivalTeam]);

  // Calculate lineup
  const calcLineup = () => {
    setLoading(true);
    setError("");
    fetch(
      `/recommendation/lineup/for/${ownTeam.team_id}/against/${rivalTeam.team_id}`
    )
      .then(async (r) => {
        const isJson = r.headers
          .get("content-type")
          ?.includes("application/json");
        if (!r.ok) {
          const txt = isJson
            ? JSON.stringify(await r.json())
            : await r.text();
          throw new Error(`HTTP ${r.status}: ${txt.slice(0, 200)}`);
        }
        if (!isJson) throw new Error("Respuesta no JSON");
        return r.json();
      })
      .then((res) => {
        setData(res);
        setFormIdx(0);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  // Fade transition on formation change
  useEffect(() => {
    setFadeClass("opacity-0");
    const t = setTimeout(() => setFadeClass("opacity-100"), 50);
    return () => clearTimeout(t);
  }, [formIdx]);

  // Map backend to Formation props
  const mapLineupToProps = (lineup) => {
    if (!lineup) return {};
    const gkRaw = lineup.find((p) => p.position === "GK");
    const fieldRaw = lineup.filter((p) => p.position !== "GK");

    const goalkeeper =
      gkRaw && {
        ...gkRaw,
        selected_position: "GK",
        selected_role: {
          role_id: gkRaw.role_id,
          role_name_es: gkRaw.role_name,
          rating: gkRaw.avg_rating,
        },
        stats: {
          jersey_number: gkRaw.jersey_number,
          ...(gkRaw.aggregated_stats || {}),
        },
      };

    const fieldPlayers = fieldRaw.map((p) => ({
      ...p,
      selected_position: p.position,
      selected_role: {
        role_id: p.role_id,
        role_name_es: p.role_name,
        rating: p.avg_rating,
      },
      stats: {
        jersey_number: p.jersey_number,
        ...(p.aggregated_stats || {}),
      },
    }));

    return {
      goalkeeper,
      fieldPlayers,
      formation: mapPositionsToLines(
        fieldPlayers.map((p) => p.selected_position)
      ),
    };
  };

  // Render per step
  const renderStep = () => {
    switch (step) {
      case STEP.LEAGUE_OWN:
      case STEP.LEAGUE_RIVAL:
        return (
          <CardGrid>
            {leagues.map((lg) => (
              <LeagueCard
                key={lg.league_id}
                item={lg}
                onSelect={(l) => {
                  if (step === STEP.LEAGUE_OWN) {
                    setOwnLeague(l);
                    fetchTeams(l.league_id, setOwnTeams);
                    setStep(STEP.TEAM_OWN);
                  } else {
                    setRivalLeague(l);
                    fetchTeams(l.league_id, setRivalTeams);
                    setStep(STEP.TEAM_RIVAL);
                  }
                }}
              />
            ))}
          </CardGrid>
        );

      case STEP.TEAM_OWN:
      case STEP.TEAM_RIVAL:
        const list = step === STEP.TEAM_OWN ? ownTeams : rivalTeams;
        return (
          <CardGrid>
            {list.map((tm) => (
              <TeamCard
                key={tm.team_id}
                item={tm}
                onSelect={(t) => {
                  if (step === STEP.TEAM_OWN) {
                    setOwnTeam(t);
                    setStep(STEP.LEAGUE_RIVAL);
                  } else {
                    setRivalTeam(t);
                    setStep(STEP.RESULT);
                  }
                }}
              />
            ))}
          </CardGrid>
        );

      case STEP.RESULT:
        if (!data) return null;
        const entry = data.formations[formIdx];
        const { goalkeeper, fieldPlayers, formation: formDef } =
          mapLineupToProps(entry.lineup);

        return (
          <>
            {ownTeamInfo && rivalTeamInfo && (
              <LineupHeader
                ownTeam={ownTeamInfo}
                rivalTeam={rivalTeamInfo}
                formation={entry.formation}
                average={entry.average}
              />
            )}
            {error && <p className="text-red-500 text-sm">{error}</p>}

            {entry.bench && (
              <div className="mt-4">
                <BenchPlayers
                  substitutes={entry.bench}
                  onPlayerClick={(p) => setSelectedPlayerId(p.player_id)}
                />
              </div>
            )}

            {data.formations.length > 1 && (
              <div className="flex items-center justify-center gap-3 mt-4">
                <button
                  className="btn btn-circle btn-sm"
                  disabled={formIdx === 0}
                  onClick={() => setFormIdx((i) => Math.max(i - 1, 0))}
                >
                  ←
                </button>
                <span className="text-xs text-neutral-400">
                  {formIdx + 1} / {data.formations.length}
                </span>
                <button
                  className="btn btn-circle btn-sm"
                  disabled={formIdx === data.formations.length - 1}
                  onClick={() =>
                    setFormIdx((i) =>
                      Math.min(i + 1, data.formations.length - 1)
                    )
                  }
                >
                  →
                </button>
              </div>
            )}

            {/* Aquí aplicamos la animación cada vez que cambia formIdx */}
            <div
              key={formIdx}
              className={`flex justify-center px-4 mt-6 transition-opacity duration-500 animate-fade-slide-in ${fadeClass}`}
            >
              <div className="relative w-[900px]">
                <div className="relative bg-neutral-800/80 rounded-xl border border-neutral-700 shadow-lg p-4">
                  <Formation
                    goalkeeper={goalkeeper}
                    fieldPlayers={fieldPlayers}
                    formation={formDef}
                    onPlayerClick={(p) => setSelectedPlayerId(p.player_id)}
                  />
                </div>
              </div>
            </div>
          </>
        );

      default:
        return null;
    }
  };

  return (
    <>
      <Navbar />
      <div className="pt-24 px-6 pb-10 bg-base-200 min-h-screen text-base-content">
        <div className="max-w-5xl mx-auto space-y-6">
          {/* Header con icono de info */}
          <div className="flex justify-center items-center space-x-2">
            <h1 className="text-3xl font-bold">Planificador de alineación</h1>
            <div
              className="tooltip tooltip-right"
              data-tip="El sistema analiza el rendimiento histórico de tu equipo contra distintos rivales, clasifica a los equipos en clusters tácticos y genera la mejor alineación basada en estadísticas."
            >
              <Info className="w-6 h-6 text-white" />
            </div>
          </div>

          {renderStep()}
        </div>
      </div>

      {/* Modal de jugador */}
      {selectedPlayerId && (
        <PlayerModal
          playerId={selectedPlayerId}
          onClose={() => setSelectedPlayerId(null)}
        />
      )}

      <Footer />
    </>
  );
}
