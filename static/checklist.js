// Each task: [group, text, reason, condition]
const TASKS = [
  ["Two weeks before", "Call your insurer with the dates", "Ask how your policy defines vacant and unoccupied, and get the answer by email.", a => a.days >= 14],
  ["Two weeks before", "Name one person who will check the house", "Give them a key, the alarm code, the location of the main water valve and a plumber's number.", a => a.days >= 7],
  ["Two weeks before", "Have the heating system serviced", "Your pipes depend on it running unattended.", a => a.freeze && a.plan === "heat" && a.days >= 30],
  ["Two weeks before", "Put heating fuel on automatic delivery", "An empty tank shuts the heat off just as surely as a broken furnace.", a => a.fuel && a.plan === "heat" && a.freeze],
  ["Two weeks before", "Set up a freeze alarm that can reach you", "Test it by raising the low-temperature alert above the room temperature until it triggers.", a => a.freeze && a.plan === "heat"],
  ["Two weeks before", "Book a plumber, or set aside a day, for the drain-down", "Boilers, radiant floors and fire sprinklers need someone who works on them.", a => a.plan === "drain"],
  ["Two weeks before", "Forward the mail and pause deliveries", "A full mailbox tells everyone the house is empty.", a => a.days >= 7],
  ["The day you leave: water", "Shut the main water valve, then open a tap to confirm it holds", "Leave the water on if it feeds a fire sprinkler system, and ask the sprinkler company first.", a => true],
  ["The day you leave: water", "Switch off the well pump at the breaker", "Do this after shutting the valve, then open a tap to release the pressure.", a => a.well],
  ["The day you leave: water", "Drain the pipes, water heater, toilets and appliances", "Follow the full drain-down guide. Partly drained pipes can still split.", a => a.plan === "drain"],
  ["The day you leave: water", "Pour plumbing antifreeze into every trap and toilet bowl", "Use propylene glycol sold for RVs and plumbing. Never use car antifreeze.", a => a.plan === "drain"],
  ["The day you leave: water", "Turn the water heater down or off", "Vacation mode suits a week or two. For longer, turn it off as the manual describes.", a => a.plan !== "drain" && a.days >= 7],
  ["The day you leave: water", "Disconnect hoses and drain the outdoor faucets", "A hose left on can trap water in a frost-free faucet.", a => a.freeze],
  ["The day you leave: water", "Test the sump pump and its backup battery", "Pour in a bucket of water and watch it switch on.", a => a.sump],
  ["The day you leave: water", "Top up floor drains and rarely used traps", "A dry trap lets sewer gas and insects in.", a => a.plan !== "drain" && a.days >= 30],
  ["The day you leave: heat and air", "Set the thermostat to 55°F or higher", "Go higher for an older or drafty house. Replace the thermostat batteries.", a => a.freeze && a.plan === "heat"],
  ["The day you leave: heat and air", "Open cabinet doors under sinks and interior doors", "Warm air has to reach pipes in outside walls.", a => a.freeze && a.plan === "heat"],
  ["The day you leave: heat and air", "Set the air conditioner no higher than 85°F", "It needs to run now and then to pull moisture out. Clear the condensate line first.", a => a.humid],
  ["The day you leave: kitchen and power", "Empty the refrigerator, unplug it and prop the doors open", "A closed, warm refrigerator grows mold.", a => a.days >= 30],
  ["The day you leave: kitchen and power", "Clear out food that would spoil in a power cut", "Leave a coin on a cup of ice in the freezer. If it has sunk, the freezer thawed.", a => a.days < 30],
  ["The day you leave: kitchen and power", "Unplug what isn't needed", "Keep power on for the heat, sump pump, alarm, router and any sensors.", a => true],
  ["The day you leave: kitchen and power", "Take out the trash and run the disposal", "Check the pantry for open packages too.", a => true],
  ["The day you leave: locking up", "Lock every window and door, and the garage", "Include the attached garage's inner door.", a => true],
  ["The day you leave: locking up", "Photograph each room, the meters and the thermostat", "Dated photos help with a claim and show your checker what normal looks like.", a => a.days >= 14],
  ["The day you leave: locking up", "Hand over the visit log", "Regular dated checks are the record you'll want if something goes wrong.", a => a.days >= 14],
];
function pick(a) { return TASKS.filter(t => t[3](a)); }

if (typeof document !== "undefined") {
  const form = document.getElementById("plan-form"), out = document.getElementById("plan-result");
  const KEY = "ehg-checklist";
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; } catch {}
  const store = () => { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch {} };
  const read = () => { const f = new FormData(form); return { days: +f.get("days"), plan: f.get("plan"), freeze: f.get("season") === "freeze", humid: f.get("season") === "humid", well: f.has("well"), sump: f.has("sump"), fuel: f.has("fuel") }; };
  function draw() {
    const tasks = pick(read()), done = saved.done || {};
    out.textContent = "";
    const count = document.createElement("p"); count.className = "verdict"; out.append(count);
    const tally = () => { count.textContent = `${tasks.filter(t => done[t[1]]).length} of ${tasks.length} done`; };
    let group, ul;
    for (const [g, text, why] of tasks) {
      if (g !== group) { group = g; const h = document.createElement("h2"); h.textContent = g; ul = document.createElement("ul"); ul.className = "tasks"; out.append(h, ul); }
      const li = document.createElement("li"), lb = document.createElement("label"), box = document.createElement("input"), s = document.createElement("span"), p = document.createElement("p");
      box.type = "checkbox"; box.checked = !!done[text]; s.textContent = text; p.textContent = why;
      box.addEventListener("change", () => { done[text] = box.checked; saved.done = done; store(); tally(); });
      lb.append(box, s); li.append(lb, p); ul.append(li);
    }
    const b = document.createElement("button"); b.className = "noprint"; b.type = "button"; b.textContent = "Print this list"; b.addEventListener("click", () => print());
    out.append(b); tally();
  }
  for (const [k, v] of Object.entries(saved.form || {})) { const el = form.elements[k]; if (el) el.type === "checkbox" ? el.checked = v : el.value = v; }
  form.addEventListener("input", () => { saved.form = {}; for (const el of form.elements) if (el.name) saved.form[el.name] = el.type === "checkbox" ? el.checked : el.value; store(); draw(); });
  form.addEventListener("submit", e => e.preventDefault());
  draw();
}
if (typeof module !== "undefined") module.exports = { pick };
