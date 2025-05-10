import { useState, useEffect } from "react";
import CardHome from "../components/CardHome";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import { themeChange } from "theme-change";

export default function Home() {
  const [visibleSection, setVisibleSection] = useState(null);

  useEffect(() => {
    themeChange(false);
  }, []);

  const handleClick = (section) => {
    setVisibleSection((prev) => (prev === section ? null : section));
  };

  const items = [
    {
      title: "JUGADORES",
      image: "/assets/jugadores.jpg",
      onClick: () => handleClick("jugadores"),
    },

    {
      title: "LIGAS",
      image: "/assets/ligas.jpg",
      to: "/ligas",
    },
        {
      title: "INFORMACION",
      image: "/assets/informacion.jpg",
      onClick: () => handleClick("informacion"),
    },
    {
      title: "GRAFICAS",
      image: "/assets/graficas.jpg",
      onClick: () => handleClick("graficas"),
    },
    {
      title: "PARTIDOS",
      image: "/assets/partidos.jpeg",
      to: "/partidos",
    },

  ];

  return (
    <>
      <Navbar />

      {/* Contenido */}
      <div className="pt-20 min-h-screen bg-base-200 text-base-content px-6 pb-10">
        <div className="grid grid-cols-6 grid-rows-5 gap-6 max-w-6xl mx-auto h-[calc(100vh-5rem)]">
          <div className="col-span-2 row-span-3">
            <CardHome {...items[0]} />
          </div>
          <div className="col-span-2 row-span-4 col-start-5 row-start-1">
            <CardHome {...items[1]} />
          </div>
          <div className="col-span-2 col-start-5 row-start-5">
            <CardHome {...items[2]} />
          </div>
          <div className="col-span-2 row-span-3 col-start-3 row-start-1">
            <CardHome {...items[3]} />
          </div>
          <div className="col-span-4 row-span-2 col-start-1 row-start-4">
            <CardHome {...items[4]} />
          </div>
        </div>

        {/* Secciones desplegables */}
        {visibleSection === "jugadores" && (
          <div className="max-w-5xl mx-auto mt-12 bg-white text-base-content p-8 rounded shadow-lg">
            <h2 className="text-xl font-semibold mb-4">Jugadores</h2>
            <p>Aquí irán el buscador, los filtros y los jugadores destacados...</p>
          </div>
        )}

        {visibleSection === "graficas" && (
          <div className="max-w-5xl mx-auto mt-12 bg-white text-base-content p-8 rounded shadow-lg">
            <h2 className="text-xl font-semibold mb-4">Gráficas</h2>
            <p>Filtros y gráfica de barras se mostrarán aquí...</p>
          </div>
        )}

        {visibleSection === "informacion" && (
          <div className="max-w-5xl mx-auto mt-12 bg-white text-base-content p-8 rounded shadow-lg">
            <h2 className="text-xl font-semibold mb-4">Información</h2>
            <p>Panel con imágenes y texto explicativo...</p>
          </div>
        )}
      </div>
       <Footer />
    </>
  );
}
