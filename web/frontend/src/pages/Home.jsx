import { useState, useEffect } from "react";
import CardHome from "../components/CardHome";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import { themeChange } from "theme-change";

export default function Home() {
  const [showFooter, setShowFooter] = useState(false);

  useEffect(() => {
    themeChange(false);
  }, []);

    useEffect(() => {
    const handleScroll = () => {
      if (window.scrollY > 10 && !showFooter) {
        setShowFooter(true);
      }
    };
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, [showFooter]);

  const items = [
    {
      title: "JUGADORES",
      image: "/assets/jugadores.jpg",
      to: "/jugadores", 
    },
    {
      title: "LIGAS",
      image: "/assets/ligas.jpg",
      to: "/ligas",
    },
    {
      title: "INFORMACION",
      image: "/assets/informacion.jpg",
      to: "/informacion",
    },
    {
      title: "GRAFICAS",
      image: "/assets/graficas.jpg",
      to: "/graficas",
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

      <div className="pt-10 min-h-screen bg-base-200 text-base-content px-6 pb-10">
        <div className="grid grid-cols-6 grid-rows-5 gap-6 max-w-6xl mx-auto h-[calc(100vh-5rem)]">
          <div className="col-span-2 row-span-3">
            <CardHome {...items[0]} className="rounded-tl-2xl" />
          </div>
          <div className="col-span-2 row-span-4 col-start-5 row-start-1">
            <CardHome {...items[1]} className="rounded-tr-2xl" />
          </div>
          <div className="col-span-2 col-start-5 row-start-5">
            <CardHome {...items[2]} className="rounded-br-2xl" />
          </div>
          <div className="col-span-2 row-span-3 col-start-3 row-start-1">
            <CardHome {...items[3]} />
          </div>
          <div className="col-span-4 row-span-2 col-start-1 row-start-4">
            <CardHome {...items[4]} className="rounded-bl-2xl" />
          </div>
        </div>
      </div>

  {<Footer className="opacity-0 animate-fadein" />}
    </>
  );
}
