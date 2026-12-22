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
  if (response.status === 401) {
    throw new Error("Wrong upload key");
  }
  if (!response.ok) {
    throw new Error(await errorDetail(response));
  }
  return response.json() as Promise<T>;
}

// FastAPI errors look like {"detail": "some message"}. Use that message when there is one.
async function errorDetail(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json();
    if (typeof body === "object" && body !== null && "detail" in body && typeof body.detail === "string") {
      return body.detail;
    }
  } catch {
    // The body wasn't JSON. Fall through to the general message.
  }
  return `The server returned an error (${response.status} ${response.statusText}).`;
}

// uploadKey is typed in by the person uploading. It is never stored in the code.
export function uploadCsv(file: File, uploadKey: string): Promise<UploadResult> {
  // FormData sends the file the same way an HTML form would. The field name "file"
  // must match the parameter name in the FastAPI endpoint.
  const body = new FormData();
  body.append("file", file);
  // Only send the header when a key was typed, so local development needs no key.
  const headers: Record<string, string> = uploadKey ? { "X-Upload-Token": uploadKey } : {};
  return request<UploadResult>("/runs/upload", { method: "POST", body, headers });
}

export function getWeeklyStats(): Promise<Week[]> {
  return request<Week[]>("/stats/weekly");
}
