/* Keeps the side ad columns between the top banner (or the header) and the footer.
   The columns stay hidden while their slots are empty: they appear by themselves once an
   ad network's code is put inside a slot (in slot() below) and the ad loads. */
(() => {
  const rails = document.createElement("div");
  rails.className = "ad-rails";
  rails.setAttribute("aria-label", "Advertisements");
  const slot = () => `<div class="ad-slot"></div>`;
  rails.innerHTML = `<div class="ad-rail l">${slot()}</div><div class="ad-rail r">${slot()}</div>`;
  document.body.append(rails);
  const top = el => { let y = 0; for (; el; el = el.offsetParent) y += el.offsetTop; return y; };   // page position, in the page's own (zoomed) units
  function place() {
    const hero = [...document.querySelectorAll(".av-hero, .pl-hero")].find(h => h.offsetHeight), head = document.querySelector(".av-header"), foot = document.querySelector(".av-footer");
    const start = (hero && hero.offsetHeight ? top(hero) + hero.offsetHeight : top(head) + head.offsetHeight) + 24;
    const end = top(foot) - 24;
    // room beside the 1140px content, in the page's own units (the page may be zoomed, see style.css)
    const z = parseFloat(getComputedStyle(document.documentElement).zoom) || 1, wide = innerWidth / z;
    const size = wide >= 1140 + 2 * (300 + 36) + 24 ? 300 : wide >= 1140 + 2 * (160 + 28) + 24 ? 160 : 0;
    rails.classList.toggle("w300", size === 300);
    const filled = [...rails.querySelectorAll(".ad-slot")].some(s => s.children.length || s.textContent.trim());
    rails.classList.toggle("on", filled && size > 0 && end - start >= 600);
    rails.style.top = start + "px";
    rails.style.height = Math.max(0, end - start) + "px";
  }
  new ResizeObserver(place).observe(document.body);
  new MutationObserver(() => requestAnimationFrame(place)).observe(rails, { childList: true, subtree: true });
  addEventListener("hashchange", () => requestAnimationFrame(place));
  addEventListener("resize", place);
  document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", () => setTimeout(place)));
  place();
})();
