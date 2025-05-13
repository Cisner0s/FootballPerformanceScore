import { BrowserRouter, Routes, Route } from "react-router-dom";
import Home from "../pages/Home";
import Partidos from "../pages/Partidos";
import Ligas from "../pages/Ligas";
import NotFound from "../pages/NotFound";
import Jugadores from "../pages/Jugadores";
import MatchDetail from "../pages/DetallesPartido";

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/partidos" element={<Partidos />} />
        <Route path="/ligas" element={<Ligas />} />
        <Route path="/jugadores" element={<Jugadores />} />
        <Route path="/match/:matchId" element={<MatchDetail />} />
        <Route path="*" element={<NotFound />} />
      </Routes>
    </BrowserRouter>
  );
}
