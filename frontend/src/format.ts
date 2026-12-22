// Turns seconds per mile into "minutes:seconds", e.g. 630 -> "10:30".
export function formatPace(secondsPerMile: number): string {
  const total = Math.round(secondsPerMile); // round first, so we never show "9:60"
  const minutes = Math.floor(total / 60);
  const seconds = total % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

// Turns "2026-12-07" into a short label like "Dec 7".
export function formatWeek(isoDate: string): string {
  const [year, month, day] = isoDate.split("-").map(Number);
  // new Date("2026-12-07") would mean midnight UTC, which is still Dec 6 in US time zones.
  // Building the date from its parts uses local time, so the day stays correct.
  return new Date(year, month - 1, day).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
  });
}
