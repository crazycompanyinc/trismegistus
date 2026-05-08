async function render(id, url) {
  const el = document.getElementById(id);
  try {
    const response = await fetch(url);
    el.textContent = JSON.stringify(await response.json(), null, 2);
  } catch (error) {
    el.textContent = String(error);
  }
}

async function refresh() {
  await Promise.all([
    render("agents", "/agents"),
    render("health", "/system/health"),
    render("events", "/system/radar"),
    render("security", "/security/violations"),
    render("finance", "/budgets/forecast"),
    render("chronicle", "/chronicle/narrative")
  ]);
}

refresh();
setInterval(refresh, 5000);
