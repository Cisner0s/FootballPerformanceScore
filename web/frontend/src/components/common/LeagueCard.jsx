import React from "react";

// Step 1 – static imports (Vite optimiza y copia a /dist)
import SerieALogo from "/assets/Serie_A_Circulo.svg";
import PremierLogo from "/assets/premier-league.png";
import LaLigaLogo from "/assets/LaLigaCirculo.svg";

/** Map league name (or slug) to its local logo */
const leagueLogos = {
  "Serie A": SerieALogo,
  "Premier League": PremierLogo,
  "La Liga": LaLigaLogo,
  // add more leagues here...
};

/** Liga card with logo + name */
export default function LeagueCard({ item, onSelect }) {
  // Fallback in case the league is not in the map
  const logo = leagueLogos[item.name] || "/assets/default-league.svg";

  return (
    <button
      onClick={() => onSelect(item)}
      className="group bg-neutral-800 rounded-xl p-4 flex flex-col items-center gap-2 hover:bg-neutral-700 transition"
    >
      <img
        src={logo}
        alt={item.name}
        className="w-20 h-20 object-contain group-hover:scale-105 transition-transform"
      />
      <span className="text-sm text-white text-center">{item.name}</span>
    </button>
  );
}
