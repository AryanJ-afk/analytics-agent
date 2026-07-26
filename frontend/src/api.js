const API = "http://localhost:8000"

export async function getSchema(){
    const res = await fetch(`${API}/schema`);
    return res.json();
}

export async function uploadFiles(fileList) {
    const form = new FormData();
    for (const f of fileList) form.append("files", f);
    const res = await fetch(`${API}/upload`, {method: "POST", body: form});
    return res.json();
}

export async function runQuery(question) {
    const res = await fetch(`${API}/query`, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({question})});
    return res.json();
}

export async function reset() {
    const res = await fetch(`${API}/reset`, {method: "POST"});
    return res.json();
}