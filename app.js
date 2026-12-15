(function () {
  const endpoint = window.EVENTSYNC_STATS_URL;
  if (!endpoint) return;
  const ids = ["workshops", "capacity", "registered", "checked_in", "pending"];
  async function refreshStats() {
    try {
      const response = await fetch(endpoint, {headers: {"Accept": "application/json"}});
      if (!response.ok) return;
      const data = await response.json();
      ids.forEach(key => {
        const el = document.getElementById(key);
        if (el) el.textContent = data[key];
      });
      const activity = document.getElementById("activity");
      if (activity) {
        activity.innerHTML = "";
        if (!data.recent.length) {
          activity.textContent = "No activity yet. Create a workshop to get started.";
        } else {
          data.recent.forEach(item => {
            const row = document.createElement("div");
            row.className = "activity-item";
            const copy = document.createElement("div");
            const title = document.createElement("b");
            title.textContent = item.action;
            const details = document.createElement("p");
            details.textContent = item.details;
            const time = document.createElement("time");
            time.textContent = item.time;
            copy.append(title, details);
            row.append(copy, time);
            activity.append(row);
          });
        }
      }
    } catch (error) {
      console.warn("Dashboard refresh failed", error);
    }
  }
  refreshStats();
  window.setInterval(refreshStats, 10000);
})();
