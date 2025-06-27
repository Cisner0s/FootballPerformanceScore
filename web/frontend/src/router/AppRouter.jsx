import { BrowserRouter, Routes, Route } from "react-router-dom";
import Home from "../pages/Home";
import Partidos from "../pages/Partidos";
import Ligas from "../pages/Ligas";
import NotFound from "../pages/NotFound";
import Jugadores from "../pages/Jugadores";
import MatchDetail from "../pages/DetallesPartido";
import Graficas from "../pages/Graficas";
import Info from "../pages/Informacion";
import FloatingNLPButton from "../components/FloatingNLPButton";
import LineupPlannerPage from "../pages/LineupPlannerPage";

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/partidos" element={<Partidos />} />
        <Route path="/ligas" element={<Ligas />} />
        <Route path="/jugadores" element={<Jugadores />} />
        <Route path="/match/:matchId" element={<MatchDetail />} />
        <Route path="/graficas" element={<Graficas />} />
        <Route path="/informacion" element={<Info />} />
        <Route path="*" element={<NotFound />} />
        <Route path="/lineup" element={<LineupPlannerPage />} />
      </Routes>
      <FloatingNLPButton />
    </BrowserRouter>
  );
}
