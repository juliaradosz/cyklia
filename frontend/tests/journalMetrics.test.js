import { test } from "node:test";
import assert from "node:assert/strict";
import { stressLevel, splitSleep, joinSleep, formatSleep } from "../src/journalMetrics.js";

test("stress categories and boundaries, including zero", () => {
  for (const [score, label] of [[0,"Odprężony"],[29,"Odprężony"],[30,"Normalny"],[59,"Normalny"],[60,"Średni"],[79,"Średni"],[80,"Wysoki"],[100,"Wysoki"]]) {
    assert.equal(stressLevel(String(score)).label, label);
  }
  for (const score of ["", null, -1, 101, 2.5]) assert.equal(stressLevel(score), null);
});

test("sleep hours and minutes round-trip without losing minutes", () => {
  assert.equal(joinSleep("", ""), null);
  assert.equal(joinSleep("0", "0"), 0);
  assert.equal(joinSleep("", "45"), .75);
  assert.equal(joinSleep("7", "30"), 7.5);
  for (let n = 0; n <= 1440; n++) {
    const {sleepHours, sleepMinutes} = splitSleep(n / 60);
    assert.equal(Math.round(joinSleep(sleepHours, sleepMinutes) * 60), n);
  }
  assert.equal(formatSleep(7 + 23/60), "7 h 23 min");
  for (const [h, m] of [["24", "1"], ["7","60"], ["-1","0"], ["1.5","0"]]) assert.throws(() => joinSleep(h,m));
});
