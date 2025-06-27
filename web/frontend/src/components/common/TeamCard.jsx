import React from "react";

/** Tarjeta de club con escudo + nombre */
export default function TeamCard({ item, onSelect }) {
  return (
    <button
      onClick={() => onSelect(item)}
      className="group bg-neutral-800 rounded-xl p-4 flex flex-col items-center gap-2 hover:bg-neutral-700 transition"
    >
      <img
        src={item.image_path}
        alt={item.name}
        className="w-20 h-20 object-contain group-hover:scale-105 transition-transform"
      />
      <span className="text-sm text-white text-center">{item.name}</span>
    </button>
  );
}
