# Smart Task Analyzer

## Setup Instructions

1. Install Python 3.10+ and pip.
2. Navigate to `task-analyzer/backend` and run `pip install -r requirements.txt`.
3. Start the server with `python manage.py migrate && python manage.py runserver`.
4. Open `task-analyzer/frontend/index.html` in a browser; the frontend calls `http://localhost:8000/api/...`.

## Installation Steps

- Dependencies are listed in `task-analyzer/backend/requirements.txt`.
- The backend uses Django and Django REST Framework.

## Algorithm Explanation

Smart Balance ranks tasks using a weighted combination of four signals designed to reflect real-world tradeoffs. Urgency measures how soon a task is due, giving the strongest signal to past-due items and scaling upcoming deadlines over a 30‑day horizon. This linear decay keeps the model interpretable and avoids prematurely overprioritizing items far in the future. Importance maps the input 1–10 scale to a 0–1 range, contributing proportionally to the final score and ensuring highly impactful work rises appropriately.

Effort prefers quick wins. Rather than subtracting hours directly, the strategy uses a reciprocal form `1/(1+hours)` so lower effort contributes more, while very large estimates taper to a minimal effect. This rewards tasks that can be finished quickly without eclipsing high-impact or urgent work. Dependency influence represents how many other tasks name a task as a prerequisite. Unlocking tasks that unblock multiple downstream items is often more valuable than tackling isolated work, so the influence is computed as the fraction of tasks that depend on the candidate.

The final score is a weighted sum `score = wu*U + wi*I + we*E + wd*D` with configurable weights. Defaults balance urgency and importance equally at 0.4 each, with smaller weights on effort and dependency influence at 0.1 each. Teams can tune these weights to reflect organizational priorities, such as stronger deadline pressure or a higher premium on enabling work.

Robustness is built in. Inputs are validated; missing due dates contribute zero urgency, importance must be 1–10, and effort must be non‑negative. The dependency graph is analyzed using DFS to detect cycles, and any circular paths are surfaced directly in task explanations. This ensures planners can resolve structural issues before scheduling. The output also labels tasks as High, Medium, or Low priority using simple thresholds to provide an at‑a‑glance view.

Alternative strategies are available for exploration in the frontend: Fastest Wins (lowest estimated hours), High Impact (highest importance), and Deadline Driven (earliest due dates). Smart Balance remains the recommended default because it integrates all signals and captures blocking relationships while keeping the model transparent and tunable.

## Design Decisions

- Stateless analysis endpoints to avoid persistence complexity.
- DRF serializers validate inputs and normalize data.
- Simple thresholds label priorities: High (>=0.7), Medium (>=0.4), Low.
- Frontend performs alternative strategies client-side; Smart Balance uses the backend.

## Edge Cases Handled

- Missing due dates, non-positive effort, and importance bounds.
- Cycle detection across any size graph and reporting.
- Invalid JSON and schema errors return 400 with messages.

## Time Breakdown

- Backend scaffolding and API: 2.5h
- Scoring algorithm + cycles: 1.0h
- Frontend UI + integration: 1.5h
- Tests: 1.0h
- Docs & polish: 0.5h

## Future Improvements

- Persist tasks and maintain sessions for suggestions.
- Consider weekends and holidays in urgency calculations.
- Dependency graph visualization and Eisenhower Matrix.
- Learn weights from past outcomes.

## Bonus Features Attempted

- Client-side alternative strategies for exploration.
