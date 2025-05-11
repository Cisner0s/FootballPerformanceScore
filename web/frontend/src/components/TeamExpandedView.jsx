import { useEffect, useRef, useState } from "react";

function PlayerCard({ player, onClick }) {
  const defaultAvatar = "/assets/Avatar.svg";

  return (
    <div
      className="flex flex-col items-center text-center hover:scale-105 transition-transform cursor-pointer"
      onClick={() => onClick(player)}
    >
      <img
        src={player.image_path && player.image_path.trim() !== "" ? player.image_path : defaultAvatar}
        alt={`${player.first_name} ${player.last_name}`}
        className="w-22 h-22 object-contain rounded-full shadow-md mb-2"
        onError={(e) => {
          e.target.onerror = null;
          e.target.src = defaultAvatar;
        }}
      />
      <span className="text-sm font-medium">
        {player.first_name} {player.last_name}
      </span>
    </div>
  );
}

export default function TeamExpandedView({ team, players, onClose, closing, refProp, onPlayerClick }) {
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
  const remainder = players.length % columns;
  const fullRows = remainder === 0 ? players : players.slice(0, players.length - remainder);
  const lastRow = remainder === 0 ? [] : players.slice(-remainder);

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
      <button
        onClick={onClose}
        className="absolute top-6 right-6 text-base-content hover:text-error transition-transform hover:scale-125 text-3xl font-bold"
        aria-label="Cerrar vista de equipo"
      >
        ×
      </button>

      <div className="flex flex-col items-center justify-center gap-6 mb-12">
        <img
          src={team.image_path}
          alt={team.name}
          className="w-24 h-24 object-contain drop-shadow-lg"
        />
        <h2 className="text-4xl font-bold text-center">{team.name}</h2>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 lg:grid-cols-6 gap-8 max-w-6xl mx-auto">
        {fullRows.map((player) => (
          <PlayerCard key={player.player_id} player={player} onClick={onPlayerClick} />
        ))}
      </div>

      {lastRow.length > 0 && (
        <div className="flex justify-center gap-28 mt-10 flex-wrap">
          {lastRow.map((player) => (
            <PlayerCard key={player.player_id} player={player} onClick={onPlayerClick} />
          ))}
        </div>
      )}

      <div className="h-20" />
    </section>
  );
}
