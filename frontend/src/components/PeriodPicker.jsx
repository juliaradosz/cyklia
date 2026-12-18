import { useState } from "react";
import { addDays, iso, parseISO, formatPL } from "../utils.js";
import Icon from "./Icon.jsx";

const DOW = ["Pn", "Wt", "Śr", "Cz", "Pt", "So", "Nd"];

export default function PeriodPicker({ start, end, today, onChange }) {
  const [month, setMonth] = useState(() => parseISO(start || today));
  const y = month.getFullYear(), m = month.getMonth();
  const first = new Date(y, m, 1);
  const lead = (first.getDay() + 6) % 7;
  const firstCell = iso(new Date(y, m, 1 - lead));
  const count = Math.ceil((lead + new Date(y, m + 1, 0).getDate()) / 7) * 7;
  return <div className="period-picker">
    <p className="period-picker-hint">{start ? "Stuknij pierwszy zaznaczony dzień, aby wybrać inną datę." : "Wybierz pierwszy dzień okresu."}</p>
    <div className="period-picker-nav">
      <button className="icon-btn" onClick={() => setMonth(new Date(y, m - 1, 1))} aria-label="Poprzedni miesiąc"><Icon name="chevron-left" size={18}/></button>
      <b>{first.toLocaleDateString("pl-PL", {month: "long", year: "numeric"})}</b>
      <button className="icon-btn" onClick={() => setMonth(new Date(y, m + 1, 1))} aria-label="Następny miesiąc"><Icon name="chevron-right" size={18}/></button>
    </div>
    <div className="period-picker-grid">
      {DOW.map(d => <span className="period-picker-dow" key={d}>{d}</span>)}
      {Array.from({length: count}, (_, i) => {
        const d = addDays(firstCell, i), date = parseISO(d);
        const inRange = start && end && d >= start && d <= end;
        return <button key={d} type="button" className={`period-picker-day${date.getMonth() !== m ? " outside" : ""}${inRange ? " in-range" : ""}${d === start ? " first" : ""}${d === today ? " today" : ""}`}
          aria-label={formatPL(d)} aria-pressed={!!inRange} disabled={d > today || (!!start && d !== start)} onClick={() => onChange(d === start ? "" : d)}>{date.getDate()}</button>;
      })}
    </div>
  </div>;
}
