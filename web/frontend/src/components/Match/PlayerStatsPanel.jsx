import { useEffect, useState, useRef } from "react";

const TABS = [
  { key: "summary", label: "Resumen" },
  { key: "defensive", label: "Defensivo" },
  { key: "passing", label: "Pases" },
  { key: "pass_types", label: "Tipos de pase" },
  { key: "possession", label: "Posesión" },
  { key: "miscellaneous", label: "Miscelánea" },
];

export default function PlayerStatsPanel({ playerId, matchId, player, onClose }) {
  const [data, setData] = useState({});
  const [activeTab, setActiveTab] = useState("summary");
  const [animating, setAnimating] = useState(false);
  const panelRef = useRef(null);

  useEffect(() => {
    const fetchAll = async () => {
      const fetched = {};
      await Promise.all(
        TABS.map(async ({ key }) => {
          try {
            const res = await fetch(
              `http://localhost:8000/stats/${playerId}/match/${matchId}/${key}`
            );
            if (res.ok) {
              fetched[key] = await res.json();
            }
          } catch (e) {
            console.error(`Error loading ${key}`, e);
          }
        })
      );
      setData(fetched);
    };

    if (playerId && matchId) {
      fetchAll();
    }
  }, [playerId, matchId]);

  useEffect(() => {
    panelRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, []);

  const stats = data[activeTab];

  const handleTabChange = (key) => {
    setAnimating(true);
    setTimeout(() => {
      setActiveTab(key);
      setAnimating(false);
    }, 200);
  };

  return (
    <div ref={panelRef} className="mt-10 px-4 max-w-5xl mx-auto">
      {/* Header jugador */}
      <div className="mb-5 flex items-center gap-4">
        <img
          src={player?.image_path || "/assets/Avatar.svg"}
          alt={player?.name}
          className="w-14 h-14 object-cover rounded-full border-2 border-white"
        />
        <div>
          <div className="text-lg font-bold text-white leading-snug">
            #{player?.stats?.jersey_number} {player?.name}
          </div>
          <div className="text-sm text-gray-400">
            Posición: {player?.selected_position}
          </div>
        </div>
      </div>

      {/* Tabs + cerrar */}
      <div className="flex justify-between items-center mb-4">
        <div className="flex gap-2 flex-wrap">
          {TABS.map((tab) => (
            <button
              key={tab.key}
              onClick={() => handleTabChange(tab.key)}
              className={`px-4 py-1 rounded-md text-sm font-semibold transition-colors ${
                activeTab === tab.key
                  ? "bg-white text-black"
                  : "bg-neutral-700 text-white hover:bg-neutral-600"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
        <button
          onClick={onClose}
          className="text-sm text-gray-300 hover:text-white"
        >
          ✕ Cerrar
        </button>
      </div>

      {/* Tabla de estadísticas */}
      <div
        className={`bg-neutral-800/90 border border-neutral-700 rounded-lg shadow-md p-4 transition-all duration-300 ease-in-out transform ${
          animating ? "opacity-0 translate-y-2" : "opacity-100 translate-y-0"
        }`}
      >
        {stats ? (
          <table className="w-full text-sm text-left text-white">
            <tbody>
              {Object.entries(stats)
                .filter(([key]) => {
                  return !key.endsWith("_id") && key !== "created_at" && key !== "updated_at";
                })
                .map(([key, value], idx) => (
                  <tr
                    key={idx}
                    className={idx % 2 === 0 ? "bg-neutral-800" : "bg-neutral-700/50"}
                  >
                    <td className="py-2 px-3 font-medium capitalize">
                      {key.replace(/_/g, " ")}
                    </td>
                    <td className="py-2 px-3 text-right">{value ?? "-"}</td>
                  </tr>
                ))}
            </tbody>
          </table>
        ) : (
          <p className="text-gray-400 text-sm">Cargando datos...</p>
        )}
      </div>
    </div>
  );
}
