// Menu, promo bar, gallery and scroll reveal. No libraries needed.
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
  menu.addEventListener("click", (e) => { if (e.target.closest("a")) setMenu(false); });
}

document.querySelector("[data-promo-close]")?.addEventListener("click", (e) => {
  e.currentTarget.closest(".promo").hidden = true;
});

const main = document.querySelector("[data-gallery-main]");
const thumbs = document.querySelectorAll(".thumb");
thumbs.forEach((thumb) => thumb.addEventListener("click", () => {
  const image = thumb.querySelector("img");
  main.src = image.src;
  main.alt = image.alt;
  thumbs.forEach((t) => t.setAttribute("aria-pressed", String(t === thumb)));
}));

const reveals = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => entries.forEach((entry) => {
    if (entry.isIntersecting) { entry.target.classList.add("is-in"); observer.unobserve(entry.target); }
  }), { rootMargin: "0px 0px -60px" });
  reveals.forEach((el) => observer.observe(el));
} else {
  reveals.forEach((el) => el.classList.add("is-in"));
}
