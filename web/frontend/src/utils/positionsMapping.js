// src/utils/positionsMapping.js
// ------------- Position helpers (football) -------------
/**
 * Positional taxonomy for 11-a-side football.
 *  - Defender  : CB, LB, RB, LWB, RWB, FB, DF
 *  - Midfielder: DM, CM, LM, RM, WM, AM, MF, LWM, RWM
 *  - Attacker  : ST, CF, SS, FW, LW, RW, LF, RF
 * Any new abbreviations can be added in the arrays below.
 * All comments intentionally in English as requested by project guidelines.
 */

const DEFENDERS = ["CB", "LB", "LWB", "RB", "RWB", "FB", "DF"];
const MIDFIELDERS = [
  "DM",
  "CM",
  "LM",
  "RM",
  "WM",
  "AM",
  "MF",
  "LWM",
  "RWM",
];
const ATTACKERS = ["ST", "CF", "SS", "FW", "LW", "RW", "LF", "RF"];

// Rendering order (left → right, back → front)
const POSITION_PRIORITY = [
  // Defence
  "LB",
  "LWB",
  "CB",
  "RB",
  "RWB",
  "FB",
  "DF",
  // Midfield
  "DM",
  "CM",
  "LM",
  "RM",
  "LWM",
  "RWM",
  "WM",
  "AM",
  "MF",
  // Attack
  "LW",
  "LF",
  "ST",
  "CF",
  "SS",
  "RF",
  "RW",
  "FW",
];

/* ------------------------------------------------------- */
/* -------- Public helpers consumed by Formation ----------*/
/* ------------------------------------------------------- */

/** Splits an array of abbreviations into tactical lines */
export function mapPositionsToLines(positions) {
  const grouped = {
    goalkeeper: [],
    defenders: [],
    midfielders: [],
    attackers: [],
  };

  positions.forEach((pos) => {
    if (pos === "GK") grouped.goalkeeper.push(pos);
    else if (DEFENDERS.includes(pos)) grouped.defenders.push(pos);
    else if (MIDFIELDERS.includes(pos)) grouped.midfielders.push(pos);
    else if (ATTACKERS.includes(pos)) grouped.attackers.push(pos);
  });

  return grouped;
}

/** Tells whether a position belongs to left, centre or right flank */
export function getPositionSide(abbr) {
  const LEFT = ["LB", "LWB", "LM", "LW", "LF", "LWM"];
  const RIGHT = ["RB", "RWB", "RM", "RW", "RF", "RWM"];
  const CENTRE = [
    "CB",
    "FB",
    "DF",
    "DM",
    "CM",
    "AM",
    "WM",
    "MF",
    "ST",
    "CF",
    "SS",
    "FW",
  ];

  if (LEFT.includes(abbr)) return "left";
  if (RIGHT.includes(abbr)) return "right";
  if (CENTRE.includes(abbr)) return "center";

  // Fallback: first character hint
  if (abbr.startsWith("L")) return "left";
  if (abbr.startsWith("R")) return "right";
  return "center";
}

/** Lower number = rendered further left/back inside its line */
export function getPositionPriority(abbr) {
  const idx = POSITION_PRIORITY.indexOf(abbr);
  return idx >= 0 ? idx : POSITION_PRIORITY.length;
}
