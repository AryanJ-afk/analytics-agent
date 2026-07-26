import { useState, useEffect } from "react";
import { getSchema, reset } from "./api";
import UploadZone from "./components/UploadZone";
import SchemaPanel from "./components/SchemaPanel";
import QueryBox from "./components/QueryBox";
import Results from "./components/Results";


export default function App() {
  const [schema, setSchema] = useState(null);
  const [result, setResult] = useState(null);

  useEffect(() => {
    getSchema().then(setSchema);
  }, []);

  async function handleReset() {
  if (!confirm("Delete all uploaded tables?")) return;
  await reset();
  setSchema({ tables: [] });
  setResult(null);
}

  return (
    <div className="app">
      <h1>NL Analytics</h1>
      <div className="layout">
        <aside>
          <div className="panel">
            <SchemaPanel schema={schema} />
          </div>
          <button className="secondary" onClick={handleReset}>Reset all data</button>
        </aside>
        <main>
          <div className="panel">
            <UploadZone onUploaded={setSchema} />
          </div>
          <div className="panel">
            <QueryBox onResult={setResult} />
          </div>
          <Results result={result} />
        </main>
      </div>
</div>
  );
}