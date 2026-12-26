/* Solid Tamil-style icons for the 12 rasis, on a 64 x 64 grid.
   Shapes are filled in the current colour; details are cut out in var(--cut)
   (set by whichever background the icon sits on). */
const RASI_ICONS = (() => {
  const mane = [...Array(10)].map((_, k) => {
    const a = (k * 36 * Math.PI) / 180;
    return `<circle cx="${(19 + 11.5 * Math.cos(a)).toFixed(1)}" cy="${(27 + 11.5 * Math.sin(a)).toFixed(1)}" r="5"/>`;
  }).join("");
  return [
    // 0 Mesham: ram with a spiral horn
    `<path d="M26 30C34 24 52 26 54 36C55 44 48 48 40 47H30C26 46 25 40 26 30Z"/><ellipse cx="22" cy="38" rx="7" ry="9"/><circle cx="19" cy="24" r="10"/><circle cx="19" cy="24" r="6" class="c"/><circle cx="19" cy="24" r="2.5"/><rect x="30" y="44" width="4" height="14" rx="1.5"/><rect x="37" y="44" width="4" height="14" rx="1.5"/><rect x="44" y="44" width="4" height="14" rx="1.5"/><rect x="50" y="44" width="4" height="12" rx="1.5"/><circle cx="20" cy="36" r="1.6" class="cf"/>`,
    // 1 Rishabam: bull
    `<path d="M18 28C26 20 50 22 56 30C58 38 52 44 46 44H24C18 44 14 36 18 28Z"/><path d="M6 30C6 24 12 22 18 26L22 40C20 46 10 46 8 40Z"/><path d="M8 28C2 26 2 18 6 12C7 19 10 21 14 24Z"/><path d="M18 26C23 21 22 14 18 10C18 17 15 21 13 24Z"/><rect x="22" y="42" width="4" height="16" rx="1.5"/><rect x="29" y="42" width="4" height="16" rx="1.5"/><rect x="44" y="42" width="4" height="16" rx="1.5"/><rect x="51" y="40" width="4" height="16" rx="1.5"/><circle cx="13" cy="33" r="1.6" class="cf"/><path d="M26 30Q38 26 50 32" class="c"/>`,
    // 2 Mithunam: couple
    `<circle cx="20" cy="11" r="6"/><circle cx="44" cy="11" r="6"/><path d="M13 20H27L31 56H10Z"/><path d="M37 20H51L57 56H33Z"/><rect x="26" y="30" width="12" height="5" rx="2"/><path d="M15 44H27M38 44H54" class="c"/>`,
    // 3 Kadagam: crab
    `<ellipse cx="32" cy="38" rx="15" ry="10"/><circle cx="12" cy="20" r="7.5"/><circle cx="52" cy="20" r="7.5"/><path d="M12 12V20M52 12V20" class="c"/><path d="M20 32L14 25M44 32L50 25" stroke-width="4"/><path d="M18 42L7 48M20 46L12 57M46 42L57 48M44 46L52 57" stroke-width="3.5" fill="none"/><path d="M27 29V23M37 29V23" stroke-width="3"/><circle cx="27" cy="22" r="2.8"/><circle cx="37" cy="22" r="2.8"/><path d="M23 38H41M25 43H39" class="c"/>`,
    // 4 Simmam: lion with mane
    `<path d="M26 32C34 27 52 29 54 38C54 44 50 47 44 47H30C26 45 26 38 26 32Z"/>${mane}<circle cx="19" cy="27" r="10.5"/><circle cx="15.5" cy="25" r="1.6" class="cf"/><circle cx="22.5" cy="25" r="1.6" class="cf"/><path d="M16 31H22L19 34Z" class="cf"/><rect x="29" y="44" width="4" height="14" rx="1.5"/><rect x="36" y="44" width="4" height="14" rx="1.5"/><rect x="44" y="44" width="4" height="14" rx="1.5"/><rect x="50" y="43" width="4" height="13" rx="1.5"/><path d="M54 37C61 36 63 28 58 22" fill="none" stroke-width="3"/><circle cx="58" cy="21" r="3.6"/>`,
    // 5 Kanni: maiden with grain
    `<circle cx="27" cy="12" r="5.5"/><circle cx="33" cy="8" r="3.2"/><path d="M27 18C21 26 19 40 17 56H39C37 40 33 26 27 18Z"/><path d="M30 28L44 36" stroke-width="4.5" fill="none"/><path d="M44 36L50 16" stroke-width="2.5" fill="none"/><circle cx="50" cy="11" r="2.6"/><circle cx="46" cy="16" r="2.6"/><circle cx="54" cy="17" r="2.6"/><circle cx="45" cy="23" r="2.6"/><circle cx="53" cy="23" r="2.6"/><rect x="12" y="56" width="32" height="5" rx="2.5"/><path d="M20 44H37M21 50H36" class="c"/>`,
    // 6 Thulam: scales
    `<circle cx="32" cy="8" r="4"/><path d="M32 10V55M20 56H44M9 20H55" stroke-width="4" fill="none"/><path d="M9 20L3 40M9 20L17 40M55 20L47 40M55 20L61 40" stroke-width="1.8" fill="none"/><path d="M2 40H19C19 51 2 51 2 40Z"/><path d="M45 40H62C62 51 45 51 45 40Z"/>`,
    // 7 Viruchigam: scorpion
    `<ellipse cx="32" cy="41" rx="6.5" ry="10"/><circle cx="32" cy="28" r="5"/><path d="M27 34C17 34 13 28 16 22M37 34C47 34 51 28 48 22" fill="none" stroke-width="3.5"/><ellipse cx="16" cy="19" rx="6" ry="4" transform="rotate(-35 16 19)"/><ellipse cx="48" cy="19" rx="6" ry="4" transform="rotate(35 48 19)"/><path d="M32 51C32 63 51 61 49 46C48 38 41 37 43 30" fill="none" stroke-width="5"/><path d="M43 31L47 21L39 26Z"/><path d="M27 38L18 41M27 43L18 48M37 38L46 41M37 43L46 48" stroke-width="2.5" fill="none"/><path d="M28 39H36M28 44H36M29 49H35" class="c" stroke-width="1.5"/>`,
    // 8 Dhanusu: bow and arrow
    `<path d="M20 6C48 20 48 44 20 58" fill="none" stroke-width="4.5"/><path d="M20 6V58" stroke-width="1.8"/><path d="M6 32H52" stroke-width="3" fill="none"/><path d="M60 32L47 25V39Z"/><path d="M6 32L2 27M6 32L2 37M13 32L9 27M13 32L9 37" stroke-width="2.5" fill="none"/>`,
    // 9 Makaram: makara
    `<path d="M4 32C10 26 22 24 32 26C46 22 57 30 55 40C54 47 48 49 44 47C49 44 48 40 44 38C40 44 28 46 20 42C14 40 8 38 4 32Z"/><path d="M28 25L32 16L36 25ZM38 24L43 16L47 26Z"/><rect x="24" y="42" width="4" height="12" rx="1.5"/><rect x="34" y="42" width="4" height="12" rx="1.5"/><circle cx="14" cy="30" r="1.8" class="cf"/><path d="M6 33L17 35" class="c"/><path d="M26 33Q30 30 34 33M36 33Q40 30 44 33" class="c"/>`,
    // 10 Kumbam: pot, coconut, mango leaves
    `<path d="M20 27C8 35 14 56 32 56C50 56 56 35 44 27Z"/><ellipse cx="32" cy="26" rx="12" ry="4"/><circle cx="32" cy="18" r="7"/><path d="M32 13C26 4 18 4 14 10C20 12 26 14 32 14Z"/><path d="M32 13C38 4 46 4 50 10C44 12 38 14 32 14Z"/><path d="M32 12C29 6 30 2 32 0C34 2 35 6 32 12Z"/><path d="M15 39Q32 46 49 39M17 47Q32 53 47 47" class="c" stroke-width="2"/>`,
    // 11 Meenam: two fish
    `<path d="M8 21C16 11 34 11 42 21C34 31 16 31 8 21Z"/><path d="M40 21L56 12V30Z"/><circle cx="16" cy="19" r="2" class="cf"/><path d="M24 15Q28 21 24 27M30 14Q34 21 30 28" class="c"/><path d="M56 45C48 35 30 35 22 45C30 55 48 55 56 45Z"/><path d="M24 45L8 36V54Z"/><circle cx="48" cy="43" r="2" class="cf"/><path d="M40 39Q36 45 40 51M34 38Q30 45 34 52" class="c"/>`,
  ];
})();

/* An <svg> element holding one rasi icon (static trusted markup, no user input). */
function rasiIcon(index, size = 40) {
  const holder = document.createElement("template");
  holder.innerHTML = `<svg viewBox="0 0 64 64" width="${size}" height="${size}" fill="currentColor" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${RASI_ICONS[index]}</svg>`;
  return holder.content.firstChild;
}
