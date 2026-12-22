import { useEffect, useState, type FormEvent } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getWeeklyStats, uploadCsv, type Week } from "./api";
import { formatPace, formatWeek } from "./format";

function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : "Something went wrong.";
}

export default function App() {
  const [weeks, setWeeks] = useState<Week[]>([]);
  const [loading, setLoading] = useState(true);
  const [file, setFile] = useState<File | null>(null);
  const [uploadKey, setUploadKey] = useState("");
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function loadStats() {
    try {
      setWeeks(await getWeeklyStats());
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setLoading(false);
    }
  }

  // Load the charts once, when the page first appears.
  useEffect(() => {
    loadStats();
  }, []);

  async function handleUpload(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); // stop the browser from reloading the page
    if (!file) return;

    setUploading(true);
    setMessage(null);
    setError(null);
    try {
      const result = await uploadCsv(file, uploadKey);
      setMessage(`Added ${result.added} runs, skipped ${result.skipped} duplicates`);
      await loadStats();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setUploading(false);
    }
  }

  return (
    <main>
      <h1>Training Log</h1>

      <form className="card upload" onSubmit={handleUpload}>
        <label htmlFor="csv">Garmin Connect activities export (CSV)</label>
        <div className="upload-row">
          <input
            id="csv"
            type="file"
            accept=".csv"
            onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          />
        </div>
        <label htmlFor="upload-key">Upload key</label>
        <div className="upload-row">
          <input
            id="upload-key"
            type="password"
            value={uploadKey}
            onChange={(e) => setUploadKey(e.target.value)}
          />
          <button type="submit" disabled={!file || uploading}>
            {uploading ? "Uploading…" : "Upload"}
          </button>
        </div>
        {message && <p className="message success">{message}</p>}
        {error && <p className="message error">{error}</p>}
      </form>

      {loading ? (
        <p className="muted">Loading…</p>
      ) : weeks.length === 0 ? (
        !error && (
          <p className="card empty">No runs yet. Upload your Garmin activities CSV to see your charts.</p>
        )
      ) : (
        <>
          <section className="card">
            <h2>Miles per week</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={weeks}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="week_start" tickFormatter={formatWeek} />
                <YAxis />
                <Tooltip
                  labelFormatter={(label) => `Week of ${formatWeek(String(label))}`}
                  formatter={(value) => [`${value} mi`, "Distance"]}
                />
                <Bar dataKey="miles" fill="#2563eb" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </section>

          <section className="card">
            <h2>Average pace per week</h2>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={weeks}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="week_start" tickFormatter={formatWeek} />
                {/* reversed: smaller numbers (faster paces) are drawn higher up */}
                <YAxis
                  reversed
                  domain={["dataMin - 15", "dataMax + 15"]}
                  tickFormatter={formatPace}
                  width={50}
                />
                <Tooltip
                  labelFormatter={(label) => `Week of ${formatWeek(String(label))}`}
                  formatter={(value) => [`${formatPace(Number(value))} /mi`, "Pace"]}
                />
                {/* connectNulls={false}: weeks with no pace (null) leave a gap in the line */}
                <Line
                  type="monotone"
                  dataKey="avg_pace_s_per_mile"
                  stroke="#2563eb"
                  strokeWidth={2}
                  dot={{ r: 3 }}
                  connectNulls={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </section>
        </>
      )}
    </main>
  );
}
