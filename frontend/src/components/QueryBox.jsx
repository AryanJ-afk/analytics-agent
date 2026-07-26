import { useState } from "react";
import { runQuery } from "../api";

export default function QueryBox({ onResult }) {
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleAsk() {
    if (!question.trim()) return;

    setBusy(true);
    try {
      const data = await runQuery(question);
      onResult(data);
    } catch (err) {
      onResult({ status: "error", message: String(err) });
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <input
        type="text"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && handleAsk()}
        placeholder="Ask a question about your data..."
        style={{ width: "400px" }}
        disabled={busy}
      />
      <button onClick={handleAsk} disabled={busy}>
        {busy ? "Thinking..." : "Ask"}
      </button>
    </div>
  );
}