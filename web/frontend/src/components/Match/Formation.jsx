import React from "react";
import {
  getPositionPriority,
  getPositionSide
} from "../../utils/positionsMapping";

// Format player label as "#jersey. ShortName"
function formatPlayerLabel(jersey, name) {
  if (!name) return "";
  const parts = name.trim().split(" ");
  const shortName = parts.length === 1
    ? parts[0]
    : `${parts[0][0]}. ${parts.slice(1).join(" ")}`;
  return `#${jersey}. ${shortName}`;
}

// Pick background color based on rating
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

// Renders one tactical line of players on the pitch
function renderLine(players = [], lineClass = "", applyCurve = false, onPlayerClick) {
  const left = [];
  const center = [];
  const right = [];

  // Split players by flank
  players.forEach(player => {
    const side = getPositionSide(player.selected_position);
    if (side === "left") left.push(player);
    else if (side === "right") right.push(player);
    else center.push(player);
  });

  // Order within each flank by priority
  const ordered = [
    ...left.sort((a, b) => getPositionPriority(a.selected_position) - getPositionPriority(b.selected_position)),
    ...center.sort((a, b) => getPositionPriority(a.selected_position) - getPositionPriority(b.selected_position)),
    ...right.sort((a, b) => getPositionPriority(a.selected_position) - getPositionPriority(b.selected_position))
  ];

  const midIndex = (ordered.length - 1) / 2;

  return (
    <div className={`absolute w-full flex justify-center ${lineClass}`}>      
      {ordered.map((player, idx) => {
        const offset = idx - midIndex;
        const translateY = applyCurve ? -Math.abs(offset) * 8 : 0;
        const rating = player.selected_role?.rating;
        const jersey = player.stats?.jersey_number;
        const label = formatPlayerLabel(jersey, player.name);
        const color = getRatingColor(rating);
        const isGK = player.selected_position === "GK";

        const tooltip = (
          <div className="bg-neutral-900 text-white text-xs rounded-md p-3 shadow-lg w-64 grid grid-cols-2 gap-1 z-50">
            <div className="col-span-2 font-bold text-sm text-center">{player.name}</div>
            <div className="font-semibold">Posición:</div><div>{player.selected_position}</div>
            <div className="font-semibold">Rol:</div><div>{player.selected_role?.role_name_es || "-"}</div>
            <div className="font-semibold">Minutos:</div><div>{player.stats?.minutes_played ?? "-"}</div>
            <div className="font-semibold">Goles:</div><div>{player.stats?.goals ?? 0}</div>
            <div className="font-semibold">Asistencias:</div><div>{player.stats?.assists ?? 0}</div>
            <div className="font-semibold">Amarillas:</div><div>{player.stats?.yellow_cards ?? 0}</div>
            <div className="font-semibold">Rojas:</div><div>{player.stats?.red_cards ?? 0}</div>
          </div>
        );

        return (
          <div
            key={idx}
            className="relative group flex flex-col items-center mx-4 hover:scale-105 hover:brightness-110 cursor-pointer transition-transform"
            style={{ transform: `translateY(${translateY}px)` }}
            onClick={() => onPlayerClick?.(player)}
          >
            <div className="absolute bottom-[105%] left-1/2 -translate-x-1/2 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none">
              {tooltip}
            </div>
            {rating !== undefined && (
              <div className="mb-1 px-2 py-0.5 rounded-full text-xs font-bold text-black" style={{ backgroundColor: color }}>
                {rating.toFixed(1)}
              </div>
            )}
            {isGK && (
              <div className="absolute -bottom-1 -right-16 text-sm text-white font-bold text-right w-20 leading-tight">
                {label}
              </div>
            )}
            <img
              src={player.image_path || "/assets/Avatar.svg"}
              alt={player.name}
              className="w-16 h-16 rounded-full border-2 shadow-md object-cover"
              style={{ borderColor: color }}
              onError={e => { e.target.onerror = null; e.target.src = "/assets/Avatar.svg"; }}
            />
            {!isGK && (
              <div className="text-xs text-white font-bold mt-1 text-center max-w-[70px] leading-tight">
                {label}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}

// Main Formation component
export default function Formation({ goalkeeper, fieldPlayers, formation, onPlayerClick }) {
  // Group players into tactical lines
  const groups = {
    goalkeeper: goalkeeper ? [goalkeeper] : [],
    backline: [],
    mid_def: [],
    mid_off: [],
    frontline: []
  };

  fieldPlayers.forEach(p => {
    const pos = p.selected_position;
    if (formation.backline.includes(pos)) groups.backline.push(p);
    else if (formation.mid_def.includes(pos)) groups.mid_def.push(p);
    else if (formation.mid_off.includes(pos)) groups.mid_off.push(p);
    else if (formation.frontline.includes(pos)) groups.frontline.push(p);
  });

  // Decide 4-line vs 3-line
  const hasFour = groups.mid_def.length > 0 && groups.mid_off.length > 0;
  const midAll = [...groups.mid_def, ...groups.mid_off];

  return (
    <div className="relative w-full">
      <img src="/assets/Campo de futbol.png" alt="Campo" className="w-full h-auto rounded-md" />

      {hasFour ? (
        <>
          {renderLine(groups.frontline, "top-[13%]", false, onPlayerClick)}
          {renderLine(groups.mid_off, "top-[28%]", true, onPlayerClick)}
          {renderLine(groups.mid_def, "top-[43%]", true, onPlayerClick)}
          {renderLine(groups.backline, "top-[58%]", true, onPlayerClick)}
        </>
      ) : (
        <>
          {renderLine(groups.frontline, "top-[13%]", false, onPlayerClick)}
          {renderLine(midAll, "top-[33%]", true, onPlayerClick)}
          {renderLine(groups.backline, "top-[53%]", true, onPlayerClick)}
        </>
      )}

      {renderLine(groups.goalkeeper, hasFour ? "top-[70%]" : "top-[68%]", false, onPlayerClick)}
    </div>
  );
}
