// DARK MODE TOGGLE SYSTEM
function toggleTheme() {
  const body = document.body;
  const themeBtn = document.getElementById("themeBtn");

  // Toggle dark class
  body.classList.toggle("dark");

  // Change icon & save preference
  if (body.classList.contains("dark")) {
    themeBtn.textContent = "☀️";
    localStorage.setItem("theme", "dark");
  } else {
    themeBtn.textContent = "🌙";
    localStorage.setItem("theme", "light");
  }
}

// Apply saved theme on load
window.addEventListener("DOMContentLoaded", () => {
  const body = document.body;
  const themeBtn = document.getElementById("themeBtn");
  const savedTheme = localStorage.getItem("theme");

  if (savedTheme === "dark") {
    body.classList.add("dark");
    themeBtn.textContent = "☀️";
  } else {
    body.classList.remove("dark");
    themeBtn.textContent = "🌙";
  }
});
