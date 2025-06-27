// src/utils/positionsMapping.js
// ------------- Enhanced Position helpers (football) -------------
/**
 * Splits an array of position abbreviations into four tactical lines:
 *  - goalkeeper : GK
 *  - backline   : defenders (CB, LB, RB, LWB, RWB, FB, DF, WB)
 *  - mid_def    : defensive midfielders (DM)
 *  - mid_off    : creative/offensive midfielders (CM, LM, RM, WM, AM)
 *  - frontline  : forwards and wingers (ST, CF, SS, FW, LW, RW)
 *
 * This provides finer tactical granularity for formations that require
 * separation between defensive and offensive midfield lines.
 */

const BACKLINE = ["CB", "LB", "LWB", "RB", "RWB", "FB", "DF", "WB"];
const MID_DEF = ["DM"];
const MID_OFF = ["CM", "LM", "RM", "WM", "AM"];
const FRONTLINE = ["ST", "CF", "SS", "FW", "LW", "RW"];

// Rendering priority: defines back-to-front, left-to-right ordering
const POSITION_PRIORITY = [
  "LB", "LWB", "CB", "RB", "RWB", "FB", "DF", "WB",
  "DM",
  "LM", "CM", "RM", "WM", "AM",
  "LW", "ST", "CF", "SS", "RW", "FW"
];

/**
 * Group a list of positions into tactical lines.
 * @param {string[]} positions - list of abbreviations
 * @returns {{ goalkeeper: string[], backline: string[], mid_def: string[], mid_off: string[], frontline: string[] }}
 */
export function mapPositionsToLines(positions) {
  const grouped = {
    goalkeeper: [],
    backline: [],
    mid_def: [],
    mid_off: [],
    frontline: [],
  };

  positions.forEach((pos) => {
    if (pos === "GK") grouped.goalkeeper.push(pos);
    else if (BACKLINE.includes(pos)) grouped.backline.push(pos);
    else if (MID_DEF.includes(pos)) grouped.mid_def.push(pos);
    else if (MID_OFF.includes(pos)) grouped.mid_off.push(pos);
    else if (FRONTLINE.includes(pos)) grouped.frontline.push(pos);
  });

  return grouped;
}

/**
 * Determine the flank side for a given position.
 * @param {string} abbr - position abbreviation
 * @returns {"left"|"center"|"right"}
 */
export function getPositionSide(abbr) {
  const LEFT = ["LB", "LWB", "LM", "LW"];
  const RIGHT = ["RB", "RWB", "RM", "RW"];

  if (LEFT.includes(abbr)) return "left";
  if (RIGHT.includes(abbr)) return "right";
  return "center";
}

/**
 * Numeric priority for rendering within its line.
 * Lower numbers render further back or to the left.
 * @param {string} abbr - position abbreviation
 * @returns {number}
 */
export function getPositionPriority(abbr) {
  const idx = POSITION_PRIORITY.indexOf(abbr);
  return idx >= 0 ? idx : POSITION_PRIORITY.length;
}
