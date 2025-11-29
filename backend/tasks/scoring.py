from datetime import date, timedelta


def days_until(due):
    if not due:
        return None
    today = date.today()
    return (due - today).days


def urgency_score(due):
    d = days_until(due)
    if d is None:
        return 0.0
    if d < 0:
        return 1.0
    horizon = 30
    return max(0.0, 1.0 - min(d, horizon) / horizon)


def effort_score(hours):
    if hours is None:
        return 0.0
    if hours <= 0:
        return 1.0
    return 1.0 / (1.0 + float(hours))


def importance_score(importance):
    if importance is None:
        return 0.0
    return max(0.0, min(1.0, float(importance) / 10.0))


def build_graph(tasks):
    index_by_id = {}
    for i, t in enumerate(tasks):
        idx = t.get("id", i)
        index_by_id[idx] = i
    graph = {t.get("id", i): set(t.get("dependencies", [])) for i, t in enumerate(tasks)}
    return graph, index_by_id


def detect_cycles(graph):
    visited = set()
    stack = set()
    cycles = []

    def dfs(node, path):
        if node in stack:
            cycle_start = path.index(node)
            cycles.append(path[cycle_start:])
            return
        if node in visited:
            return
        visited.add(node)
        stack.add(node)
        for nei in graph.get(node, []):
            dfs(nei, path + [nei])
        stack.remove(node)

    for n in graph.keys():
        dfs(n, [n])
    return cycles


def dependents_count(graph, node):
    count = 0
    for k, v in graph.items():
        if node in v:
            count += 1
    return count


def smart_balance_score(task, all_tasks, weights, graph):
    u = urgency_score(task.get("due_date"))
    im = importance_score(task.get("importance"))
    ef = effort_score(task.get("estimated_hours"))
    node_id = task.get("id")
    if node_id is None:
        node_id = all_tasks.index(task)
    dep_infl = 0.0
    if graph:
        dep_infl = dependents_count(graph, node_id)
        total_candidates = max(1, len(all_tasks) - 1)
        dep_infl = float(dep_infl) / float(total_candidates)

    score = (
        weights.get("urgency_weight", 0.4) * u
        + weights.get("importance_weight", 0.4) * im
        + weights.get("effort_weight", 0.1) * ef
        + weights.get("dependency_weight", 0.1) * dep_infl
    )

    priority = "Low"
    if score >= 0.7:
        priority = "High"
    elif score >= 0.4:
        priority = "Medium"

    explanation = (
        f"Urgency:{u:.2f} Importance:{im:.2f} Effort:{ef:.2f} Dependents:{dep_infl:.2f}"
    )
    return score, priority, explanation

