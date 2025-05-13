// Hook to determine formation from player positions
import { useMemo } from "react";
import { mapPositionsToLines } from "../utils/positionsMapping";

// Expects an array of positions like ["ST", "LW", "CB", ...]
export function useFormation(positions) {
  return useMemo(() => {
    const lines = mapPositionsToLines(positions);

    const formation = [
      lines.defenders.length,
      lines.midfielders.length,
      lines.attackers.length,
    ].join("-");

    return {
      formation,
      ...lines,
    };
  }, [positions]);
}
