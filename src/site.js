// Consolidated Training Insights website: the mobile menu and the fade-in as sections scroll into view. No tracking.
document.documentElement.classList.remove("no-js");
const menu = document.querySelector(".menu"), list = document.getElementById("nav-list");
if (menu && list) menu.addEventListener("click", () => {
  const open = list.classList.toggle("open"); menu.setAttribute("aria-expanded", open);
});
if ("IntersectionObserver" in window) {
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), {rootMargin: "0px 0px -8% 0px"});
  document.querySelectorAll(".reveal").forEach(el => io.observe(el));
} else document.querySelectorAll(".reveal").forEach(el => el.classList.add("in"));
