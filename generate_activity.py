import os
import datetime as dt
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

USER = "drashtijain6"
DAYS = 30

today = dt.datetime.now(dt.timezone.utc).date()
start = today - dt.timedelta(days=DAYS - 1)

query = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

resp = requests.post(
    "https://api.github.com/graphql",
    json={
        "query": query,
        "variables": {
            "login": USER,
            "from": f"{start}T00:00:00Z",
            "to": f"{today}T23:59:59Z",
        },
    },
    headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}"},
    timeout=30,
)
resp.raise_for_status()
weeks = resp.json()["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]

counts = {}
for week in weeks:
    for day in week["contributionDays"]:
        counts[dt.date.fromisoformat(day["date"])] = day["contributionCount"]

dates = [start + dt.timedelta(days=i) for i in range(DAYS)]
values = [counts.get(d, 0) for d in dates]

BG, LINE, TEXT, GRID = "#0D1117", "#58A6FF", "#C9D1D9", "#30363D"

fig, ax = plt.subplots(figsize=(11, 4), facecolor=BG)
ax.set_facecolor(BG)
ax.plot(dates, values, color=LINE, linewidth=2.5, marker="o", markersize=5, markerfacecolor="white")
ax.fill_between(dates, values, color=LINE, alpha=0.2)

ax.set_title("Contribution Activity (last 30 days)", color=TEXT, fontsize=14, pad=14)
ax.set_xticks(dates[::2])
ax.set_xticklabels([d.strftime("%a\n%d %b") for d in dates[::2]], color=TEXT, fontsize=8)
ax.yaxis.set_major_locator(MaxNLocator(integer=True))
ax.set_ylim(0, max(3, max(values) + 1))
ax.tick_params(axis="y", colors=TEXT)
ax.grid(color=GRID, linewidth=0.6)
for spine in ax.spines.values():
    spine.set_visible(False)

os.makedirs("assets", exist_ok=True)
fig.tight_layout()
fig.savefig("assets/activity-graph.svg", facecolor=BG)
