import { useState } from "react";

const SECTIONS = {
  summary: "Summary", subjects: "Subjects", objects: "Objects",
  background: "Background", composition: "Composition",
  photographic_style: "Photographic style", lighting: "Lighting",
  camera_view: "Camera view", colors: "Colours", mood: "Mood",
  visible_text: "Text in the image", minor_details: "Minor details",
  file_info: "File and camera data",
};

function Value({ value }) {
  if (typeof value === "string") return <p>{value}</p>;
  const rows = Array.isArray(value)
    ? value
    : Object.entries(value).map(([name, details]) => ({ name, details }));
  if (!rows.length) return <p>None found.</p>;
  return (
    <ul>
      {rows.map((row, i) => (
        <li key={i}>
          {typeof row === "string" ? row : <><b>{row.name}</b>: {row.details}</>}
        </li>
      ))}
    </ul>
  );
}

export default function App() {
  const [preview, setPreview] = useState("");
  const [report, setReport] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function analyze(event) {
    const file = event.target.files[0];
    event.target.value = "";
    if (!file) return;
    setPreview(URL.createObjectURL(file));
    setReport(null);
    setError("");
    setLoading(true);
    const body = new FormData();
    body.append("file", file);
    try {
      const res = await fetch("/api/analyze", { method: "POST", body });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || "Can't reach the Python server. Check that it's running on port 8000.");
      setReport(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <div className="photo">
        <h1>Image analyzer</h1>
        {preview && <img src={preview} alt="Your upload" />}
        <label className="button">
          {loading ? "Analyzing…" : "Choose a photo"}
          <input type="file" accept="image/jpeg,image/png,image/webp" onChange={analyze} disabled={loading} />
        </label>
        {error && <p role="alert" className="error">{error}</p>}
      </div>
      <div aria-live="polite">
        {!report && <p>{loading ? "Looking at every detail. This can take a while on a laptop." : "Your report will appear here."}</p>}
        {report && (
          <>
            <h2>{report.title}</h2>
            {Object.entries(SECTIONS).map(([key, label]) => (
              <section key={key}>
                <h3>{label}</h3>
                <Value value={report[key]} />
              </section>
            ))}
          </>
        )}
      </div>
    </main>
  );
}
