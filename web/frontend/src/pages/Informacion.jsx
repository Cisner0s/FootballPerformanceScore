import { useEffect } from "react";
import { motion } from "framer-motion";
import CountUp from "react-countup";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import {
  BoltIcon,
  EyeIcon,
  PuzzlePieceIcon,
  RocketLaunchIcon,
  CpuChipIcon,
  CheckBadgeIcon,
  MagnifyingGlassCircleIcon,
  UsersIcon,
} from "@heroicons/react/24/solid";

// Animación base
const revealVariant = {
  hidden: { opacity: 0, y: 24 },
  visible: (i) => ({
    opacity: 1,
    y: 0,
    transition: { delay: i * 0.15, ease: "easeOut" },
  }),
};

export default function Informacion() {
  useEffect(() => window.scrollTo(0, 0), []);

  return (
    <div data-theme="dark" className="bg-[#0d0d0d] text-[#e5e1d4]">
      <Navbar />

      {/* HERO */}
      <motion.header
        className="relative flex items-center justify-center min-h-screen bg-gradient-to-br from-black via-[#141414] to-black overflow-hidden"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 1.2 }}
      >
        <motion.div
          className="absolute inset-0 bg-[url('/assets/gradient-bg.jpg')] bg-cover bg-center mix-blend-overlay opacity-15"
          animate={{ scale: [1, 1.05, 1], rotate: [0, 1, 0] }}
          transition={{ duration: 25, repeat: Infinity, ease: "easeInOut" }}
        />

        <div className="relative z-10 max-w-3xl px-6 text-center">
          <motion.h1
            className="text-6xl md:text-7xl font-extrabold bg-clip-text text-transparent bg-gradient-to-r from-[#d4af37] to-[#b0b0b0]"
            initial={{ y: -60, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.8 }}
          >
            Football Performance Score
          </motion.h1>
          <motion.p
            className="mt-6 text-lg leading-relaxed opacity-80"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.6 }}
          >
            Cada acción cuenta: de un simple pase a una parada salvadora, nuestro
            sistema lo mide, lo normaliza y lo visualiza para que descubras al
            verdadero MVP.
          </motion.p>
        </div>

        <motion.div
          className="absolute bottom-12"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1.2 }}
        >
          <button
            className="btn bg-gradient-to-r from-[#d4af37] to-[#b0b0b0] text-black btn-lg rounded-full px-8 py-4 shadow-lg"
            onClick={() =>
              document.getElementById("about")?.scrollIntoView({
                behavior: "smooth",
              })
            }
          >
            Descubre más
          </button>
        </motion.div>
      </motion.header>

      <main>
        {/* ABOUT */}
        <motion.section
          id="about"
          className="container mx-auto px-6 pt-24 pb-20 md:px-12 lg:px-24"
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          custom={1}
          variants={revealVariant}
        >
          <div className="flex flex-col gap-8 md:flex-row md:items-center">
            <RocketLaunchIcon className="w-40 h-40 text-[#d4af37]" />
            <p className="prose prose-invert lg:prose-lg">
              <strong>Football Performance Score</strong> es más que un simple
              sistema de puntuación. La evolución que ha sufrido el futbol moderno no
              puede ser ignorada, los jugadores son especialistas en sus posiciones y el entrenador solicita
              que asuman roles concretos para ayudar al equipo. ¿Acaso un defensa que asume el rol de
              "líbero" no debería ser evaluado de manera diferente a un delantero? 
              Cada rol exige habilidades únicas, y el objetivo es <strong>puntuar</strong> a cada jugador según
              lo que su posición y rol realmente pide.
            </p>
          </div>
        </motion.section>

        {/* WHY */}
        <motion.section
          id="why"
          className="container mx-auto px-6 py-20 md:px-12 lg:px-24"
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          custom={2}
          variants={revealVariant}
        >
          <h2 className="mb-12 text-4xl font-extrabold text-center bg-clip-text text-transparent bg-gradient-to-r from-[#d4af37] to-[#b0b0b0]"
          style={{ padding: "0 0 1rem 0" }}
          >
            Mentalidad de este proyecto
          </h2>
          <div className="grid gap-8 md:grid-cols-3">
            {[
              {
                icon: <BoltIcon className="w-12 h-12 text-[#d4af37]" />,
                title: "Análisis completo",
                text: "Scraping y cálculo automático: datos únicos y fórmulas únicas.",
              },
              {
                icon: <EyeIcon className="w-12 h-12 text-[#d4af37]" />,
                title: "Cero sesgos",
                text: "Ratings objetivos: métricas + estadísticas, nada de opiniones.",
              },
              {
                icon: <PuzzlePieceIcon className="w-12 h-12 text-[#d4af37]" />,
                title: "Arquitectura modular",
                text: "React, FastAPI, Python + MySQL: cambia o amplía cada pieza.",
              },
            ].map((f, i) => (
              <motion.div
                key={f.title}
                className="card bg-[#1a1a1a] shadow-xl transition-transform hover:-translate-y-2"
                whileHover={{ scale: 1.03 }}
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.15 }}
              >
                <div className="card-body items-center text-center">
                  {f.icon}
                  <h3 className="card-title mt-2 text-[#e5e1d4]">{f.title}</h3>
                  <p className="opacity-80">{f.text}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </motion.section>

        {/* TECHNOLOGIES */}
        <motion.section
          id="tech"
          className="container mx-auto px-6 py-20 md:px-12 lg:px-24 text-center"
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          custom={3}
          variants={revealVariant}
        >
          <h2 className="mb-12 text-4xl font-extrabold bg-clip-text text-transparent bg-gradient-to-r from-[#d4af37] to-[#b0b0b0]"
          style={{ padding: "0 0 1rem 0" }}
          >
            Tecnologías clave
          </h2>
          <div className="flex flex-col items-center max-w-3xl mx-auto gap-6">
            <CpuChipIcon className="w-20 h-20 text-[#d4af37]" />
            <ul className="space-y-4 text-lg leading-relaxed w-full">
              {[
                "FastAPI + SQLAlchemy para un backend ultra-rápido",
                "React + Vite con Tailwind CSS & DaisyUI para UI moderna",
                "Python scripts que automatizan scraping y métricas",
              ].map((text, i) => (
                <motion.li
                  key={text}
                  className="flex items-start gap-3 justify-center"
                  initial={{ opacity: 0, x: -24 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.15 }}
                >
                  <CheckBadgeIcon className="w-6 h-6 text-[#d4af37] mt-1" />
                  <span>{text}</span>
                </motion.li>
              ))}
            </ul>
          </div>
        </motion.section>

        {/* HOW */}
        <motion.section
          id="how"
          className="container mx-auto px-6 py-20 md:px-12 lg:px-24"
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          custom={4}
          variants={revealVariant}
        >
          <h2 className="mb-12 text-4xl font-extrabold text-center bg-clip-text text-transparent bg-gradient-to-r from-[#d4af37] to-[#b0b0b0]"
          style={{ padding: "0 0 1rem 0" }}
          >
            Cómo funciona
          </h2>
         <ul className="steps steps-horizontal relative">
    {[
      "Extraer datos de fuentes oficiales",
      "Calcular +250 métricas de rendimiento",
      "Normalizar según cada rol",
      "Guardar en base de datos MySQL",
      "Exponer API REST con FastAPI",
      "Mostrar todo con React + Tailwind",
    ].map((s, i) => (
      <motion.li
        key={s}
        className={`
          step step-neutral
          text-[#e5e1d4]
          /* Círculo: fondo degradado */
          before:!bg-gradient-to-r before:!from-[#d4af37] before:!to-[#d4af37]
          /* Quitar borde por defecto */
          before:!border-none
          /* Línea entre pasos: mismo degradado */
          after:!bg-gradient-to-r after:!from-[#d4af37] after:!to-[#d4af37]
        `}
        data-content={i + 1}
        initial={{ scale: 0.8, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ delay: i * 0.1 }}
      >
        {s}
      </motion.li>
    ))}
  </ul>
        </motion.section>

        {/* STATS */}
        <motion.section
          id="stats"
          className="container mx-auto px-6 py-20 md:px-12 lg:px-24"
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          custom={5}
          variants={revealVariant}
        >
          <h2 className="mb-12 text-4xl font-extrabold text-center bg-clip-text text-transparent bg-gradient-to-r from-[#d4af37] to-[#b0b0b0]"
          style={{ padding: "0 0 1rem 0" }}
          >
            Un vistazo rápido
          </h2>
          <div className="grid grid-cols-2 gap-6 md:grid-cols-4">
            {[
              ["Jugadores", 2134],
              ["Partidos", 826],
              ["Roles", 41],
              ["Ratings", 125000],
            ].map(([label, value], i) => (
              <motion.div
                key={label}
                className="stat rounded-lg bg-[#1a1a1a] p-6 text-center shadow-lg"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: i * 0.2 }}
              >
                <div className="stat-title mb-2 text-[#e5e1d4]">{label}</div>
                <div className="stat-value text-4xl font-bold bg-gradient-to-r from-[#d4af37] to-[#b0b0b0] bg-clip-text text-transparent">
                  <CountUp end={value} duration={2.4} separator="." />
                </div>
              </motion.div>
            ))}
          </div>
        </motion.section>

        {/* FAQ + CTA */}
        <motion.section
          id="faq"
          className="container mx-auto px-6 py-20 md:px-12 lg:px-24 space-y-12"
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          custom={6}
          variants={revealVariant}
        >
          <h2 className="mb-6 text-4xl font-extrabold text-center bg-clip-text text-transparent bg-gradient-to-r from-[#d4af37] to-[#b0b0b0]"
          style={{ padding: "0 0 1rem 0" }}>
            Preguntas frecuentes
          </h2>
          <div className="collapse-group space-y-4">
            {[
              [
                "¿De dónde salen los datos?",
                "Scraping de FBref, APIs oficiales y feeds en tiempo real.",
              ],
              ["¿Es open-source?", "Claro: licencia MIT, ¡todo en GitHub!"],
              ["¿Cómo se normaliza?", "Z-score + reescalado Gaussiano según rol."],
            ].map(([q, a], i) => (
              <motion.div
                key={q}
                className="collapse collapse-arrow rounded-lg border border-[#333] bg-[#1a1a1a]"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.15 }}
              >
                <input type="checkbox" />
                <div className="collapse-title text-lg font-medium text-[#e5e1d4]">
                  {q}
                </div>
                <div className="collapse-content">
                  <p className="opacity-80">{a}</p>
                </div>
              </motion.div>
            ))}
          </div>

          <div className="mockup-window mx-auto mb-32 max-w-xl rounded-lg border border-[#333] bg-[#1a1a1a]">
            <div className="flex flex-col items-center gap-4 p-8">
              <UsersIcon className="w-12 h-12 text-[#d4af37]" />
              <h3 className="text-2xl font-bold text-center text-[#e5e1d4]">
                ¡Únete y hazlo crecer!
              </h3>
              <p className="text-center opacity-80">
                Ideas, issues, pull-requests… todo suma para llevar el análisis
                futbolístico al siguiente nivel.
              </p>
              <a
                href="https://github.com/aun-no-disponible/football-performance-score"
                target="_blank"
                rel="noopener noreferrer"
                className="btn bg-gradient-to-r from-[#d4af37] to-[#b0b0b0] text-black rounded-full px-8 py-4 shadow-lg"
              >
                Visitar repo
              </a>
            </div>
          </div>
        </motion.section>
      </main>

      <Footer />
    </div>
  );
}
