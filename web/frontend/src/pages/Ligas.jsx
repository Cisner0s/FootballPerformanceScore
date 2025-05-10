// src/pages/Ligas.jsx
import { useState, useEffect, useRef } from "react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

// Tres ligas definidas estáticamente
const leagues = [
  {
    id: "laliga",
    name: "La Liga",
    image: "/assets/LaLigaCirculo.svg",
    hoverMedia: "/assets/videos/LaLiga.gif",
  },
  {
    id: "premier",
    name: "Premier League",
    image: "/assets/premier-league.png",
    hoverMedia: "/assets/videos/PremierLeague.gif",
  },
  {
    id: "seriea",
    name: "Serie A",
    image: "/assets/Serie_A.svg",
    hoverMedia: "/assets/videos/SerieA.gif",
  },
];

function LeaguePanel({ name, image, hoverMedia, onClick }) {
  const ref = useRef(null);
  const [inView, setInView] = useState(false);

  // Fade-up cuando entra en viewport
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
      {/* Imagen estática */}
      <img
        src={image}
        alt={name}
        loading="lazy"
        className="absolute inset-0 w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
      />

      {/* GIF o vídeo en hover */}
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

      {/* Overlay solo al hover */}
      <div className="absolute inset-0 bg-transparent group-hover:bg-black/20 transition-colors duration-500" />

      {/* Nombre de la liga */}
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

  const [forceShowNav, setForceShowNav] = useState(false);
  const [selectedLeague, setSelectedLeague] = useState(null);
  const [teams, setTeams] = useState([]);

  // Mostrar navbar al clickar fuera de los cuadros
  useEffect(() => {
    const handleClick = (e) => {
      if (gridRef.current && !gridRef.current.contains(e.target)) {
        setForceShowNav(true);
      }
    };
    document.addEventListener("click", handleClick);
    return () => document.removeEventListener("click", handleClick);
  }, []);

  // Al seleccionar liga: pedir equipos y hacer scroll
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

        {/* Sección expandida con equipos */}
        {selectedLeague && (
          <section
            ref={expandedRef}
            className="mt-10 max-w-7xl mx-auto bg-base-100 p-6 rounded-lg shadow-lg"
          >
            {/* Título centrado con logo */}
            <div className="flex items-center justify-center gap-2 mb-6">
              <img
                src={selectedLeague.image}
                alt={selectedLeague.name}
                className="w-10 h-10 object-contain"
              />
              <h2 className="text-2xl font-bold">{selectedLeague.name}</h2>
            </div>

            {/* Grid de escudos y nombres */}
            <div className="grid grid-cols-3 sm:grid-cols-4 md:grid-cols-6 lg:grid-cols-8 gap-4">
              {teams.map((team) => (
                <div
                  key={team.id}
                  className="flex flex-col items-center transition-transform duration-200 hover:scale-105"
                >
                  <img
                    src={team.logo}
                    alt={team.name}
                    className="w-12 h-12 object-contain mb-2"
                  />
                  <span className="text-sm text-center">{team.name}</span>
                </div>
              ))}
            </div>
          </section>
        )}
      </div>

      <Footer />
    </>
  );
}
