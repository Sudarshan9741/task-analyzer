from datetime import date, timedelta
from django.test import TestCase
from rest_framework.test import APIClient
from .scoring import urgency_score, effort_score, importance_score, build_graph, detect_cycles, smart_balance_score


class ScoringTests(TestCase):
    def test_scoring_algorithm_correctness(self):
        tasks = [
            {"id": 1, "title": "Past due high", "due_date": date.today() - timedelta(days=1), "estimated_hours": 2, "importance": 9, "dependencies": []},
            {"id": 2, "title": "Low importance", "due_date": date.today() + timedelta(days=20), "estimated_hours": 1, "importance": 3, "dependencies": []},
            {"id": 3, "title": "Big effort", "due_date": date.today() + timedelta(days=2), "estimated_hours": 20, "importance": 8, "dependencies": []},
        ]

        graph, _ = build_graph(tasks)
        weights = {"urgency_weight": 0.4, "importance_weight": 0.4, "effort_weight": 0.1, "dependency_weight": 0.1}
        scores = []
        for t in tasks:
            s, p, e = smart_balance_score(t, tasks, weights, graph)
            scores.append(s)

        self.assertGreater(scores[0], scores[1])
        self.assertGreater(scores[0], scores[2])

    def test_circular_dependency_detection(self):
        tasks = [
            {"id": 1, "title": "A", "due_date": None, "estimated_hours": 1, "importance": 5, "dependencies": [2]},
            {"id": 2, "title": "B", "due_date": None, "estimated_hours": 1, "importance": 5, "dependencies": [1]},
        ]
        graph, _ = build_graph(tasks)
        cycles = detect_cycles(graph)
        self.assertTrue(any(len(c) >= 2 for c in cycles))


class ApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_analyze_endpoint(self):
        payload = {
            "tasks": [
                {"title": "Fix login", "due_date": (date.today() + timedelta(days=1)).isoformat(), "estimated_hours": 3, "importance": 8, "dependencies": []},
                {"title": "Write docs", "due_date": (date.today() + timedelta(days=10)).isoformat(), "estimated_hours": 1, "importance": 3, "dependencies": []},
            ],
            "weights": {"urgency_weight": 0.4, "importance_weight": 0.4, "effort_weight": 0.1, "dependency_weight": 0.1},
        }
        res = self.client.post("/api/tasks/analyze/", payload, format="json")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data.get("strategy"), "Smart Balance")
        self.assertIn("tasks", data)
        self.assertTrue(len(data["tasks"]) >= 2)

