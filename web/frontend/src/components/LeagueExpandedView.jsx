import { useEffect, useRef, useState } from "react";

export default function LeagueExpandedView({ league, teams, refProp, onClose, closing, onTeamClick }) {
  const sectionRef = useRef(null);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const timeout = setTimeout(() => setVisible(true), 50);
    return () => clearTimeout(timeout);
  }, []);

  useEffect(() => {
    const handleKey = (e) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [onClose]);

  const columns = 6;
  const remainder = teams.length % columns;
  const fullRows = teams.slice(0, teams.length - remainder);
  const lastRow = teams.slice(-remainder);

  return (
    <section
      ref={(el) => {
        sectionRef.current = el;
        if (typeof refProp === "function") refProp(el);
        else if (refProp) refProp.current = el;
      }}
      className={`
        w-full min-h-screen bg-base-100 px-10 py-14 rounded-t-3xl shadow-2xl mt-10 relative
        transition-all duration-500 ease-in-out
        ${visible && !closing ? "translate-y-0 opacity-100" : "translate-y-10 opacity-0"}
      `}
    >
      {/* Botón cerrar */}
      <button
        onClick={onClose}
        className="absolute top-6 right-6 text-base-content hover:text-error transition-transform hover:scale-125 text-3xl font-bold"
        aria-label="Cerrar vista de liga"
      >
        ×
      </button>

      {/* Cabecera */}
      <div className="flex flex-col items-center justify-center gap-6 mb-12">
        <img
          src={league.image}
          alt={league.name}
          className="w-24 h-24 object-contain drop-shadow"
        />
        <h2 className="text-5xl font-extrabold tracking-wide text-center pb-6">
          {league.name}
        </h2>
      </div>

      {/* Equipos con filas completas */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 lg:grid-cols-6 gap-10 max-w-6xl mx-auto">
        {fullRows.map((team) => (
          <div
            key={team.team_id}
            onClick={() => onTeamClick(team)}
            className="flex flex-col items-center text-center transition-transform duration-200 hover:scale-110 cursor-pointer"
          >
            <img
              src={team.image_path}
              alt={team.name}
              className="w-20 h-20 object-contain mb-3"
            />
            <span className="text-base font-medium">{team.name}</span>
          </div>
        ))}
      </div>

      {/* Última fila centrada */}
      {lastRow.length > 0 && (
        <div className="flex justify-center gap-30 mt-10 flex-wrap">
          {lastRow.map((team) => (
            <div
              key={team.team_id}
              onClick={() => onTeamClick(team)}
              className="flex flex-col items-center text-center transition-transform duration-200 hover:scale-110 cursor-pointer"
            >
              <img
                src={team.image_path}
                alt={team.name}
                className="w-20 h-20 object-contain mb-3"
              />
              <span className="text-base font-medium">{team.name}</span>
            </div>
          ))}
        </div>
      )}

      {/* Espacio inferior */}
      <div className="h-20" />
    </section>
  );
}
