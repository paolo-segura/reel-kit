// Copy buttons + the caption cycle in the hero reel (2–3 words at a time, like the kit's own captions).
document.querySelectorAll("button.copy").forEach((b) => {
  b.addEventListener("click", async () => {
    const text = document.getElementById(b.dataset.target).innerText.trim();
    try { await navigator.clipboard.writeText(text); } catch (e) {
      const r = document.createRange(); r.selectNodeContents(document.getElementById(b.dataset.target));
      const s = getSelection(); s.removeAllRanges(); s.addRange(r); document.execCommand("copy");
    }
    b.dataset.done = ""; b.textContent = "Copied";
    setTimeout(() => { delete b.dataset.done; b.textContent = "Copy"; }, 2200);
  });
});
const caps = document.querySelectorAll(".reel .cap span");
if (caps.length) {
  let i = 0;
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  caps[0].classList.add("on");
  if (!still) setInterval(() => { caps[i].classList.remove("on"); i = (i + 1) % caps.length; caps[i].classList.add("on"); }, 1100);
}
