// 20 F is the outdoor alert threshold from University of Illinois field tests on uninsulated attic pipes.
const ALERT_F = 20;
const FREEZE_F = 32;

function longestRun(hours, limit) {
  let best = 0, run = 0;
  for (const h of hours) { run = h.f <= limit ? run + 1 : 0; best = Math.max(best, run); }
  return best;
}

function assess(hours, state) {
  const low = hours.reduce((a, b) => (b.f < a.f ? b : a));
  const atAlert = hours.filter(h => h.f <= ALERT_F).length;
  const below32 = longestRun(hours, FREEZE_F);
  let coldestDay = Infinity;
  for (let i = 0; i + 24 <= hours.length; i++) {
    coldestDay = Math.min(coldestDay, hours.slice(i, i + 24).reduce((s, h) => s + h.f, 0) / 24);
  }
  const r = { low, atAlert, run: longestRun(hours, ALERT_F), below32, coldestDay };
  if (state === "cold") {
    if (atAlert || coldestDay <= FREEZE_F) return { ...r, level: "high", title: "Pipes in this house could freeze",
      text: "An unheated house drifts toward the outdoor average. Get the heat back on, or shut off the water and drain the pipes, before the cold arrives." };
    if (low.f <= FREEZE_F) return { ...r, level: "watch", title: "Short freezes expected, and the heat is off",
      text: "The house should hold some warmth through a short dip. Pipes in a crawl space, garage or attic have less protection. Draining them is the safer choice for the season." };
  } else {
    if (atAlert) return { ...r, level: "high", title: "Cold enough to freeze vulnerable pipes",
      text: "Have someone confirm that the heat is running and that the house is at 55°F or warmer. Pipes in attics, crawl spaces, garages and outside walls are the ones at risk." };
    if (low.f <= FREEZE_F) return { ...r, level: "watch", title: "Below freezing, above the alert line",
      text: "Pipes inside a heated house should be fine. Check that hoses are off and outdoor faucets are drained or covered. Wind through gaps can freeze exposed pipes at milder temperatures." };
  }
  return { ...r, level: "ok", title: "No freezing hours in this forecast",
    text: "Nothing in the hourly forecast reaches 32°F. Check again before the next cold spell." };
}

if (typeof document !== "undefined" && document.getElementById("freeze-form")) {
  const base = document.body.dataset.base, out = document.getElementById("freeze-result");
  const get = async u => { const r = await fetch(u); if (!r.ok) throw new Error(r.status); return r.json(); };
  let zone;
  const fmt = (t, o) => new Date(t).toLocaleString("en-US", { timeZone: zone, ...o });
  const when = t => fmt(t, { weekday: "short", hour: "numeric" });

  function chart(hours) {
    const W = Math.max(300, out.clientWidth), H = 230, L = 40, R = 10, T = 28, B = 26;
    const lo = Math.floor((Math.min(...hours.map(h => h.f), 15) - 3) / 10) * 10, hi = Math.ceil((Math.max(...hours.map(h => h.f), 36) + 3) / 10) * 10;
    const x = i => L + i / (hours.length - 1) * (W - L - R), y = f => T + (hi - f) / (hi - lo) * (H - T - B);
    const ref = (f, c, t) => `<line x1="${L}" x2="${W - R}" y1="${y(f)}" y2="${y(f)}" stroke="${c}" stroke-width="1.5"/><text x="${L - 6}" y="${y(f) + 4}" text-anchor="end">${t}</text>`;
    let days = "";
    hours.forEach((h, i) => { if (i && fmt(h.t, { hour: "numeric", hourCycle: "h23" }) === "00" && x(i) < W - 34) days += `<text x="${x(i)}" y="${H - 6}">${fmt(h.t, { weekday: "short" })}</text><line x1="${x(i)}" x2="${x(i)}" y1="${T}" y2="${H - B}" stroke="#dde5e8"/>`; });
    const box = document.createElement("div");
    box.className = "chart";
    box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Hourly forecast temperature with lines at 32 and 20 degrees. Daily figures are in the table below.">${days}${ref(32, "#8fa9b1", "32°")}${ref(20, "#a8420f", "20°")}<polyline fill="none" stroke="#33566f" stroke-width="2" stroke-linejoin="round" points="${hours.map((h, i) => x(i).toFixed(1) + "," + y(h.f).toFixed(1)).join(" ")}"/><g class="cur" hidden><line y1="${T}" y2="${H - B}" stroke="#23282e"/><circle r="4.5" fill="#33566f" stroke="#fff" stroke-width="2"/></g></svg><div class="tip" hidden></div>`;
    const svg = box.firstChild, cur = svg.querySelector(".cur"), tip = box.lastChild;
    cur.style.display = "none";
    svg.addEventListener("pointermove", e => {
      const b = svg.getBoundingClientRect();
      const i = Math.min(hours.length - 1, Math.max(0, Math.round(((e.clientX - b.left) / b.width * W - L) / (W - L - R) * (hours.length - 1))));
      cur.style.display = ""; tip.hidden = false;
      const [l, c] = cur.children;
      l.setAttribute("x1", x(i)); l.setAttribute("x2", x(i)); c.setAttribute("cx", x(i)); c.setAttribute("cy", y(hours[i].f));
      tip.textContent = `${when(hours[i].t)}: ${hours[i].f}°F`;
      tip.style.left = Math.min(b.width - tip.offsetWidth, Math.max(0, x(i) / W * b.width - tip.offsetWidth / 2)) + "px";
    });
    svg.addEventListener("pointerleave", () => { cur.style.display = "none"; tip.hidden = true; });
    return box;
  }

  function table(hours) {
    const days = new Map();
    for (const h of hours) { const k = fmt(h.t, { weekday: "short", month: "short", day: "numeric" }); days.set(k, [...(days.get(k) || []), h.f]); }
    const d = document.createElement("details");
    d.innerHTML = `<summary>Daily figures</summary><table><thead><tr><th>Day</th><th>Low</th><th>High</th><th>Hours at 20°F or below</th></tr></thead><tbody>${[...days].map(([k, v]) => `<tr><td>${k}</td><td>${Math.min(...v)}°F</td><td>${Math.max(...v)}°F</td><td>${v.filter(f => f <= ALERT_F).length}</td></tr>`).join("")}</tbody></table>`;
    return d;
  }

  const say = t => { out.textContent = ""; const p = document.createElement("p"); p.textContent = t; out.append(p); return p; };

  document.getElementById("freeze-form").addEventListener("submit", async e => {
    e.preventDefault();
    const zip = document.getElementById("zip").value.trim(), state = document.getElementById("state").value;
    say("Getting the National Weather Service forecast…");
    let place;
    try { place = (await get(`${base}/static/zip/${zip.slice(0, 2)}.json`))[zip]; } catch { place = null; }
    if (!place) return say("That ZIP code isn't in our list. Try a neighboring one.");
    try {
      const point = await get(`https://api.weather.gov/points/${place[0]},${place[1]}`);
      const data = await get(point.properties.forecastHourly);
      zone = point.properties.timeZone;
      const hours = data.properties.periods.map(p => ({ t: p.startTime, f: p.temperatureUnit === "C" ? Math.round(p.temperature * 1.8 + 32) : p.temperature }));
      const r = assess(hours, state);
      const v = say(r.title); v.className = "verdict " + r.level;
      const add = t => { const p = document.createElement("p"); p.textContent = t; out.append(p); };
      add(r.text);
      add(`${place[2]}, ${place[3]}: lowest ${r.low.f}°F, ${when(r.low.t)}.` + (r.atAlert ? ` ${r.atAlert} hours at 20°F or below, the longest stretch ${r.run} hours.` : ""));
      out.append(chart(hours), table(hours));
      const n = document.createElement("p"); n.className = "note";
      n.textContent = "Forecast from the National Weather Service for the area around this ZIP code. Mountain and lakeside houses can run colder than the forecast point.";
      out.append(n);
    } catch { say("The National Weather Service didn't answer. Try again in a few minutes, or search the ZIP code at weather.gov."); }
  });
}
if (typeof module !== "undefined") module.exports = { assess };
