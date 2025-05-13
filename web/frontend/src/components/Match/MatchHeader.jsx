export default function MatchHeader({ matchData, viewingTeam, onToggle }) {
  const home = matchData.home_team;
  const away = matchData.away_team;
  const score = `${home.score} - ${away.score}`;
  const team = viewingTeam === "home" ? home : away;

  return (
    <div className="flex flex-col items-center gap-3 mb-6">
      <div className="text-white text-xl font-semibold">{score}</div>

      <div className="flex items-center justify-center gap-6">
        <div className="flex flex-col items-center gap-1">
          <img src={home.image_path} className="w-14 h-14 object-contain" />
          <span className="text-xs opacity-70">{home.manager}</span>
        </div>

        <span className="text-white font-bold text-2xl">vs</span>

        <div className="flex flex-col items-center gap-1">
          <img src={away.image_path} className="w-14 h-14 object-contain" />
          <span className="text-xs opacity-70">{away.manager}</span>
        </div>
      </div>

      <div className="flex items-center gap-2 mt-4">
        <span className="text-white text-lg font-bold">{team.name}</span>
        <button
          onClick={onToggle}
          className="btn btn-sm btn-outline btn-primary"
          title="Cambiar equipo"
        >
          ↔
        </button>
      </div>
    </div>
  );
}
