import React, { useState, useEffect } from "react";
import {
  Radar, RadarChart, PolarGrid, PolarAngleAxis, ResponsiveContainer, Tooltip
} from "recharts";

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

const metricNameMap = {
  defensive_performance: "Defensivo",
  offensive_contribution: "Ofensivo",
  dribbling_and_carrying: "Conducción",
  playmaking: "Distribución",
  reliability: "Fiabilidad",
  discipline: "Disciplina",
  basic_performance: "Básico",
  out_of_area_actions: "Área rival",
  footwork: "Pie",
  offensive_participation: "Ofensivo"
};

export default function PlayerPanel({
  player,
  isOpen,
  onClose,
  onConfirm,
  onShowModal,
  onShowStats
}) {
  const [selectedPosition, setSelectedPosition] = useState(null);
  const [availableRoles, setAvailableRoles] = useState([]);
  const [selectedRoleId, setSelectedRoleId] = useState(null);

  useEffect(() => {
    if (player) {
      const defaultPosition = player.selected_position;
      const posData = player.positions.find((p) => p.abbreviation === defaultPosition);
      setSelectedPosition(defaultPosition);
      setAvailableRoles(posData?.roles || []);
      setSelectedRoleId(player.selected_role?.role_id || posData?.roles[0]?.role_id);
    }
  }, [player]);

  const handlePositionChange = (abbreviation) => {
    setSelectedPosition(abbreviation);
    const posData = player.positions.find((p) => p.abbreviation === abbreviation);
    const roles = posData?.roles || [];
    setAvailableRoles(roles);
    setSelectedRoleId(roles[0]?.role_id || null);
  };

  const handleConfirm = () => {
    const pos = selectedPosition;
    const role = availableRoles.find((r) => r.role_id === selectedRoleId);
    onConfirm?.({ player_id: player.player_id, position: pos, role });
    onClose();
  };

  if (!player) return null;

  const chartData = player.ratings
    ? Object.entries(player.ratings)
        .filter(([, val]) => val !== null)
        .map(([key, val]) => ({
          subject: metricNameMap[key] || key,
          value: parseFloat((val / 10).toFixed(2)),
        }))
    : [];

  return (
    <div
      className={`fixed top-0 right-0 h-full w-[400px] bg-neutral-900 text-white shadow-lg transition-transform duration-300 z-50 ${
        isOpen ? "translate-x-0" : "translate-x-full"
      }`}
    >
      {/* Header */}
      <div className="flex justify-between items-center px-5 py-4 border-b border-neutral-700">
        <h2 className="text-lg font-bold">{player.name}</h2>
        <button onClick={onClose} className="text-gray-400 hover:text-white text-xl">
          ×
        </button>
      </div>

      {/* Contenido */}
      <div className="p-5 space-y-4 overflow-y-auto h-full pb-32">
        {/* Imagen + info rápida */}
        <div className="flex items-center gap-4">
          <img
            src={player.image_path || "/assets/Avatar.svg"}
            alt={player.name}
            className="w-16 h-16 object-cover rounded-full border-2"
            style={{ borderColor: getRatingColor(player.selected_role?.rating) }}    
            />
          <div>
            <div className="font-bold text-sm">#{player.stats?.jersey_number}</div>
            <div className="text-xs text-gray-300">Minutos: {player.stats?.minutes_played}</div>
            <div className="text-xs text-gray-300">Posición actual: {player.selected_position}</div>
          </div>
        </div>

        {/* Selector de posición */}
        <div>
          <label className="text-sm font-semibold">Cambiar posición</label>
          <select
            value={selectedPosition}
            onChange={(e) => handlePositionChange(e.target.value)}
            className="mt-1 w-full bg-neutral-800 text-white border border-neutral-600 rounded p-2 text-sm"
          >
            {player.positions.map((pos, i) => (
              <option key={i} value={pos.abbreviation}>
                {pos.abbreviation}
              </option>
            ))}
          </select>
        </div>

        {/* Selector de rol */}
        <div>
          <label className="text-sm font-semibold">Cambiar rol</label>
          <select
            value={selectedRoleId}
            onChange={(e) => setSelectedRoleId(parseInt(e.target.value))}
            className="mt-1 w-full bg-neutral-800 text-white border border-neutral-600 rounded p-2 text-sm"
          >
            {availableRoles.map((role) => (
              <option key={role.role_id} value={role.role_id}>
                {role.role_name_es} ({role.rating.toFixed(1)})
              </option>
            ))}
          </select>
        </div>

        {/* Estadísticas rápidas */}
        <div className="grid grid-cols-2 gap-2 text-xs text-gray-300">
          <div className="flex items-center gap-2">
            <img src="/assets/icono_gol.png" className="w-4 h-4" />
            Goles: {player.stats?.goals ?? 0}
          </div>
          <div className="flex items-center gap-2">
            <img src="/assets/icono_asistencia.png" className="w-4 h-4" />
            Asistencias: {player.stats?.assists ?? 0}
          </div>
          <div className="flex items-center gap-2">
            <img src="/assets/icono_amarilla.png" className="w-4 h-4" />
            Amarillas: {player.stats?.yellow_cards ?? 0}
          </div>
          <div className="flex items-center gap-2">
            <img src="/assets/icono_roja.png" className="w-4 h-4" />
            Rojas: {player.stats?.red_cards ?? 0}
          </div>
        </div>

        {/* Radar de ratings */}
        {chartData.length > 0 && (
          <div className="pt-4">
            <h3 className="text-sm font-semibold mb-2">Perfil de rendimiento</h3>
            <div className="w-full h-64">
              <ResponsiveContainer>
                <RadarChart cx="50%" cy="50%" outerRadius="80%" data={chartData}>
                  <PolarGrid stroke="#444" />
                  <PolarAngleAxis dataKey="subject" tick={{ fill: "#ccc", fontSize: 10 }} />
                  <Tooltip
                    formatter={(value) => `${(value * 100).toFixed(1)} / 10`}
                    contentStyle={{ backgroundColor: "#1f1f1f", borderColor: "#888" }}
                  />
                  <Radar
                    name="Rating"
                    dataKey="value"
                    stroke={getRatingColor(player.selected_role?.rating)}
                    fill={getRatingColor(player.selected_role?.rating)}
                    fillOpacity={0.6}
                  />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}
      </div>

      {/* Acciones */}
      <div className="absolute bottom-0 left-0 w-full px-5 py-4 border-t border-neutral-700 bg-neutral-900 flex flex-col gap-2">
        <button
          onClick={handleConfirm}
          className="btn btn-sm btn-primary w-full"
        >
          Confirmar cambios
        </button>
        <div className="flex justify-between gap-2">
          <button
            className="btn btn-sm btn-outline w-1/2"
            onClick={() => onShowModal(player)}
          >
            Ver ficha
          </button>
          <button
            className="btn btn-sm btn-outline w-1/2"
            onClick={() => onShowStats()}
          >
            Ver estadísticas
          </button>
        </div>
      </div>
    </div>
  );
}
