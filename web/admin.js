"use strict";
/* The owner's page (/admin) and the private family link (/our-device/...). It holds no secret:
   the server checks the sign-in or the link's code before it changes anything. */
(() => {
  const KEY = "aj.visitor", box = document.getElementById("our-device");
  const id = () => {
    let v = localStorage.getItem(KEY);
    if (!v) { v = crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now(); localStorage.setItem(KEY, v); }
    return v;
  };
  const send = (on, code, who) => fetch("/api/our-device", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ visitor: who || id(), on, code: code || "" }) }).then(r => r.ok);

  if (box && box.dataset.code) {            // the family link: one tap, then done
    const b = box.querySelector("button"), note = box.querySelector("p");
    b.addEventListener("click", async () => {
      const ok = await send(true, box.dataset.code).catch(() => false);
      note.textContent = ok ? "Done. This device is no longer counted. / முடிந்தது. இந்தச் சாதனம் இனி எண்ணப்படாது." : "That did not work. Please try again.";
      if (ok) b.remove();
    });
  } else if (box) {                         // the admin page: on or off for this browser
    const b = box.querySelector("button"), ours = JSON.parse(box.dataset.ours || "[]").includes(localStorage.getItem(KEY));
    b.textContent = ours ? "Count this device again" : "Don’t count this device";
    box.querySelector("span").textContent = ours ? "This device is left out of the numbers." : "This device is being counted as a visitor.";
    b.addEventListener("click", async () => { if (await send(!ours).catch(() => false)) location.reload(); });
    const copy = document.getElementById("copy-link");
    copy?.addEventListener("click", async () => { await navigator.clipboard.writeText(copy.dataset.link); copy.textContent = "Copied"; });
  }
  // this very browser is certainly the owner's; the server can only guess the rest
  document.querySelectorAll("details.trip").forEach(d => {
    if (d.dataset.visitor !== localStorage.getItem(KEY)) return;
    const badge = d.querySelector(".badge");
    d.classList.add("guess"); badge.hidden = false; badge.textContent = "You: this browser";
  });
  document.querySelectorAll(".ours-btn").forEach(b => b.addEventListener("click", async () => {
    if (!confirm("Leave this visitor out of all the numbers?")) return;
    if (await send(true, "", b.dataset.visitor).catch(() => false)) location.reload(); else b.textContent = "That did not work. Please try again.";
  }));
  // a table row opens the details under it; a saved person's are read from the server the first time
  const open = async row => {
    const more = row.nextElementSibling, on = more.hidden;
    more.hidden = !on; row.setAttribute("aria-expanded", String(on));
    if (!on || !row.dataset.person || row.dataset.read) return;
    const cell = more.firstElementChild;
    try {
      const r = await fetch(`/admin/people/${row.dataset.person}`);
      if (!r.ok) throw new Error();
      const list = document.createElement("dl");
      for (const [name, value] of (await r.json()).facts) {
        const dt = document.createElement("dt"), dd = document.createElement("dd");
        dt.textContent = name; dd.textContent = value; list.append(dt, dd);
      }
      cell.replaceChildren(list); row.dataset.read = "1";
    } catch { cell.textContent = "Could not load this. Please sign in again and retry."; }
  };
  document.querySelectorAll("tr.row").forEach(row => {
    row.addEventListener("click", e => { if (!e.target.closest("a, button, form, input")) open(row); });
    row.addEventListener("keydown", e => { if (e.key === "Enter" && e.target === row) open(row); });
  });
  // a link to a visitor opens that visitor's steps
  const jump = () => { const d = /^#visitor-\d+$/.test(location.hash) && document.querySelector(location.hash); if (d) { d.open = true; d.scrollIntoView({ block: "start" }); } };
  addEventListener("hashchange", jump);
  document.querySelectorAll('a[href^="#visitor-"]').forEach(a => a.addEventListener("click", () => setTimeout(jump)));
  jump();
  document.getElementById("show-pii")?.addEventListener("change", e => document.body.classList.toggle("pii-on", e.target.checked));
  document.querySelectorAll("form[data-confirm]").forEach(f => f.addEventListener("submit", e => { if (!confirm(f.dataset.confirm)) e.preventDefault(); }));
})();
