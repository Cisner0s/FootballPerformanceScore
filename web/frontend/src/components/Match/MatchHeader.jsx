export default function MatchHeader({ matchData, viewingTeam, onToggle }) {
  const home = matchData.home_team;
  const away = matchData.away_team;
  const score = `${home.score} - ${away.score}`;
  const team = viewingTeam === "home" ? home : away;

  const matchDate = new Date(matchData.date);
  const formattedDate = matchDate.toLocaleDateString("es-ES", {
    day: "2-digit",
    month: "short",
    year: "numeric"
  });

  return (
    <div className="flex justify-center mb-6">
      <div className="bg-neutral-800 bg-opacity-80 rounded-xl shadow-lg px-6 py-5 flex flex-col items-center gap-4 w-full max-w-2xl border border-neutral-700">
        {/* Fecha y estadio en recuadro */}
        <div className="bg-neutral-700 px-4 py-1 rounded-full text-xs text-white shadow-sm">
        {matchData.stadium} • {formattedDate}
        </div>

        {/* Marcador y escudos */}
        <div className="flex items-center justify-center gap-10">
          {/* Local */}
          <div className="flex flex-col items-center gap-1">
            <img src={home.image_path} className="w-16 h-16 object-contain" />
            <span className="text-sm font-bold text-white">{home.name}</span>
            <span className="text-xs text-gray-400">{home.manager}</span>
          </div>

          {/* Marcador */}
          <div className="text-4xl font-bold text-white">{score}</div>

          {/* Visitante */}
          <div className="flex flex-col items-center gap-1">
            <img src={away.image_path} className="w-16 h-16 object-contain" />
            <span className="text-sm font-bold text-white">{away.name}</span>
            <span className="text-xs text-gray-400">{away.manager}</span>
          </div>
        </div>

        {/* Equipo visualizado y botón */}
        <div className="flex items-center gap-3 mt-2">
          <span className="text-white font-semibold text-base">Viendo: {team.name}</span>
          <button
            onClick={onToggle}
            className="btn btn-sm btn-outline btn-accent tooltip"
            data-tip="Cambiar equipo"
          >
            ↔
          </button>
        </div>
      </div>
    </div>
  );
}
