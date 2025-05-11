import { useState, useEffect, useRef } from "react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import LeagueExpandedView from "../components/LeagueExpandedView";
import TeamExpandedView from "../components/TeamExpandedView";

const leagues = [
  {
    id: "2",
    name: "La Liga",
    image: "/assets/LaLigaCirculo.svg",
    hoverMedia: "/assets/videos/LaLiga.gif",
  },
  {
    id: "1",
    name: "Premier League",
    image: "/assets/premier-league.png",
    hoverMedia: "/assets/videos/PremierLeague.gif",
  },
  {
    id: "3",
    name: "Serie A",
    image: "/assets/Serie_A_Circulo.svg",
    hoverMedia: "/assets/videos/SerieA.gif",
  },
];

function LeaguePanel({ name, image, hoverMedia, onClick }) {
  const ref = useRef(null);
  const [inView, setInView] = useState(false);

  useEffect(() => {
    const obs = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setInView(true);
          obs.disconnect();
        }
      },
      { threshold: 0.3 }
    );
    if (ref.current) obs.observe(ref.current);
    return () => obs.disconnect();
  }, []);

  const isGif = hoverMedia.toLowerCase().endsWith(".gif");

  return (
    <div
      ref={ref}
      onClick={onClick}
      className={`
        relative group overflow-hidden rounded-2xl
        transition-all duration-300 ease-out transform
        ${inView ? "animate-fade-up" : "opacity-0 translate-y-4"}
        hover:scale-[1.05] hover:z-10
      `}
    >
      <img
        src={image}
        alt={name}
        loading="lazy"
        className="absolute inset-0 w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
      />
      {isGif ? (
        <img
          src={hoverMedia}
          alt={`${name} animado`}
          className="absolute inset-0 w-full h-full object-cover opacity-0 transition-opacity duration-500 group-hover:opacity-100"
        />
      ) : (
        <video
          src={hoverMedia}
          className="absolute inset-0 w-full h-full object-cover opacity-0 transition-opacity duration-500 group-hover:opacity-100"
          autoPlay
          muted
          loop
          playsInline
        />
      )}
      <div className="absolute inset-0 bg-transparent group-hover:bg-black/20 transition-colors duration-500" />
      <div className="
        absolute bottom-4 left-1/2 transform -translate-x-1/2
        bg-black/60 text-white rounded-lg px-3 py-1 text-sm
        opacity-0 group-hover:opacity-100 transition-opacity duration-300
      ">
        {name}
      </div>
    </div>
  );
}

export default function Ligas() {
  const gridRef = useRef(null);
  const expandedRef = useRef(null);
  const teamExpandedRef = useRef(null);

  const [forceShowNav, setForceShowNav] = useState(false);
  const [selectedLeague, setSelectedLeague] = useState(null);
  const [teams, setTeams] = useState([]);
  const [closing, setClosing] = useState(false);

  const [selectedTeam, setSelectedTeam] = useState(null);
  const [teamPlayers, setTeamPlayers] = useState([]);
  const [teamClosing, setTeamClosing] = useState(false);

  useEffect(() => {
    const handleClick = (e) => {
      if (gridRef.current && !gridRef.current.contains(e.target)) {
        setForceShowNav(true);
      }
    };
    document.addEventListener("click", handleClick);
    return () => document.removeEventListener("click", handleClick);
  }, []);

  useEffect(() => {
    if (!selectedLeague) {
      setTeams([]);
      return;
    }
    fetch(`/leagues/${selectedLeague.id}/teams`)
      .then((res) => res.json())
      .then((data) => setTeams(data))
      .catch(() => setTeams([]))
      .finally(() => {
        setTimeout(() => {
          expandedRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 100);
      });
  }, [selectedLeague]);

  useEffect(() => {
    if (!selectedTeam) {
      setTeamPlayers([]);
      return;
    }
    console.log("📦 selectedTeam ha cambiado:", selectedTeam);
    fetch(`/teams/${selectedTeam.team_id}/players`)
      .then((res) => res.json())
      .then((data) => {
        setTeamPlayers(data);
        setTimeout(() => {
          teamExpandedRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 100);
      })
      .catch(() => setTeamPlayers([]));
  }, [selectedTeam]);

  return (
    <>
      <Navbar forceShow={forceShowNav} />

      <div className="pt-10 bg-base-200 min-h-screen text-base-content px-6">
        {/* Grid de ligas */}
        <div
          ref={gridRef}
          className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 max-w-7xl mx-auto h-[calc(100vh-5rem)]"
        >
          {leagues.map((league) => (
            <LeaguePanel
              key={league.id}
              {...league}
              onClick={() => setSelectedLeague(league)}
            />
          ))}
        </div>

        {/* Vista expandida de liga */}
        {selectedLeague && (
          <>
            <LeagueExpandedView
              league={selectedLeague}
              teams={teams}
              refProp={expandedRef}
              closing={closing}
              onClose={() => {
                setClosing(true);
                setTimeout(() => {
                  setSelectedLeague(null);
                  setClosing(false);
                  window.scrollTo({ top: 0, behavior: "smooth" });
                }, 500);
              }}
              onTeamClick={(team) => {
                console.log("✔️ setSelectedTeam:", team);
                setSelectedTeam(team);
              }}
            />
          </>
        )}

        {/* Vista expandida de plantilla del equipo */}
        {selectedTeam && (
          <TeamExpandedView
            team={selectedTeam}
            players={teamPlayers}
            closing={teamClosing}
            refProp={teamExpandedRef}
            onClose={() => {
              setTeamClosing(true);
              setTimeout(() => {
                setSelectedTeam(null);
                setTeamClosing(false);
                window.scrollTo({ top: 0, behavior: "smooth" });
              }, 500);
            }}
          />
        )}
      </div>

      <Footer />
    </>
  );
}
