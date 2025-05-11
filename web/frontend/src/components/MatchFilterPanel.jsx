// src/components/MatchFilterPanel.jsx
import { useEffect, useState } from "react";

export default function MatchFilterPanel({ show, onClose, onApply }) {
  const [leagues, setLeagues] = useState([]);
  const [teams, setTeams] = useState([]);
  const [scores, setScores] = useState([]);
  const [dateRange, setDateRange] = useState({ min: "", max: "" });

  const [filters, setFilters] = useState({
    leagueId: "",
    teamId: "",
    fromDate: "",
    toDate: "",
    outcome: "",
  });

  useEffect(() => {
    fetch("http://localhost:8000/leagues").then(res => res.json()).then(setLeagues);
    fetch("http://localhost:8000/matches/date-range").then(res => res.json()).then(setDateRange);
    fetch("http://localhost:8000/matches/distinct-scores").then(res => res.json()).then(setScores);
  }, []);

  useEffect(() => {
    if (filters.leagueId) {
      fetch(`http://localhost:8000/leagues/${filters.leagueId}/teams`)
        .then(res => res.json())
        .then(setTeams);
    } else {
      setTeams([]);
    }
  }, [filters.leagueId]);

  return (
    <div className={`fixed top-0 left-0 h-full w-80 bg-base-100 text-base-content shadow-lg z-50 transform transition-transform duration-300 ${show ? "translate-x-0" : "-translate-x-full"}`}>
      <div className="p-4 overflow-y-auto h-full">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold">Filtrar partidos</h2>
          <button className="btn btn-sm btn-outline" onClick={onClose}>✕</button>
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
          <label className="label">Fecha</label>
          <div className="flex gap-2">
            <input
              type="date"
              className="input input-bordered w-full"
              value={filters.fromDate}
              min={dateRange.min}
              max={dateRange.max}
              onChange={(e) => setFilters(f => ({ ...f, fromDate: e.target.value }))}
            />
            <input
              type="date"
              className="input input-bordered w-full"
              value={filters.toDate}
              min={dateRange.min}
              max={dateRange.max}
              onChange={(e) => setFilters(f => ({ ...f, toDate: e.target.value }))}
            />
          </div>
        </div>

        <div className="mb-4">
          <label className="label">Resultado exacto</label>
          <select
            className="select select-bordered w-full"
            value={filters.outcome}
            onChange={(e) => setFilters(f => ({ ...f, outcome: e.target.value }))}
          >
            <option value="">Todos</option>
            {Array.isArray(scores) && scores.map(s => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>

        <div className="mt-6 flex flex-col gap-3">
          <button
            className="btn btn-primary w-full"
            onClick={() => { onApply(filters); onClose(); }}
          >
            Aplicar filtros
          </button>

          <button
            className="btn btn-outline w-full"
            onClick={() => {
              const reset = {
                leagueId: "",
                teamId: "",
                fromDate: "",
                toDate: "",
                outcome: "",
              };
              setFilters(reset);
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
