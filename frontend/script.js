const state = { tasks: [] };

function parseDeps(val) {
  if (!val) return [];
  return val.split(",").map(s => s.trim()).filter(Boolean).map(Number).filter(n => !Number.isNaN(n));
}

function setStatus(msg) { document.getElementById("status").textContent = msg; }

document.getElementById("task-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const title = document.getElementById("title").value.trim();
  const due_date = document.getElementById("due_date").value || null;
  const estimated_hours = Number(document.getElementById("estimated_hours").value);
  const importance = Number(document.getElementById("importance").value);
  const dependencies = parseDeps(document.getElementById("dependencies").value);

  if (!title || Number.isNaN(estimated_hours) || Number.isNaN(importance)) {
    setStatus("Invalid input");
    return;
  }
  const id = state.tasks.length + 1;
  state.tasks.push({ id, title, due_date, estimated_hours, importance, dependencies });
  setStatus(`Added task #${id}`);
  e.target.reset();
  renderTasks(state.tasks);
});

document.getElementById("load-json").addEventListener("click", () => {
  try {
    const arr = JSON.parse(document.getElementById("json-input").value || "[]");
    state.tasks = arr.map((t, i) => ({ id: t.id ?? i + 1, title: t.title, due_date: t.due_date ?? null, estimated_hours: t.estimated_hours ?? 0, importance: t.importance ?? 1, dependencies: t.dependencies ?? [] }));
    renderTasks(state.tasks);
    setStatus(`Loaded ${state.tasks.length} tasks from JSON`);
  } catch (e) {
    setStatus("Invalid JSON");
  }
});

document.getElementById("analyze").addEventListener("click", async () => {
  const strategy = document.getElementById("strategy").value;
  const w = {
    urgency_weight: Number(document.getElementById("w_urgency").value),
    importance_weight: Number(document.getElementById("w_importance").value),
    effort_weight: Number(document.getElementById("w_effort").value),
    dependency_weight: Number(document.getElementById("w_dependency").value),
  };

  if (strategy !== "smart_balance") {
    const sorted = localSort(state.tasks, strategy);
    renderResults(sorted.map(t => ({ ...t, score: 0, priority: "-", explanation: `Client-side strategy: ${strategy}` })));
    return;
  }

  setStatus("Analyzing...");
  try {
    const res = await fetch("http://localhost:8000/api/tasks/analyze/", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ tasks: state.tasks, weights: w }) });
    if (!res.ok) throw new Error("Request failed");
    const data = await res.json();
    renderResults(data.tasks);
    setStatus("Done");
  } catch (e) {
    setStatus("Error: " + e.message);
  }
});

function localSort(tasks, strategy) {
  const copy = [...tasks];
  if (strategy === "fastest_wins") {
    copy.sort((a, b) => (a.estimated_hours ?? 0) - (b.estimated_hours ?? 0));
  } else if (strategy === "high_impact") {
    copy.sort((a, b) => (b.importance ?? 0) - (a.importance ?? 0));
  } else if (strategy === "deadline_driven") {
    copy.sort((a, b) => new Date(a.due_date ?? "9999-12-31") - new Date(b.due_date ?? "9999-12-31"));
  }
  return copy;
}

function renderTasks(tasks) {
  const el = document.getElementById("results");
  el.innerHTML = "";
  tasks.forEach(t => {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `<div class="row"><div>${t.title}</div><div>${t.due_date ?? "-"}</div><div>${t.estimated_hours}h</div><div>${t.importance}</div><div>${(t.dependencies || []).join(',')}</div></div>`;
    el.appendChild(card);
  });
}

function renderResults(items) {
  const el = document.getElementById("results");
  el.innerHTML = "";
  items.forEach(t => {
    const card = document.createElement("div");
    card.className = "card";
    const badgeClass = t.priority === "High" ? "high" : t.priority === "Medium" ? "medium" : "low";
    card.innerHTML = `<div class="row"><div>${t.title}</div><div>${t.due_date ?? "-"}</div><div>${t.estimated_hours}h</div><div>${t.importance}</div><div><span class="badge ${badgeClass}">${t.priority}</span></div></div><div class="explanation">Score: ${t.score} • ${t.explanation}</div>`;
    el.appendChild(card);
  });
}
