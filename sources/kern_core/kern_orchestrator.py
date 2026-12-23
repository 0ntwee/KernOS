#!/usr/bin/env python3
import json
import math
import os
import sqlite3
from pathlib import Path

import requests
from flask import Flask, jsonify, render_template_string, request


app = Flask(__name__)

MAP_SERVICE = os.getenv(
    "KERN_MAP_SERVICE",
    "http://127.0.0.1:5002"
).rstrip("/")

MISSION_DB = os.getenv(
    "KERN_MISSIONS_DB",
    "/var/lib/kern/missions.db"
)

MAP_TIMEOUT = float(os.getenv("KERN_MAP_TIMEOUT", "10"))
MAX_MISSION_POINTS = 10


class MapServiceError(Exception):
    def __init__(self, message, status_code=503):
        super().__init__(message)
        self.status_code = status_code


# ============================================================
# DATABASE
# ============================================================

def db_connect():
    if MISSION_DB == ":memory:":
        return sqlite3.connect(MISSION_DB)

    path = Path(MISSION_DB).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(path), timeout=5)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = db_connect()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS missions (
                points TEXT,
                route TEXT,
                cost REAL,
                constraints TEXT,
                timestamp DATETIME
            )
        """)
        conn.commit()
    finally:
        conn.close()


def save_mission(points, route, cost, constraints):
    conn = db_connect()
    try:
        conn.execute(
            """
            INSERT INTO missions
                (points, route, cost, constraints, timestamp)
            VALUES (?, ?, ?, ?, datetime('now'))
            """,
            (
                json.dumps(points, ensure_ascii=False),
                json.dumps(route, ensure_ascii=False),
                float(cost),
                json.dumps(constraints, ensure_ascii=False)
            )
        )
        conn.commit()
    finally:
        conn.close()


@app.route("/missions/history", methods=["GET"])
def mission_history():
    conn = db_connect()
    try:
        rows = conn.execute(
            """
            SELECT points, route, cost, constraints, timestamp
            FROM missions
            ORDER BY timestamp DESC
            LIMIT 10
            """
        ).fetchall()

        return jsonify({
            "missions": [dict(row) for row in rows]
        })
    finally:
        conn.close()


# ============================================================
# MAP SERVICE
# ============================================================

def map_request(endpoint, payload):
    try:
        response = requests.post(
            f"{MAP_SERVICE}{endpoint}",
            json=payload,
            timeout=MAP_TIMEOUT
        )
    except requests.RequestException as exc:
        app.logger.warning("Map service unavailable: %s", exc)
        raise MapServiceError(
            "Сервис карт недоступен",
            503
        ) from exc

    try:
        result = response.json()
    except ValueError as exc:
        raise MapServiceError(
            "Сервис карт вернул некорректный JSON",
            502
        ) from exc

    if response.status_code >= 500:
        raise MapServiceError(
            f"Внутренняя ошибка сервиса карт: HTTP {response.status_code}",
            502
        )

    return response.status_code, result


def proxy_map(endpoint):
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "Ожидается JSON-объект"}), 400

    try:
        status, result = map_request(endpoint, payload)
    except MapServiceError as exc:
        return jsonify({"error": str(exc)}), exc.status_code

    if status != 200:
        return jsonify({
            "error": "Сервис карт отклонил запрос",
            "details": result
        }), status

    return jsonify(result), 200


@app.route("/api/plan", methods=["POST"])
def proxy_plan():
    return proxy_map("/plan")


@app.route("/api/visualize", methods=["POST"])
def proxy_visualize():
    return proxy_map("/visualize")


# ============================================================
# VALIDATION
# ============================================================

def normalize_point(value, name):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(f"{name}: ожидаются две координаты")

    if any(isinstance(v, bool) for v in value):
        raise ValueError(f"{name}: некорректные координаты")

    try:
        x, y = float(value[0]), float(value[1])
    except (TypeError, ValueError):
        raise ValueError(f"{name}: координаты должны быть числами")

    if not math.isfinite(x) or not math.isfinite(y):
        raise ValueError(f"{name}: координаты должны быть конечными")

    return (x, y)


def normalize_dimension(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name}: некорректное значение")

    try:
        result = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name}: ожидается целое число")

    if result < 1 or result > 512:
        raise ValueError(f"{name}: допустимый диапазон 1–512")

    return result


# ============================================================
# MISSION PLANNER
# ============================================================

def get_segment_cost(start, goal, width, height, seed):
    status, result = map_request("/plan", {
        "start": list(start),
        "goal": list(goal),
        "width": width,
        "height": height,
        "seed": seed
    })

    if status != 200 or not isinstance(result, dict):
        return None

    cost = result.get("cost")

    if isinstance(cost, bool) or not isinstance(cost, (int, float)):
        return None

    cost = float(cost)

    if not math.isfinite(cost) or cost < 0:
        return None

    return cost


def plan_mission(
    points,
    home=(0, 0),
    width=25,
    height=25,
    seed=None,
    constraints=None
):
    count = len(points)

    if count == 0:
        raise ValueError("Не указаны точки миссии")

    if count > MAX_MISSION_POINTS:
        raise ValueError(
            f"Максимум точек на одну миссию: {MAX_MISSION_POINTS}"
        )

    nodes = [home] + list(points)

    # Стоимость каждого направленного участка вычисляется один раз.
    edge_cost = [
        [None] * (count + 1)
        for _ in range(count + 1)
    ]

    for i in range(count + 1):
        for j in range(count + 1):
            if i == j:
                continue

            if nodes[i] == nodes[j]:
                edge_cost[i][j] = 0.0
                continue

            edge_cost[i][j] = get_segment_cost(
                nodes[i],
                nodes[j],
                width,
                height,
                seed
            )

    # Динамическое программирование для задачи маршрута.
    full_mask = (1 << count) - 1

    dp = {}
    parent = {}

    for j in range(count):
        cost = edge_cost[0][j + 1]

        if cost is not None:
            state = (1 << j, j)
            dp[state] = cost
            parent[state] = None

    for mask in range(1, full_mask + 1):
        for last in range(count):
            state = (mask, last)
            current_cost = dp.get(state)

            if current_cost is None:
                continue

            for nxt in range(count):
                bit = 1 << nxt

                if mask & bit:
                    continue

                segment_cost = edge_cost[last + 1][nxt + 1]

                if segment_cost is None:
                    continue

                new_state = (mask | bit, nxt)
                candidate = current_cost + segment_cost

                if candidate < dp.get(new_state, float("inf")):
                    dp[new_state] = candidate
                    parent[new_state] = state

    # Выбираем лучший полный маршрут с возвращением домой.
    best_cost = float("inf")
    best_state = None

    for last in range(count):
        state = (full_mask, last)
        current_cost = dp.get(state)
        return_cost = edge_cost[last + 1][0]

        if current_cost is None or return_cost is None:
            continue

        total = current_cost + return_cost

        if total < best_cost:
            best_cost = total
            best_state = state

    if best_state is None:
        return {"error": "no route"}

    # Восстанавливаем порядок точек.
    order = []
    state = best_state

    while state is not None:
        mask, last = state
        order.append(last)
        state = parent[state]

    order.reverse()

    route = [list(points[i]) for i in order]

    save_mission(
        points,
        route,
        best_cost,
        constraints or {}
    )

    return {
        "route": route,
        "estimated_cost": round(best_cost, 2),
        "seed": seed
    }


@app.route("/task/run", methods=["POST"])
def run_mission():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Ожидается JSON-объект"}), 400

    try:
        raw_points = data.get("points")

        if not isinstance(raw_points, list):
            raise ValueError("points должен быть списком")

        points = [
            normalize_point(point, f"points[{i}]")
            for i, point in enumerate(raw_points)
        ]

        home = normalize_point(
            data.get("home", [0, 0]),
            "home"
        )

        width = normalize_dimension(
            data.get("width", 25),
            "width"
        )

        height = normalize_dimension(
            data.get("height", 25),
            "height"
        )

        seed = data.get("seed")

        if seed is not None:
            if isinstance(seed, bool):
                raise ValueError("seed должен быть целым числом")
            seed = int(seed)

        constraints = data.get("constraints", {})

        if not isinstance(constraints, dict):
            raise ValueError("constraints должен быть объектом")

        result = plan_mission(
            points=points,
            home=home,
            width=width,
            height=height,
            seed=seed,
            constraints=constraints
        )

    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except MapServiceError as exc:
        return jsonify({"error": str(exc)}), exc.status_code

    if "error" in result:
        return jsonify(result), 422

    return jsonify(result), 200


# ============================================================
# UI
# ============================================================

@app.route("/", methods=["GET"])
def ui():
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Керн: Личный ЦУП</title>
    <style>
        body {
            font-family: monospace;
            background: #000;
            color: #0f0;
            padding: 1em;
            margin: 0;
        }
        pre {
            background: #001100;
            padding: 1em;
            overflow: auto;
            white-space: pre-wrap;
        }
        button {
            margin: 5px;
            padding: 8px;
            background: #0f0;
            color: #000;
            border: 0;
            cursor: pointer;
        }
    </style>
</head>
<body>
<h2>Керн: Личный ЦУП</h2>

<button onclick="runMission()">Запустить миссию</button>
<button onclick="showMap()">Показать карту</button>
<button onclick="showHistory()">История миссий</button>

<pre id="out">Готов к работе.</pre>

<script>
const out = document.getElementById("out");

async function postJson(url, payload) {
    const response = await fetch(url, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload)
    });

    const data = await response.json().catch(() => ({
        error: "Сервер вернул некорректный ответ"
    }));

    if (!response.ok) {
        throw new Error(data.error || `HTTP ${response.status}`);
    }

    return data;
}

async function runMission() {
    out.textContent = "Планирование миссии...";

    try {
        const seed = Date.now() % 10000;

        const result = await postJson("/task/run", {
            points: [[2,2], [5,3], [8,1]],
            home: [0,0],
            width: 25,
            height: 25,
            seed: seed
        });

        const route = [ [0,0], ...result.route, [0,0] ];

        out.textContent =
            "Маршрут: " +
            route.map(p => `[${p[0]},${p[1]}]`).join(" → ") +
            "\\nСтоимость: " + result.estimated_cost +
            "\\nSeed: " + result.seed;

    } catch (error) {
        out.textContent = "Ошибка: " + error.message;
    }
}

async function showMap() {
    out.textContent = "Построение карты...";

    try {
        const plan = await postJson("/api/plan", {
            start: [2,2],
            goal: [22,22],
            width: 25,
            height: 25,
            seed: 42
        });

        const visual = await postJson("/api/visualize", {
            grid: plan.grid,
            path: plan.path
        });

        out.textContent = visual.ascii_map || JSON.stringify(visual, null, 2);

    } catch (error) {
        out.textContent = "Ошибка: " + error.message;
    }
}

async function showHistory() {
    out.textContent = "Загрузка истории...";

    try {
        const response = await fetch("/missions/history");

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const history = await response.json();

        if (!history.missions.length) {
            out.textContent = "История миссий пуста.";
            return;
        }

        out.textContent = history.missions.map(m => {
            return `${m.route} | ${m.cost} | ${m.timestamp}`;
        }).join("\\n");

    } catch (error) {
        out.textContent = "Ошибка: " + error.message;
    }
}
</script>
</body>
</html>
""")


if __name__ == "__main__":
    init_db()

    print("KERN Core orchestrator starting")
    print(f"MAP_SERVICE = {MAP_SERVICE}")
    print(f"Database = {MISSION_DB}")
    print("UI = http://127.0.0.1:8080")

    app.run(
        host="127.0.0.1",
        port=8080,
        debug=False,
        threaded=True
    )
