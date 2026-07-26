import { useState } from "react";
import { uploadFiles } from "../api";

export default function UploadZone({ onUploaded }) {
  const [busy, setBusy] = useState(false);
  const [results, setResults] = useState([]);

  async function handleChange(e) {
    const files = e.target.files;
    if (files.length === 0) return;

    setBusy(true);
    const data = await uploadFiles(files);
    setResults(data.results);
    onUploaded(data.schema);
    setBusy(false);
  }

  return (
    <div>
      <input type="file" multiple accept=".csv" onChange={handleChange} disabled={busy} />
      {busy && <p>Uploading...</p>}
      <ul>
        {results.map((r) => (
          <li key={r.table}>
            {r.table} — {r.status === "success" ? `${r.rows} rows` : r.message}
          </li>
        ))}
      </ul>
    </div>
  );
}