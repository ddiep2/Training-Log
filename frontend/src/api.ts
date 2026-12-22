// Everything that talks to the backend lives in this file.

const API_URL: string = import.meta.env.VITE_API_URL || "http://localhost:8000";

// The shape of one week from GET /stats/weekly. Matches WeekOut in the backend.
export type Week = {
  week_start: string; // a date like "2026-12-07" (always a Monday)
  runs: number;
  miles: number;
  avg_pace_s_per_mile: number | null; // null when the week has no runs
};

// The shape of the POST /runs/upload response.
export type UploadResult = {
  added: number;
  skipped: number;
};

// Sends a request and returns the JSON body. Turns every kind of failure into an Error
// with a message a person can read.
async function request<T>(path: string, options?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    // fetch only throws when it gets no answer at all, e.g. the backend isn't running.
    throw new Error(`Could not reach the server at ${API_URL}. Is the backend running?`);
  }
  if (!response.ok) {
    throw new Error(`The server returned an error (${response.status} ${response.statusText}).`);
  }
  return response.json() as Promise<T>;
}

export function uploadCsv(file: File): Promise<UploadResult> {
  // FormData sends the file the same way an HTML form would. The field name "file"
  // must match the parameter name in the FastAPI endpoint.
  const body = new FormData();
  body.append("file", file);
  return request<UploadResult>("/runs/upload", { method: "POST", body });
}

export function getWeeklyStats(): Promise<Week[]> {
  return request<Week[]>("/stats/weekly");
}
