/**
 * Dynamically compute the default 12-month evidence period preceding a given YYYY-MM-DD research date.
 * Never hardcodes years.
 */
export function computeTwelveMonthWindow(researchDateStr: string): {
  start: string;
  end: string;
} {
  const parts = researchDateStr.split("-").map(Number);
  if (parts.length !== 3 || parts.some(Number.isNaN)) {
    const today = new Date().toISOString().slice(0, 10);
    return computeTwelveMonthWindow(today);
  }
  const [year, month, day] = parts;
  const targetYear = year - 1;
  // Last day of target month in targetYear (handles Feb 29 -> Feb 28)
  const maxDayInMonth = new Date(Date.UTC(targetYear, month, 0)).getUTCDate();
  const clampedDay = Math.min(day, maxDayInMonth);
  const start = `${String(targetYear).padStart(4, "0")}-${String(month).padStart(2, "0")}-${String(
    clampedDay
  ).padStart(2, "0")}`;
  return { start, end: researchDateStr };
}
