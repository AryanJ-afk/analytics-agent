export default function SchemaPanel({ schema }) {
  if (!schema || schema.tables.length === 0) {
    return <p>No tables uploaded yet.</p>;
  }

  return (
    <div>
      <h2>Tables</h2>
      {schema.tables.map((t) => (
        <div key={t.name}>
          <strong>{t.name}</strong>
          <ul>
            {t.columns.map((c) => (
              <li key={c.name}>
                {c.name} <em>{c.type}</em>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}