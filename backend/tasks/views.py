import json
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import TaskInputSerializer, TaskOutputSerializer, WeightsSerializer
from .scoring import smart_balance_score, build_graph, detect_cycles


class AnalyzeView(APIView):
    def post(self, request):
        tasks_data = request.data.get("tasks")
        weights_data = request.data.get("weights", {})
        if tasks_data is None:
            return Response({"error": "tasks payload is required"}, status=status.HTTP_400_BAD_REQUEST)

        input_serializer = TaskInputSerializer(data=tasks_data, many=True)
        input_serializer.is_valid(raise_exception=True)
        tasks = input_serializer.validated_data

        weights_serializer = WeightsSerializer(data=weights_data)
        weights_serializer.is_valid(raise_exception=True)
        weights = weights_serializer.validated_data

        for i, t in enumerate(tasks):
            if t.get("id") is None:
                t["id"] = i
            t.setdefault("dependencies", [])

        graph, index_by_id = build_graph(tasks)
        cycles = detect_cycles(graph)

        results = []
        for t in tasks:
            score, priority, explanation = smart_balance_score(t, tasks, weights, graph)
            if cycles:
                explanation = explanation + " Circular: " + ";".join(["->".join(map(str, c)) for c in cycles])
            results.append({
                "id": t.get("id"),
                "title": t.get("title"),
                "due_date": t.get("due_date"),
                "estimated_hours": t.get("estimated_hours"),
                "importance": t.get("importance"),
                "dependencies": t.get("dependencies", []),
                "score": round(score, 4),
                "priority": priority,
                "explanation": explanation,
            })

        results.sort(key=lambda x: x["score"], reverse=True)

        return Response({
            "strategy": "Smart Balance",
            "tasks": results,
        })


class SuggestView(APIView):
    def get(self, request):
        tasks_param = request.query_params.get("tasks")
        weights_param = request.query_params.get("weights")
        if not tasks_param:
            return Response({"error": "tasks query param (JSON array) is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            tasks_data = json.loads(tasks_param)
        except Exception:
            return Response({"error": "invalid tasks JSON"}, status=status.HTTP_400_BAD_REQUEST)

        input_serializer = TaskInputSerializer(data=tasks_data, many=True)
        input_serializer.is_valid(raise_exception=True)
        tasks = input_serializer.validated_data

        weights_data = {}
        if weights_param:
            try:
                weights_data = json.loads(weights_param)
            except Exception:
                pass
        weights_serializer = WeightsSerializer(data=weights_data)
        weights_serializer.is_valid(raise_exception=True)
        weights = weights_serializer.validated_data

        for i, t in enumerate(tasks):
            if t.get("id") is None:
                t["id"] = i
            t.setdefault("dependencies", [])

        graph, _ = build_graph(tasks)
        cycles = detect_cycles(graph)

        results = []
        for t in tasks:
            score, priority, explanation = smart_balance_score(t, tasks, weights, graph)
            if cycles:
                explanation = explanation + " Circular: " + ";".join(["->".join(map(str, c)) for c in cycles])
            results.append({
                "id": t.get("id"),
                "title": t.get("title"),
                "due_date": t.get("due_date"),
                "estimated_hours": t.get("estimated_hours"),
                "importance": t.get("importance"),
                "dependencies": t.get("dependencies", []),
                "score": round(score, 4),
                "priority": priority,
                "explanation": explanation,
            })

        results.sort(key=lambda x: x["score"], reverse=True)
        top3 = results[:3]
        return Response({
            "strategy": "Smart Balance",
            "tasks": top3,
        })

