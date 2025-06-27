// src/components/FilterPanel.jsx
import { useEffect, useState } from "react";

export default function FilterPanel({ show, onClose, onApply }) {
  const [positions, setPositions] = useState([]);
  const [availableRoles, setAvailableRoles] = useState([]);
  const [leagues, setLeagues] = useState([]);
  const [teams, setTeams] = useState([]);
  const [nations, setNations] = useState([]);
  const [birthRange, setBirthRange] = useState({ min: "", max: "" });

  const [filters, setFilters] = useState({
    positionId: "",
    roles: [],
    nationality: "",
    birthFrom: "",
    birthTo: "",
    leagueId: "",
    teamId: "",
    minRating: 4.0,
    maxRating: 9.9,
  });

  useEffect(() => {
    fetch("/positions").then(res => res.json()).then(setPositions);
    fetch("/leagues").then(res => res.json()).then(setLeagues);
    fetch("/players/nationalities").then(res => res.json()).then(setNations);
    fetch("/players/birth_range").then(res => res.json()).then(setBirthRange);
  }, []);

  useEffect(() => {
    if (filters.positionId) {
      fetch(`/roles/by_position/${filters.positionId}`)
        .then(res => res.json())
        .then(setAvailableRoles);
    } else {
      setAvailableRoles([]);
    }
  }, [filters.positionId]);

  useEffect(() => {
    if (filters.leagueId) {
      fetch(`/leagues/${filters.leagueId}/teams`)
        .then(res => res.json())
        .then(setTeams);
    } else {
      setTeams([]);
    }
  }, [filters.leagueId]);

  const handleCheckbox = (field, value) => {
    setFilters(prev => ({
      ...prev,
      [field]: prev[field].includes(value)
        ? prev[field].filter(v => v !== value)
        : [...prev[field], value]
    }));
  };

  return (
    <div className={`fixed top-0 left-0 h-full w-80 bg-base-100 text-base-content shadow-lg z-50 transform transition-transform duration-300 ${show ? "translate-x-0" : "-translate-x-full"}`}>
      <div className="p-4 overflow-y-auto h-full">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold">Filtros</h2>
          <button className="btn btn-sm btn-outline" onClick={onClose}>✕</button>
        </div>

        <div className="mb-4">
          <label className="label">Posición</label>
          <select
            className="select select-bordered w-full"
            value={filters.positionId}
            onChange={(e) => setFilters(f => ({ ...f, positionId: e.target.value, roles: [] }))}
          >
            <option value="">Todas</option>
            {positions.map(pos => (
              <option key={pos.position_id} value={pos.position_id}>{pos.name_es || pos.name}</option>
            ))}
          </select>
        </div>

        {availableRoles.length > 0 && (
          <div className="mb-4">
            <h3 className="font-semibold mb-2">Roles asociados</h3>
            <div className="grid grid-cols-1 gap-2">
              {availableRoles.map(role => (
                <label
                  key={role.role_id}
                  className="flex items-center gap-3 p-2 bg-base-200 rounded-lg hover:bg-base-300 transition"
                >
                  <input
                    type="checkbox"
                    className="checkbox checkbox-primary"
                    checked={filters.roles.includes(role.role_id)}
                    onChange={() => handleCheckbox("roles", role.role_id)}
                  />
                  <span className="text-sm font-medium">{role.name_es || role.name}</span>
                </label>
              ))}
            </div>
          </div>
        )}

        <div className="mb-4">
          <label className="label">Nacionalidad</label>
          <select
            className="select select-bordered w-full"
            value={filters.nationality}
            onChange={(e) => setFilters(f => ({ ...f, nationality: e.target.value }))}
          >
            <option value="">Todas</option>
            {nations.map(n => (
              <option key={n}>{n}</option>
            ))}
          </select>
        </div>

        <div className="mb-4">
          <label className="label">Fecha de nacimiento</label>
          <div className="flex gap-2">
            <input
              type="date"
              className="input input-bordered w-full"
              value={filters.birthFrom}
              min={birthRange.min}
              max={birthRange.max}
              onChange={(e) => setFilters(f => ({ ...f, birthFrom: e.target.value }))}
            />
            <input
              type="date"
              className="input input-bordered w-full"
              value={filters.birthTo}
              min={birthRange.min}
              max={birthRange.max}
              onChange={(e) => setFilters(f => ({ ...f, birthTo: e.target.value }))}
            />
          </div>
        </div>

        <div className="mb-4">
          <label className="label">Liga</label>
          <select
            className="select select-bordered w-full"
            value={filters.leagueId}
            onChange={(e) => setFilters(f => ({ ...f, leagueId: e.target.value, teamId: "" }))}
          >
            <option value="">Todas</option>
            {leagues.map(l => (
              <option key={l.league_id} value={l.league_id}>{l.name}</option>
            ))}
          </select>
        </div>

        <div className="mb-4">
          <label className="label">Equipo</label>
          <select
            className="select select-bordered w-full"
            value={filters.teamId}
            onChange={(e) => setFilters(f => ({ ...f, teamId: e.target.value }))}
            disabled={!filters.leagueId}
          >
            <option value="">Todos</option>
            {teams.map(t => (
              <option key={t.team_id} value={t.team_id}>{t.name}</option>
            ))}
          </select>
        </div>

        <div className="mb-4">
          <label className="label">Rating</label>
          <input
            type="range"
            min="4"
            max="9.9"
            step="0.1"
            value={filters.minRating}
            className="range range-sm"
            onChange={(e) => setFilters(f => ({ ...f, minRating: parseFloat(e.target.value) }))}
          />
          <input
            type="range"
            min="4"
            max="9.9"
            step="0.1"
            value={filters.maxRating}
            className="range range-sm"
            onChange={(e) => setFilters(f => ({ ...f, maxRating: parseFloat(e.target.value) }))}
          />
          <div className="text-sm mt-1">Entre {filters.minRating.toFixed(1)} y {filters.maxRating.toFixed(1)}</div>
        </div>

        <div className="mt-6 flex flex-col gap-3">
          <button               className="bg-[#FFD700] text-black hover:bg-[#c9a618] rounded-full px-6 py-2"
 onClick={() => { onApply(filters); onClose(); }}>
            Aplicar filtros
          </button>

          <button
            className="btn btn-outline w-full"
            onClick={() => {
              const reset = {
                positionId: "",
                roles: [],
                nationality: "",
                birthFrom: "",
                birthTo: "",
                leagueId: "",
                teamId: "",
                minRating: 4.0,
                maxRating: 9.9,
              };
              setFilters(reset);
              setAvailableRoles([]);
              setTeams([]);
              onApply(reset);
              onClose();
            }}
          >
            Limpiar filtros
          </button>
        </div>
      </div>
    </div>
  );
}
