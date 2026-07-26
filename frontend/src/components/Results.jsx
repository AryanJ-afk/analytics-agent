import {
  BarChart, Bar, LineChart, Line,
  XAxis, YAxis, Tooltip, ResponsiveContainer,
} from "recharts";

export default function Results({ result }) {
  if (!result) return null;

  if (result.status === "error") {
    return (
      <div>
        <p className="error">{result.message}</p>
        {result.sql && <pre>{result.sql}</pre>}
      </div>
    );
  }

  const { columns, rows, sql, chart_type } = result;

  if (rows.length === 0) return <p>No results.</p>;
  const isNullAnswer =
    rows.length === 1 && rows[0].every((v) => v === null);

  if (isNullAnswer) {
    return <p className="error">Couldn't answer that from the uploaded tables.</p>;
    }

  // recharts wants objects, not arrays: [1, 500] -> { store: 1, total: 500 }
  const chartData = rows.map((row) =>
    Object.fromEntries(columns.map((c, i) => [c, row[i]]))
  );

  const xKey = columns[0];
  const yKey = columns[1];
  const showChart = chart_type !== "table" && columns.length >= 2;

  return (
    <div>
      <pre>{sql}</pre>

      {showChart && (
        <ResponsiveContainer width="100%" height={300}>
          {chart_type === "line" ? (
            <LineChart data={chartData}>
              <XAxis dataKey={xKey} />
              <YAxis />
              <Tooltip />
              <Line dataKey={yKey} stroke="#2563eb" dot={false} />
            </LineChart>
          ) : (
            <BarChart data={chartData} margin={{ left: 20, right: 10, top: 10, bottom: 0 }}>
              <XAxis dataKey={xKey} />
              <YAxis />
              <Tooltip />
              <Bar dataKey={yKey} fill="#2563eb" />
            </BarChart>
          )}
        </ResponsiveContainer>
      )}
        <div className="table-wrap">
      <table>
        <thead>
          <tr>{columns.map((c) => <th key={c}>{c}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i}>
              {row.map((cell, j) => <td key={j}>{typeof cell === "number" ? Number(cell.toFixed(2)) : String(cell)}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
    </div>
  );
}