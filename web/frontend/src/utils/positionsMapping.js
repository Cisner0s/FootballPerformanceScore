// Posiciones defensivas, medias y ofensivas
const defenders = ["CB", "LB", "RB", "FB", "DF", "WB"];
const midfielders = ["DM", "CM", "LM", "RM", "WM", "AM", "MF"];
const attackers = ["LW", "RW", "FW"];

// Prioridad de orden dentro de una línea
const POSITION_PRIORITY = [
  // Defensa
  "LB", "LWB", "CB", "RB", "RWB", "FB", "DF",
  // Mediocampo
  "DM", "CM", "LM", "RM", "WM", "AM", "MF",
  // Ataque
  "LW", "RW", "FW",
];

/**
 * Determina a qué línea táctica pertenece cada posición.
 */
export function mapPositionsToLines(positions) {
  const result = {
    goalkeeper: [],
    defenders: [],
    midfielders: [],
    attackers: [],
  };

  positions.forEach((pos) => {
    if (pos === "GK") {
      result.goalkeeper.push(pos);
    } else if (defenders.includes(pos)) {
      result.defenders.push(pos);
    } else if (midfielders.includes(pos)) {
      result.midfielders.push(pos);
    } else if (attackers.includes(pos)) {
      result.attackers.push(pos);
    }
  });

  return result;
}

/**
 * Determina la banda para una posición: izquierda, derecha o centro
 */
export function getPositionSide(abbr) {
  const left = ["LB", "LWB", "LM", "LW"];
  const right = ["RB", "RWB", "RM", "RW"];
  const center = [
    "CB", "FB", "DF",
    "DM", "CM", "AM", "WM", "MF",
    "FW"
  ];

  if (left.includes(abbr)) return "left";
  if (right.includes(abbr)) return "right";
  if (center.includes(abbr)) return "center";

  // fallback: por prefijo
  if (abbr.startsWith("L")) return "left";
  if (abbr.startsWith("R")) return "right";
  return "center";
}

/**
 * Retorna un número que representa la prioridad táctica de la posición.
 * Cuanto menor, más a la izquierda/atrás se debe situar en la línea.
 */
export function getPositionPriority(abbr) {
  const index = POSITION_PRIORITY.indexOf(abbr);
  return index >= 0 ? index : POSITION_PRIORITY.length;
}
