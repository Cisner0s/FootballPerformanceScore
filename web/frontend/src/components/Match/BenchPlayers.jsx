function getRatingColor(rating) {
  if (rating >= 9.0) return "#1E90FF";
  if (rating >= 8.5) return "#27AE60";
  if (rating >= 8.0) return "#2ECC71";
  if (rating >= 7.5) return "#82E0AA";
  if (rating >= 7.0) return "#A9DFBF";
  if (rating >= 6.5) return "#F7DC6F";
  if (rating >= 6.0) return "#F4D03F";
  if (rating >= 5.5) return "#F8C471";
  if (rating >= 5.0) return "#F5B041";
  return "#C0392B";
}

export default function BenchPlayers({ substitutes, onPlayerClick }) {
  return (
    <div className="flex flex-col gap-4 pt-1 pr-2">
      {substitutes.map((player, idx) => {
        const rating = player.selected_role?.rating;
        const ratingText = rating?.toFixed(1) ?? "-";
        const color = getRatingColor(rating);

        const tooltip = (
          <div className="bg-neutral-900 text-white text-xs rounded-md p-3 shadow-lg w-64 grid grid-cols-2 gap-x-2 gap-y-1 z-50">
            <div className="col-span-2 font-bold text-sm text-center">{player.name}</div>
            <div className="font-semibold">Posición:</div>
            <div>{player.selected_position}</div>
            <div className="font-semibold">Rol:</div>
            <div>{player.selected_role?.role_name_es || "-"}</div>
            <div className="font-semibold">Minutos:</div>
            <div>{player.stats?.minutes_played ?? "-"}</div>
            <div className="font-semibold">Goles:</div>
            <div>{player.stats?.goals ?? 0}</div>
            <div className="font-semibold">Asistencias:</div>
            <div>{player.stats?.assists ?? 0}</div>
            <div className="font-semibold">Amarillas:</div>
            <div>{player.stats?.yellow_cards ?? 0}</div>
            <div className="font-semibold">Rojas:</div>
            <div>{player.stats?.red_cards ?? 0}</div>
          </div>
        );

        return (
          <div
            key={idx}
            className="relative group bg-neutral-800/80 border border-neutral-700 rounded-lg shadow-md px-3 py-2 flex items-center gap-3 hover:scale-105 hover:brightness-110 transition-transform duration-300 w-[240px] cursor-pointer"
            onClick={() => onPlayerClick?.(player)}
          >
            <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none z-50">
              {tooltip}
            </div>

            <img
              src={player.image_path || "/assets/Avatar.svg"}
              alt={player.name}
              className="w-10 h-10 object-cover rounded-full border-2 shadow"
              style={{ borderColor: color }}
              onError={(e) => {
                e.target.onerror = null;
                e.target.src = "/assets/Avatar.svg";
              }}
            />

            <div className="flex flex-col text-white text-xs leading-tight max-w-[140px] overflow-hidden">
              <span
                className="font-bold truncate"
                title={`#${player.stats?.jersey_number} ${player.name}`}
              >
                #{player.stats?.jersey_number} {player.name}
              </span>
              <span
                className="text-gray-400 truncate"
                title={player.selected_role?.role_name_es}
              >
                {player.selected_role?.role_name_es}
              </span>
            </div>

            <div
              className="ml-auto px-2 py-0.5 text-xs font-bold rounded text-black"
              style={{ backgroundColor: color }}
            >
              {ratingText}
            </div>
          </div>
        );
      })}
    </div>
  );
}
