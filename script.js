// Menu and scroll reveal. No libraries needed.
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

const reveals = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => entries.forEach((entry) => {
    if (entry.isIntersecting) { entry.target.classList.add("is-in"); observer.unobserve(entry.target); }
  }), { rootMargin: "0px 0px -60px" });
  reveals.forEach((el) => observer.observe(el));
} else {
  reveals.forEach((el) => el.classList.add("is-in"));
}

// Photo gallery: tapping a small photo shows it large. Without JavaScript the links open the photo.
document.querySelectorAll("[data-gallery]").forEach((gallery) => {
  const photo = gallery.querySelector("figure img");
  const caption = gallery.querySelector("figcaption");
  gallery.addEventListener("click", (e) => {
    const thumb = e.target.closest(".thumb");
    if (!thumb || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    gallery.querySelector(".thumb[aria-current]")?.removeAttribute("aria-current");
    thumb.setAttribute("aria-current", "true");
    photo.src = thumb.href;
    photo.alt = thumb.dataset.alt;
    caption.textContent = thumb.dataset.caption;
  });
});
