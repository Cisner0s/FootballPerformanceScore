import { useState } from "react";
import { Link } from "react-router-dom";

export default function Home() {
  const [visibleSection, setVisibleSection] = useState(null);

  const handleClick = (section) => {
    if (section === "ligas" || section === "partidos") return;
    setVisibleSection((prev) => (prev === section ? null : section));
  };

  const HomeButton = ({ label, section, to }) => {
    return to ? (
      <Link
        to={to}
        className="bg-gray-200 hover:bg-gray-300 text-lg font-semibold px-6 py-3 rounded shadow w-60 text-center"
      >
        {label}
      </Link>
    ) : (
      <button
        onClick={() => handleClick(section)}
        className="bg-gray-200 hover:bg-gray-300 text-lg font-semibold px-6 py-3 rounded shadow w-60"
      >
        {label}
      </button>
    );
  };

  return (
<div className="flex flex-col justify-center items-center min-h-screen w-full text-center space-y-6 p-8 bg-white">
    <h1 className="text-3xl font-bold">Football Performance Score</h1>

    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 place-items-center">
        <HomeButton label="JUGADORES" section="jugadores" />
        <HomeButton label="GRAFICAS" section="graficas" />
        <HomeButton label="LIGAS" to="/ligas" />
        <HomeButton label="PARTIDOS" to="/partidos" />
        <HomeButton label="INFORMACION" section="informacion" />
        </div>

      {visibleSection === "jugadores" && (
        <div className="w-full max-w-4xl mt-10 bg-white shadow p-6 rounded">
          <h2 className="text-xl font-semibold mb-4">Sección: Jugadores</h2>
          <p>Aquí irán el buscador, los filtros y los jugadores destacados...</p>
        </div>
      )}

      {visibleSection === "graficas" && (
        <div className="w-full max-w-4xl mt-10 bg-white shadow p-6 rounded">
          <h2 className="text-xl font-semibold mb-4">Sección: Gráficas</h2>
          <p>Filtros y gráfica de barras se mostrarán aquí...</p>
        </div>
      )}

      {visibleSection === "informacion" && (
        <div className="w-full max-w-4xl mt-10 bg-white shadow p-6 rounded">
          <h2 className="text-xl font-semibold mb-4">Información</h2>
          <p>Panel con imágenes y texto explicativo...</p>
        </div>
      )}
    </div>
  );
}
