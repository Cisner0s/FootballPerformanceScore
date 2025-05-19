export default function StatBlock({ title, data }) {
  if (!data || typeof data !== "object") return null;

  const formattedTitle =
    title.charAt(0).toUpperCase() + title.slice(1).replace("_", " ");

  return (
    <div className="bg-neutral-800/90 border border-neutral-700 rounded-lg shadow-md p-4">
      <h3 className="text-lg font-bold text-white mb-3 border-b pb-1 border-neutral-600">
        {formattedTitle}
      </h3>
      <table className="w-full text-sm text-left text-white">
        <tbody>
          {Object.entries(data).map(([key, value], idx) => (
            <tr
              key={idx}
              className={idx % 2 === 0 ? "bg-neutral-800" : "bg-neutral-700/50"}
            >
              <td className="py-2 px-3 font-medium capitalize">{key.replace(/_/g, " ")}</td>
              <td className="py-2 px-3 text-right">{value ?? "-"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
