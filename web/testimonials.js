/* "What people say": shows real testimonials from testimonials.json.
   The section stays hidden while the list is empty. */
const USED_LABEL = {
  matching: ["திருமணப் பொருத்தம்", "Marriage matching"],
  kundli: ["ஜாதகம்", "Kundli"],
  calendar: ["எதிர்காலப் பலன்", "Future Forecast"],
};
let testimonialList = [];

function renderTestimonials() {
  const box = document.getElementById("testimonials");
  if (!box) return;
  box.hidden = testimonialList.length === 0;
  if (box.hidden) return;
  const other = lang === "ta" ? "en" : "ta";
  document.getElementById("testimonial-cards").replaceChildren(...testimonialList.map(t => {
    const quote = t[lang] || t[other] || "";
    const used = (t.used || []).map(u => USED_LABEL[u] && T(USED_LABEL[u][0], USED_LABEL[u][1])).filter(Boolean);
    const initial = [...(t.name || "?").trim()][0].toUpperCase();
    return el("figure", { className: "tcard" },
      el("span", { className: "tquote", "aria-hidden": "true" }, "“"),
      el("blockquote", {}, quote),
      el("figcaption", {},
        el("span", { className: "tavatar", "aria-hidden": "true" }, initial),
        el("div", {}, el("b", {}, t.name || ""),
          t.place ? el("span", {}, t.place) : null,
          used.length ? el("em", {}, used.join(" · ")) : null)));
  }));
  document.getElementById("t-prev").setAttribute("aria-label", T("முந்தையது", "Previous"));
  document.getElementById("t-next").setAttribute("aria-label", T("அடுத்தது", "Next"));
  startSlider();
}

/* side-by-side slider: arrows, swipe/scroll, and a slow auto-advance that
   stops on hover or focus and never runs for people who prefer less motion */
let sliderTimer = 0;
function slide(direction) {
  const track = document.getElementById("testimonial-cards");
  const card = track.querySelector(".tcard");
  if (!card) return;
  const step = card.offsetWidth + parseFloat(getComputedStyle(track).columnGap || 18);   // offsetWidth: the same units as scrolling, also under the page zoom
  const atEnd = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
  if (direction > 0 && atEnd) track.scrollTo({ left: 0, behavior: "smooth" });
  else track.scrollBy({ left: direction * step, behavior: "smooth" });
}
function startSlider() {
  clearInterval(sliderTimer);
  const track = document.getElementById("testimonial-cards");
  const overflowing = track.scrollWidth > track.clientWidth + 4;
  document.querySelector(".t-nav").hidden = !overflowing;
  if (!overflowing || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  sliderTimer = setInterval(() => { if (!track.matches(":hover, :focus-within")) slide(1); }, 5000);
}
document.getElementById("t-prev").addEventListener("click", () => slide(-1));
document.getElementById("t-next").addEventListener("click", () => slide(1));
addEventListener("resize", () => { if (testimonialList.length) startSlider(); });

(async function loadTestimonials() {
  try {
    const response = await fetch("/testimonials.json", { cache: "no-cache" });
    if (!response.ok) return;
    const data = await response.json();
    testimonialList = (data.testimonials || []).filter(t => t && (t.ta || t.en));
  } catch { /* no file or bad JSON: leave the section hidden */ }
  renderTestimonials();
})();
