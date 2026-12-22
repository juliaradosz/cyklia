import { useState } from "react";
import Icon from "./Icon.jsx";

export default function CoupleQuiz({ quiz, onSubmit, onLoad, meLabel, otherLabel, mineKey, otherKey, waitingText }) {
  const [state, setState] = useState(quiz);
  const [answers, setAnswers] = useState([]);
  const [step, setStep] = useState(-1);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  if (!state) return null;
  const qs = state.questions;
  const done = !!state.mine;
  const editing = step >= 0;

  async function load(topic) {
    setErr("");
    setBusy(true);
    try {
      setState(await onLoad(topic));
      setStep(-1);
      setAnswers([]);
    } catch (e) {
      setErr(e.message || "Nie udało się wczytać quizu.");
    } finally { setBusy(false); }
  }
  function start() {
    setAnswers(state.mine ? [...state.mine] : []);
    setStep(0);
    setErr("");
  }
  async function next() {
    if (answers[step] == null || busy) return;
    if (step < qs.length - 1) { setStep(step + 1); return; }
    setErr("");
    setBusy(true);
    try {
      setState(await onSubmit(answers, state.topic_id, state.date));
      setStep(-1);
    } catch (e) {
      setErr(e.message || "Nie udało się zapisać odpowiedzi.");
    } finally { setBusy(false); }
  }
  const r = state.result;
  return (
    <div className="j-section quiz">
      <div className="j-sec-head">
        <span className="js-ico"><Icon name="heart" size={17} /></span>
        <b>Quizy dla par</b>
      </div>
      <p className="muted" style={{ fontSize: 13, marginTop: 0 }}>Wybierzcie ten sam temat. Każda osoba odpowiada ze swojej perspektywy; odpowiedzi zobaczycie po ukończeniu przez oboje.</p>
      <label className="field-label" htmlFor={`quiz-topic-${mineKey}`}>Temat quizu</label>
      <select id={`quiz-topic-${mineKey}`} className="sheet-input quiz-topic" value={state.topic_id}
        disabled={busy || editing} onChange={(e) => load(e.target.value)}>
        {(state.topics || []).map((t) => (
          <option key={t.id} value={t.id}>{t.emoji} {t.topic}{t.mine_done && t.other_done ? " · ukończony" : t.mine_done ? " · czekasz" : t.other_done ? " · druga osoba gotowa" : t.id === state.recommended ? " · na dziś" : ""}</option>
        ))}
      </select>
      {editing ? <>
        <div className="quiz-progress" aria-label={`Pytanie ${step + 1} z ${qs.length}`}>
          {qs.map((_, i) => <span key={i} className={i <= step ? "on" : ""} />)}
        </div>
        <div className="muted" style={{ fontSize: 12 }}>Pytanie {step + 1} z {qs.length}</div>
        <div className="quiz-q">{qs[step].q}</div>
        <div className="quiz-opts">
          {qs[step].options.map((o, i) => (
            <button type="button" key={i} className={`quiz-opt${answers[step] === i ? " on" : ""}`}
              aria-pressed={answers[step] === i} disabled={busy} onClick={() => setAnswers(a => { const n = [...a]; n[step] = i; return n; })}>{o}</button>
          ))}
        </div>
        <button className="btn block mt" disabled={busy || answers[step] == null} onClick={next}>
          {step === qs.length - 1 ? "Zapisz odpowiedzi" : "Następne pytanie"}
        </button>
        <div className="quiz-actions">
          {step > 0 && <button className="dp-link" disabled={busy} onClick={() => setStep(step - 1)}>← Wstecz</button>}
          <button className="dp-link" disabled={busy} onClick={() => setStep(-1)}>Anuluj</button>
        </div>
      </> : done && r ? <>
        <div className="quiz-score">
          {r.percent != null && <div className="quiz-ring" style={{ "--p": r.percent }}><span>{r.percent}%</span></div>}
          <div><b>{r.total ? `${r.matches} z ${r.total} zgodnych` : "Brak porównywalnych odpowiedzi"}</b>
            <div className="muted" style={{ fontSize: 13 }}>{r.verdict}</div></div>
        </div>
        <ul className="quiz-list">{r.items.map((it, i) =>
          <li key={i} className={it.match ? "ok" : ""}>
            <div className="ql-q"><span>{it.match === null ? "–" : it.match ? "✓" : "≠"}</span> {it.q}</div>
            <div className="ql-a">{it.match && !it.person ? `Oboje: ${it[mineKey]}` : <>{meLabel}: {it[mineKey]}<br />{otherLabel}: {it[otherKey]}</>}</div>
          </li>)}
        </ul>
        <div className="quiz-actions"><button className="dp-link" disabled={busy} onClick={() => load(state.topic_id)}>Odśwież wynik</button></div>
      </> : <>
        <div className="quiz-wait mt"><span className="quiz-emoji">{state.emoji}</span>
          <div><b>{done ? "Twoje odpowiedzi zapisane" : state.topic}</b>
            <div className="muted" style={{ fontSize: 13 }}>{done ? waitingText : `${qs.length} pytań.${state.other_done ? " Druga osoba już odpowiedziała." : ""}`}</div></div>
        </div>
        {done ? <div className="quiz-actions">
          <button className="btn" disabled={busy} onClick={() => load(state.topic_id)}>Odśwież wynik</button>
          <button className="dp-link" disabled={busy} onClick={start}>Zmień odpowiedzi</button>
        </div> : <button className="btn block" disabled={busy} onClick={start}>Zacznij quiz</button>}
      </>}
      {busy && <p className="muted" role="status">Ładowanie…</p>}
      {err && <div className="error mt" role="alert">{err}</div>}
    </div>
  );
}
