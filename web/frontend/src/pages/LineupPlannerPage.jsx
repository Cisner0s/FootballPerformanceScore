import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import CardGrid from "../components/common/CardGrid";
import LeagueCard from "../components/common/LeagueCard";
import TeamCard from "../components/common/TeamCard";
import Formation from "../components/match/Formation";
import LineupHeader from "../components/match/LineupHeader";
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
  const [showAverages, setShowAverages] = useState(false);

  const [ownTeamInfo, setOwnTeamInfo] = useState(null);
  const [rivalTeamInfo, setRivalTeamInfo] = useState(null);

  const navigate = useNavigate();

  const fetchLeagues = () =>
    fetch("/leagues/")
      .then((r) => r.json())
      .then(setLeagues);

  const fetchTeams = (leagueId, setter) =>
    fetch(`/leagues/${leagueId}/teams`).then((r) => r.json()).then(setter);

  useEffect(() => {
    fetchLeagues();
  }, []);

  useEffect(() => {
    if (ownTeam && rivalTeam) {
      fetchTeamInfo(ownTeam.team_id, setOwnTeamInfo);
      fetchTeamInfo(rivalTeam.team_id, setRivalTeamInfo);
      calcLineup();
    }
  }, [ownTeam, rivalTeam]);

  const fetchTeamInfo = (teamId, setter) => {
    fetch(`/teams/${teamId}`)
      .then((res) => res.json())
      .then(setter)
      .catch(() => setter(null));
  };

  const calcLineup = () => {
    if (!ownTeam || !rivalTeam) return;
    setLoading(true);
    setError("");

    fetch(
      `/api/recommendation/lineup/for/${ownTeam.team_id}/against/${rivalTeam.team_id}`
    )
      .then(async (r) => {
        const isJson = r.headers
          .get("content-type")
          ?.includes("application/json");

        if (!r.ok) {
          const txt = isJson ? JSON.stringify(await r.json()) : await r.text();
          throw new Error(`HTTP ${r.status}: ${txt.slice(0, 200)}`);
        }
        if (!isJson) {
          const htmlSnippet = (await r.text()).slice(0, 200);
          throw new Error(`Respuesta no JSON: ${htmlSnippet}`);
        }
        return r.json();
      })
      .then(setData)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  const getFormationProps = () => {
    if (!data) return {};

    const gkRaw = data.lineup.find((p) => p.position === "GK");
    const fieldRaw = data.lineup.filter((p) => p.position !== "GK");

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
      formation: mapPositionsToLines(fieldPlayers.map((p) => p.selected_position)),
    };
  };

  const renderAverages = () => {
    if (!data?.all_formations_average) return null;
    return (
      <div className="mt-4 w-full max-w-md mx-auto bg-neutral-800 rounded-lg p-4 text-sm">
        {Object.entries(data.all_formations_average).map(([f, v]) => (
          <div key={f} className="flex justify-between py-0.5">
            <span>{f}</span>
            <span className="font-semibold">{v.toFixed(3)}</span>
          </div>
        ))}
      </div>
    );
  };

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
      case STEP.TEAM_RIVAL: {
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
      }

      case STEP.RESULT: {
        const { goalkeeper, fieldPlayers, formation } = getFormationProps();
        return (
          <>
            {data && ownTeamInfo && rivalTeamInfo && (
              <LineupHeader
                ownTeam={ownTeamInfo}
                rivalTeam={rivalTeamInfo}
                formation={data.best_formation}
                average={data.best_average}
              />
            )}

            {error && <p className="text-red-500 text-sm mt-4">{error}</p>}

            {data && (
              <>
                <div className="flex justify-center px-4 mt-6">
                  <div className="relative w-[900px]">
                    <div className="relative bg-neutral-800/80 rounded-xl border border-neutral-700 shadow-lg p-4">
                      <Formation goalkeeper={goalkeeper} fieldPlayers={fieldPlayers} formation={formation} />
                    </div>
                  </div>
                </div>

                <button className="btn btn-secondary btn-sm mt-6" onClick={() => setShowAverages((s) => !s)}>
                  {showAverages ? "Ocultar medias de todas las formaciones" : "Ver medias de todas las formaciones"}
                </button>
                {showAverages && renderAverages()}
              </>
            )}
          </>
        );
      }

      default:
        return null;
    }
  };

  return (
    <div className="pt-24 px-6 pb-10 bg-base-200 min-h-screen text-base-content">
      <div className="max-w-5xl mx-auto space-y-6">
        <div className="flex justify-between items-center">
          <h1 className="text-3xl font-bold">Planificador de alineación</h1>
          <button className="btn btn-sm" onClick={() => navigate(-1)}>
            ← Volver
          </button>
        </div>

        {renderStep()}
      </div>
    </div>
  );
}
