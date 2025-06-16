import { useEffect, useState } from "react";

export default function FilterControls({ onFiltersChange }) {
  /* Catálogos */
  const [positions, setPositions] = useState([]);
  const [roles,     setRoles]     = useState([]);
  const [leagues,   setLeagues]   = useState([]);
  const [teams,     setTeams]     = useState([]);
  const [players,   setPlayers]   = useState([]);

  /* Selecciones */
  const [selectedPosition, setSelectedPosition] = useState(null);
  const [selectedRole,     setSelectedRole]     = useState(null);
  const [selectedLeague,   setSelectedLeague]   = useState(null);
  const [selectedTeam,     setSelectedTeam]     = useState(null);
  const [selectedPlayer,   setSelectedPlayer]   = useState(null);

  const [collapsed, setCollapsed] = useState(false);

  /* ───── Carga inicial de posiciones y ligas ───── */
  useEffect(() => {
    fetch("/positions").then((r) => r.json()).then(setPositions);
    fetch("/leagues").then((r) => r.json()).then(setLeagues);
  }, []);

  /* ───── Roles al cambiar posición ───── */
  useEffect(() => {
    if (!selectedPosition) {
      setRoles([]);
      setSelectedRole(null);
      return;
    }
    setSelectedRole(null);
    fetch(`/roles/by_position/${selectedPosition}`)
      .then((r) => r.json())
      .then(setRoles)
      .catch(console.error);
  }, [selectedPosition]);

  /* ───── Equipos al cambiar liga ───── */
  useEffect(() => {
    if (!selectedLeague) {
      setTeams([]);
      setSelectedTeam(null);
      setPlayers([]);
      setSelectedPlayer(null);
      return;
    }
    setSelectedTeam(null);
    fetch(`/leagues/${selectedLeague}/teams`)
      .then((r) => r.json())
      .then(setTeams)
      .catch(console.error);
  }, [selectedLeague]);

  /* ───── Jugadores al cambiar equipo ───── */
  useEffect(() => {
    if (!selectedTeam) {
      setPlayers([]);
      setSelectedPlayer(null);
      return;
    }
    setSelectedPlayer(null);
    fetch(`/teams/${selectedTeam}/players`)
      .then((r) => r.json())
      .then(setPlayers)
      .catch(console.error);
  }, [selectedTeam]);

  /* ───── Propagamos los filtros ───── */
  useEffect(() => {
    onFiltersChange({
      positionId: selectedPosition,
      roleId:     selectedRole,
      leagueId:   selectedLeague,
      teamId:     selectedTeam,
      playerId:   selectedPlayer,
    });
    /* eslint-disable-next-line react-hooks/exhaustive-deps */
  }, [selectedPosition, selectedRole, selectedLeague, selectedTeam, selectedPlayer]);

  /* ───── Reset global ───── */
  const resetAll = () => {
    setSelectedPosition(null);
    setSelectedRole(null);
    setSelectedLeague(null);
    setSelectedTeam(null);
    setSelectedPlayer(null);
  };

  /* ───── UI ───── */
  return (
    <div className="collapse bg-base-100 border shadow-md rounded-xl">
      <input
        type="checkbox"
        className="peer"
        checked={!collapsed}
        onChange={() => setCollapsed(!collapsed)}
      />
      <div className="collapse-title text-lg font-semibold cursor-pointer">
        Filtros de análisis
      </div>

      <div className="collapse-content space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {/* Posición */}
          <Selector
            label="Posición"
            value={selectedPosition}
            disabled={false}
            options={positions.map((p) => ({
              value: p.position_id,
              text:  p.name_es || p.name,
            }))}
            onChange={setSelectedPosition}
          />
          {/* Rol */}
          <Selector
            label="Rol"
            value={selectedRole}
            disabled={!roles.length}
            options={roles.map((r) => ({
              value: r.role_id,
              text:  r.name_es || r.name,
            }))}
            onChange={setSelectedRole}
          />
          {/* Liga */}
          <Selector
            label="Liga"
            value={selectedLeague}
            disabled={false}
            options={leagues.map((l) => ({
              value: l.league_id,
              text:  l.name,
            }))}
            onChange={setSelectedLeague}
          />
          {/* Equipo */}
          <Selector
            label="Equipo"
            value={selectedTeam}
            disabled={!teams.length}
            options={teams.map((t) => ({
              value: t.team_id,
              text:  t.name,
            }))}
            onChange={setSelectedTeam}
          />
          {/* Jugador */}
          <Selector
            label="Jugador"
            value={selectedPlayer}
            disabled={!players.length}
            options={players.map((p) => ({
              value: p.player_id,
              text:  `${p.first_name} ${p.last_name}`,
            }))}
            onChange={setSelectedPlayer}
          />
        </div>

        <div className="flex justify-end pt-2">
          <button onClick={resetAll} className="btn btn-sm btn-outline btn-error">
            Resetear filtros
          </button>
        </div>
      </div>
    </div>
  );
}

/* Componente pequeño para reducir repetición */
function Selector({ label, value, onChange, disabled, options }) {
  return (
    <div>
      <label className="label text-sm font-medium">{label}</label>
      <select
        className="select select-bordered w-full"
        value={value || ""}
        disabled={disabled}
        onChange={(e) => onChange(e.target.value || null)}
      >
        <option value="">Todos</option>
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.text}
          </option>
        ))}
      </select>
    </div>
  );
}
