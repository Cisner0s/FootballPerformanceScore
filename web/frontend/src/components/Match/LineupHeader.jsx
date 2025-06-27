// src/components/match/LineupHeader.jsx
import React from "react";

export default function LineupHeader({ ownTeam, rivalTeam, formation, average }) {
  return (
    <div className="bg-neutral-800 rounded-xl border border-neutral-700 text-white p-4 text-center max-w-3xl mx-auto">
      <div className="text-sm text-neutral-400 mb-2">
        Comparativa táctica generada por el sistema
      </div>

      <div className="relative flex items-center px-4 py-2">
        {/* Equipo propio */}
        <div className="flex flex-col items-center w-1/3">
          <img
            src={ownTeam.image_path}
            alt={ownTeam.name}
            className="h-14 w-14 object-contain mb-1"
          />
          <p className="font-semibold text-lg truncate w-full text-center">
            {ownTeam.name}
          </p>
          <p className="text-xs text-neutral-400 truncate w-full text-center">
            {ownTeam.manager_name}
          </p>
        </div>

        {/* Centro VS */}
        <div className="absolute left-1/2 transform -translate-x-1/2 text-3xl font-bold text-white">
          VS
        </div>

        {/* Equipo rival */}
        <div className="flex flex-col items-center w-1/3 ml-auto">
          <img
            src={rivalTeam.image_path}
            alt={rivalTeam.name}
            className="h-14 w-14 object-contain mb-1"
          />
          <p className="font-semibold text-lg truncate w-full text-center">
            {rivalTeam.name}
          </p>
          <p className="text-xs text-neutral-400 truncate w-full text-center">
            {rivalTeam.manager_name}
          </p>
        </div>
      </div>

      {formation && (
        <div className="mt-4 text-sm text-neutral-300">
          Formación recomendada:{" "}
          <span className="text-white font-semibold">{formation}</span>{" "}
          | Media:{" "}
          <span className="text-white font-semibold">
            {average.toFixed(3)}
          </span>
        </div>
      )}
    </div>
  );
}
