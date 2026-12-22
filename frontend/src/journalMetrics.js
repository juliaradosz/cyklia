export const STRESS_LEVELS = [
  { max: 29, range: "0–29", label: "Odprężony", color: "#337d65" },
  { max: 59, range: "30–59", label: "Normalny", color: "#55709d" },
  { max: 79, range: "60–79", label: "Średni", color: "#9b681c" },
  { max: 100, range: "80–100", label: "Wysoki", color: "#aa3b5f" },
];

export function stressLevel(value) {
  if (value === "" || value == null) return null;
  const n = Number(value);
  return Number.isInteger(n) && n >= 0 && n <= 100
    ? STRESS_LEVELS.find((level) => n <= level.max) : null;
}

export function splitSleep(hours) {
  if (hours == null || hours === "") return { sleepHours: "", sleepMinutes: "" };
  const total = Math.round(Number(hours) * 60);
  return { sleepHours: String(Math.floor(total / 60)), sleepMinutes: String(total % 60) };
}

export function joinSleep(hours, minutes) {
  if (hours === "" && minutes === "") return null;
  const h = Number(hours), m = Number(minutes);
  if (!Number.isInteger(h) || !Number.isInteger(m) || h < 0 || h > 24 ||
      m < 0 || m > 59 || h * 60 + m > 1440) {
    throw new Error("Podaj czas snu od 0 h 0 min do 24 h 0 min.");
  }
  return (h * 60 + m) / 60;
}

export function formatSleep(hours) {
  const { sleepHours, sleepMinutes } = splitSleep(hours);
  return sleepHours === "" ? "—" : `${sleepHours} h ${String(sleepMinutes).padStart(2, "0")} min`;
}
