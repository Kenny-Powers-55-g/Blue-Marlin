// Menu and photo gallery. No libraries needed.
document.documentElement.classList.add("js");

const menuButton = document.querySelector("[data-menu-button]");
const menu = document.querySelector("[data-menu]");
if (menuButton && menu) {
  const setMenu = (open) => {
    menu.classList.toggle("is-open", open);
    menuButton.setAttribute("aria-expanded", String(open));
  };
  menuButton.addEventListener("click", () => setMenu(!menu.classList.contains("is-open")));
  document.addEventListener("click", (e) => {
    if (!menu.contains(e.target) && !menuButton.contains(e.target)) setMenu(false);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && menu.classList.contains("is-open")) { setMenu(false); menuButton.focus(); }
  });
  menu.parentElement.addEventListener("focusout", (e) => {
    if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget)) setMenu(false);
  });
  menu.addEventListener("click", (e) => { if (e.target.closest("a")) setMenu(false); });
}

// Photo gallery: small photos, arrows and swiping. Without JavaScript the links open the photo.
document.querySelectorAll("[data-gallery]").forEach((gallery) => {
  const photo = gallery.querySelector("figure img");
  const caption = gallery.querySelector("figcaption");
  const count = gallery.querySelector("[data-count]");
  const strip = gallery.querySelector(".thumbs");
  const thumbs = [...gallery.querySelectorAll(".thumb")];
  let current = 0;
  const show = (index) => {
    thumbs[current].removeAttribute("aria-current");
    current = (index + thumbs.length) % thumbs.length;
    const thumb = thumbs[current];
    thumb.setAttribute("aria-current", "true");
    photo.src = thumb.href;
    photo.alt = thumb.dataset.alt;
    caption.textContent = thumb.dataset.caption;
    count.textContent = `${current + 1} of ${thumbs.length}`;
    strip.scrollTo({ left: thumb.offsetLeft - strip.offsetLeft - (strip.clientWidth - thumb.clientWidth) / 2 });
  };
  gallery.querySelector(".gallery-nav").hidden = false;
  gallery.addEventListener("click", (e) => {
    const step = e.target.closest("[data-step]");
    if (step) return show(current + Number(step.dataset.step));
    const thumb = e.target.closest(".thumb");
    if (!thumb || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    show(thumbs.indexOf(thumb));
  });
  let start = null;
  photo.addEventListener("touchstart", (e) => { start = e.touches.length === 1 ? e.touches[0] : null; }, { passive: true });
  photo.addEventListener("touchend", (e) => {
    if (!start) return;
    const dx = e.changedTouches[0].clientX - start.clientX, dy = e.changedTouches[0].clientY - start.clientY;
    if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.5) show(current + (dx < 0 ? 1 : -1));
    start = null;
  });
});
