import { useEffect, useState } from "react";
import { scaleLinear, scaleBand, scaleTime } from "@visx/scale";
import { Group } from "@visx/group";
import { AxisLeft, AxisBottom } from "@visx/axis";
import { LinePath, Circle } from "@visx/shape";
import { useTooltip } from "@visx/tooltip";
import { deviation, mean } from "d3-array";
import { timeParse } from "d3-time-format";
import { useNavigate } from "react-router-dom";

const chartHeight = 700;
const margin = { top: 40, right: 40, bottom: 60, left: 60 };
const baseBarWidth = 6;
const minWidth = 1000;

const parseDate = timeParse("%Y-%m-%dT%H:%M:%S");

export default function RatingPerRole({ roleId, leagueId, teamId, playerId }) {
  const [rawData, setRawData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [zoom, setZoom] = useState(1);
  const [sortMode, setSortMode] = useState("original");
  const [showGaussian, setShowGaussian] = useState(false);
  const [controlsOpen, setControlsOpen] = useState(true);
  const navigate = useNavigate();

  const {
    tooltipData,
    tooltipLeft,
    tooltipTop,
    tooltipOpen,
    showTooltip,
    hideTooltip,
  } = useTooltip();

  useEffect(() => {
    setLoading(true);
    const params = new URLSearchParams();
    if (leagueId) params.append("league_id", leagueId);
    if (teamId) params.append("team_id", teamId);
    if (playerId) params.append("player_id", playerId);

    fetch(`/ratings/distribution/details/role/${roleId}?${params.toString()}`)
      .then((res) => res.json())
      .then(setRawData)
      .finally(() => setLoading(false));
  }, [roleId, leagueId, teamId, playerId]);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-96">
        <span className="loading loading-ring loading-lg text-primary"></span>
      </div>
    );
  }

  if (!rawData.length) {
    return <div className="text-center py-8 text-gray-500">No hay datos para este rol.</div>;
  }

  if (playerId) {
    const parsed = rawData.map(d => ({
      ...d,
      date: parseDate(d.match_date.split(".")[0]),
    })).sort((a, b) => a.date - b.date);

    const width = Math.max(minWidth, parsed.length * 100 + margin.left + margin.right);
    const xScale = scaleTime({
      domain: [parsed[0].date, parsed[parsed.length - 1].date],
      range: [margin.left, width - margin.right],
    });
    const yScale = scaleLinear({
      domain: [4, 10],
      range: [chartHeight - margin.bottom, margin.top],
      nice: true,
    });

    return (
      <div
        className="relative bg-base-100 shadow-lg rounded-2xl ring-1 ring-base-300 overflow-x-auto transition-all"
        style={{ minHeight: "760px", padding: "1.5rem" }}
      >
        <svg width={width} height={chartHeight}>
          <Group>
            {[5, 6, 7, 8, 9, 10].map(val => (
              <line
                key={val}
                x1={margin.left}
                x2={width - margin.right}
                y1={yScale(val)}
                y2={yScale(val)}
                stroke="#6b7280"
                strokeDasharray="4 3"
              />
            ))}

            <LinePath
              data={parsed}
              x={(d) => xScale(d.date)}
              y={(d) => yScale(d.rating)}
              stroke="#3b82f6"
              strokeWidth={2}
            />

            {parsed.map((d, i) => (
              <Circle
                key={i}
                cx={xScale(d.date)}
                cy={yScale(d.rating)}
                r={5}
                fill="#3b82f6"
                onMouseMove={(e) => {
                  const offsetX = e.nativeEvent.offsetX;
                  const offsetY = e.nativeEvent.offsetY;
                  showTooltip({
                    tooltipData: `${d.rival_team_name} (${d.result})\nRating: ${d.rating.toFixed(2)}`,
                    tooltipLeft: offsetX + 12,
                    tooltipTop: offsetY + 12,
                  });
                }}
                onMouseLeave={hideTooltip}
              />
            ))}

            <AxisLeft
              scale={yScale}
              left={margin.left - 8}
              tickFormat={(n) => n.toFixed(0)}
              tickLabelProps={() => ({
                fill: "#334155",
                fontSize: 13,
                textAnchor: "end",
                dx: "-0.5em",
              })}
            />
            <AxisBottom
              scale={xScale}
              top={chartHeight - margin.bottom}
              tickFormat={(d) => d.toLocaleDateString("es-ES")}
              tickLabelProps={() => ({
                fill: "#334155",
                fontSize: 11,
                textAnchor: "middle",
              })}
            />
          </Group>
        </svg>

        {tooltipOpen && (
          <div
            className="absolute z-50"
            style={{
              top: tooltipTop,
              left: tooltipLeft,
              backgroundColor: "#1e293b",
              color: "#fff",
              whiteSpace: "pre-line",
              fontSize: "0.875rem",
              borderRadius: "0.5rem",
              padding: "0.5rem 0.75rem",
              boxShadow: "0 0 10px rgba(0,0,0,0.3)",
              pointerEvents: "none",
              maxWidth: "300px",
            }}
          >
            {tooltipData}
          </div>
        )}
      </div>
    );
  }

  // Distribución
  const ratings = rawData.map((d) => parseFloat(d.rating));
  const groupedMap = new Map();
  rawData.forEach((d) => {
    const key = parseFloat(d.rating).toFixed(1);
    if (!groupedMap.has(key)) groupedMap.set(key, []);
    groupedMap.get(key).push(d);
  });

  const groupedData = Array.from(groupedMap.entries()).map(([rating, entries]) => ({
    rating: parseFloat(rating),
    count: entries.length,
  })).sort((a, b) => b.count - a.count);

  const ratingLabels = Array.from(groupedMap.keys()).map(Number).sort((a, b) => a - b).map(r => r.toFixed(1));
  const sortedData = [...rawData];

  if (!showGaussian) {
    if (sortMode === "asc") sortedData.sort((a, b) => a.rating - b.rating);
    if (sortMode === "desc") sortedData.sort((a, b) => b.rating - a.rating);
    if (sortMode === "oldest") sortedData.sort((a, b) => new Date(a.match_date) - new Date(b.match_date));
    if (sortMode === "newest") sortedData.sort((a, b) => new Date(b.match_date) - new Date(a.match_date));
  }

  const barWidth = baseBarWidth * zoom;
  const width = showGaussian
    ? Math.max(minWidth, ratingLabels.length * barWidth + margin.left + margin.right)
    : Math.max(minWidth, sortedData.length * barWidth + margin.left + margin.right);

  const xScaleNormal = scaleLinear({ domain: [0, sortedData.length], range: [margin.left, width - margin.right] });
  const yScaleNormal = scaleLinear({ domain: [4, 10], range: [chartHeight - margin.bottom, margin.top], nice: true });
  const xScaleDistrib = scaleBand({ domain: ratingLabels, range: [margin.left, width - margin.right], padding: 0.15 });
  const maxCount = Math.max(...groupedData.map(d => d.count));
  const yScaleDistrib = scaleLinear({ domain: [0, maxCount], range: [chartHeight - margin.bottom, margin.top], nice: true });

  const mu = mean(ratings);
  const sigma = deviation(ratings);
  const pdf = x => (1 / (sigma * Math.sqrt(2 * Math.PI))) * Math.exp(-0.5 * Math.pow((x - mu) / sigma, 2));
  const maxPDF = pdf(mu);
  const yPDF = scaleLinear({ domain: [0, maxPDF], range: [chartHeight - margin.bottom, margin.top] });
  const xPDF = scaleLinear({ domain: [4, 10], range: [margin.left, width - margin.right] });
  const gaussPoints = Array.from({ length: 121 }, (_, i) => {
    const x = 4 + i * 0.05;
    return { x, y: pdf(x) };
  });

  return (
    <div className="space-y-6">
      <div className="collapse bg-base-100 shadow-md border rounded-xl">
        <input type="checkbox" className="peer" checked={controlsOpen} onChange={() => setControlsOpen(!controlsOpen)} />
        <div className="collapse-title text-xl font-semibold cursor-pointer">
          Opciones de visualización
        </div>
        <div className="collapse-content flex flex-wrap items-center justify-between gap-6">
          <div className="flex items-center gap-2">
            <label className="font-semibold text-sm">Zoom:</label>
            <input
              type="range"
              min="1"
              max="5"
              step="0.1"
              value={zoom}
              disabled={showGaussian}
              onChange={(e) => setZoom(Number(e.target.value))}
              className="range range-primary range-sm w-52"
            />
          </div>

          <div className="flex items-center gap-2">
            <label className="font-semibold text-sm">Orden:</label>
            <select
              className="select select-sm select-bordered"
              value={sortMode}
              onChange={(e) => setSortMode(e.target.value)}
              disabled={showGaussian}
            >
              <option value="original">Original</option>
              <option value="asc">↓ Menor a mayor</option>
              <option value="desc">↑ Mayor a menor</option>
              <option value="oldest">Más antiguo primero</option>
              <option value="newest">Más reciente primero</option>
            </select>
          </div>

          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              className="checkbox"
              checked={showGaussian}
              onChange={() => setShowGaussian(!showGaussian)}
            />
            Modo distribución Gaussiana
          </label>
        </div>
      </div>

      <div className="relative bg-base-100 shadow-lg rounded-2xl ring-1 ring-base-300 overflow-x-auto transition-all" style={{ minHeight: "760px", padding: "1.5rem" }}>
        <svg width={width} height={chartHeight}>
          <Group>
            {(showGaussian ? [0, Math.ceil(maxCount / 2), maxCount] : [5.0, 6.5, 7.0, 8.0]).map(val => (
              <line
                key={val}
                x1={margin.left}
                x2={width - margin.right}
                y1={showGaussian ? yScaleDistrib(val) : yScaleNormal(val)}
                y2={showGaussian ? yScaleDistrib(val) : yScaleNormal(val)}
                stroke="#6b7280"
                strokeDasharray="4 3"
              />
            ))}

            {showGaussian ? (
              groupedData.map((d) => {
                const x = xScaleDistrib(d.rating.toFixed(1));
                const y = yScaleDistrib(d.count);
                const barHeight = chartHeight - margin.bottom - y;

                return (
                  <rect
                    key={d.rating}
                    x={x}
                    y={y}
                    width={xScaleDistrib.bandwidth()}
                    height={barHeight}
                    fill="#f97316"
                    rx={2}
                    onMouseMove={(e) => {
                      const offsetX = e.nativeEvent.offsetX;
                      const offsetY = e.nativeEvent.offsetY;
                      showTooltip({
                        tooltipData: `${d.count} apariciones en ${d.rating.toFixed(1)}`,
                        tooltipLeft: offsetX + 12,
                        tooltipTop: offsetY + 12,
                      });
                    }}
                    onMouseLeave={hideTooltip}
                  />
                );
              })
            ) : (
              sortedData.map((d, i) => {
                const x = xScaleNormal(i);
                const y = yScaleNormal(d.rating);
                const barHeight = chartHeight - margin.bottom - y;

                return (
                    <rect
                    key={i}
                    x={x}
                    y={y}
                    width={barWidth}
                    height={barHeight}
                    fill="#6366f1"
                    rx={1}
                    onMouseMove={(e) => {
                      const offsetX = e.nativeEvent.offsetX;
                      const offsetY = e.nativeEvent.offsetY;
                      showTooltip({
                        tooltipData: `${d.first_name} ${d.last_name}
                  vs ${d.rival_team_name} (${d.result})
                  Rating: ${d.rating.toFixed(2)}`,
                        tooltipLeft: offsetX + 12,
                        tooltipTop: offsetY + 12,
                      });
                    }}
                    onMouseLeave={hideTooltip}
                    style={{ cursor: "pointer" }}
                    onClick={() => navigate(`/match/${d.match_id}`)}
                  />

                );
              })
            )}

            {showGaussian && (
              <LinePath
                data={gaussPoints}
                x={(d) => xPDF(d.x)}
                y={(d) => yPDF(d.y)}
                stroke="#dc2626"
                strokeWidth={2}
              />
            )}

            <AxisLeft
              scale={showGaussian ? yScaleDistrib : yScaleNormal}
              left={margin.left - 8}
              tickFormat={(n) => n.toFixed(0)}
              tickLabelProps={() => ({
                fill: "#334155",
                fontSize: 13,
                textAnchor: "end",
                dx: "-0.5em",
              })}
            />
            {showGaussian && (
              <AxisBottom
                scale={xScaleDistrib}
                top={chartHeight - margin.bottom}
                tickLabelProps={() => ({
                  fill: "#334155",
                  fontSize: 11,
                  textAnchor: "middle",
                })}
              />
            )}
          </Group>
        </svg>

        {tooltipOpen && (
          <div
            className="absolute z-50"
            style={{
              top: tooltipTop,
              left: tooltipLeft,
              backgroundColor: "#1e293b",
              color: "#fff",
              whiteSpace: "pre-line",
              fontSize: "0.875rem",
              borderRadius: "0.5rem",
              padding: "0.5rem 0.75rem",
              boxShadow: "0 0 10px rgba(0,0,0,0.3)",
              pointerEvents: "none",
              maxWidth: "300px",
            }}
          >
            {tooltipData}
          </div>
        )}
      </div>
    </div>
  );
}
