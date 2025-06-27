// src/components/match/LineupHeader.jsx
import React from "react";

export default function LineupHeader({ ownTeam, rivalTeam, formation, average }) {
  return (
    <div className="bg-neutral-900 rounded-xl border border-neutral-700 text-white p-4 text-center max-w-3xl mx-auto">
      <div className="text-sm text-neutral-400 mb-2">Comparativa táctica generada por el sistema</div>

      <div className="flex items-center justify-between px-4 py-2">
        {/* Equipo propio */}
        <div className="flex flex-col items-center">
          <img
            src={ownTeam.image_path}
            alt={ownTeam.name}
            className="h-14 w-14 object-contain mb-1"
          />
          <p className="font-semibold text-lg">{ownTeam.name}</p>
          <p className="text-xs text-neutral-400">{ownTeam.manager_name}</p>
        </div>

        {/* Centro VS */}
        <div className="text-3xl font-bold text-white px-6">VS</div>

        {/* Equipo rival */}
        <div className="flex flex-col items-center">
          <img
            src={rivalTeam.image_path}
            alt={rivalTeam.name}
            className="h-14 w-14 object-contain mb-1"
          />
          <p className="font-semibold text-lg">{rivalTeam.name}</p>
          <p className="text-xs text-neutral-400">{rivalTeam.manager_name}</p>
        </div>
      </div>

      {formation && (
        <div className="mt-4 text-sm text-neutral-300">
          Formación recomendada:{" "}
          <span className="text-white font-semibold">{formation}</span>{" "}
          | Media:{" "}
          <span className="text-white font-semibold">{average.toFixed(3)}</span>
        </div>
      )}
    </div>
  );
}
