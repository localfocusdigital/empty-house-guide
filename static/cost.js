// Heat loss scales with the gap between indoors and outdoors, so the bill does too, roughly.
function estimate({ bill, home, away, outside, months, drain }) {
  if (outside >= home) return null;
  const heat = Math.max(0, bill * (away - outside) / (home - outside)) * months;
  return { heat, diff: heat - drain };
}
if (typeof document !== "undefined") {
  const form = document.getElementById("cost-form"), out = document.getElementById("cost-result");
  const usd = n => "$" + Math.round(n).toLocaleString("en-US");
  const draw = () => {
    const v = Object.fromEntries([...new FormData(form)].map(([k, x]) => [k, x === "" ? NaN : +x]));
    out.textContent = "";
    const a = document.createElement("p"), b = document.createElement("p");
    const r = Object.values(v).some(n => !Number.isFinite(n)) ? undefined : estimate(v);
    if (r === undefined) { b.textContent = "Fill in every box to see the estimate."; out.append(b); return; }
    if (r === null) { b.textContent = "The outdoor average has to be lower than your usual indoor setting."; out.append(b); return; }
    a.className = "verdict"; a.textContent = `About ${usd(r.heat)} to keep the heat on`;
    b.textContent = r.diff > 0 ? `That is ${usd(r.diff)} more than draining.` : `That is ${usd(-r.diff)} less than draining.`;
    out.append(a, b);
  };
  form.addEventListener("input", draw); form.addEventListener("submit", e => e.preventDefault()); draw();
}
if (typeof module !== "undefined") module.exports = { estimate };
