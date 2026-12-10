"""HTTP tests for the FastAPI backend (api.py)."""
import importlib

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    db_file = tmp_path_factory.mktemp("db") / "api-test.db"
    mp = pytest.MonkeyPatch()
    mp.setenv("CAIRO_TRANSPORT_DB_PATH", str(db_file))
    import cairo_transport.database as database

    importlib.reload(database)
    import api

    importlib.reload(api)
    with TestClient(api.app) as c:
        yield c
    mp.undo()


def test_network_summary(client):
    data = client.get("/api/network/summary").json()
    assert data["total_nodes"] == 25
    assert data["existing_edges"] + data["candidate_edges"] == data["total_edges"]


def test_nodes_and_edges(client):
    nodes = client.get("/api/network/nodes").json()
    edges = client.get("/api/network/edges").json()
    assert len(nodes) == 25
    assert {"id", "name", "lat", "lon"} <= nodes[0].keys()
    assert edges


def test_shortest_path_between_districts(client):
    res = client.post("/api/algorithms/shortest-path", json={"source": "1", "target": "3", "time_of_day": "morning"})
    assert res.status_code == 200, res.text
    body = res.json()
    path = body.get("path") or body.get("route")
    assert path[0] in ("1", "Maadi") or str(path[0]).startswith("1")


@pytest.mark.parametrize("budget", [0, 50])
def test_bus_allocation_valid_budgets(client, budget):
    res = client.post("/api/algorithms/bus-allocation", json={"budget": budget})
    assert res.status_code == 200
    assert res.json()["total_buses"] <= budget


@pytest.mark.parametrize("path", ["/api/algorithms/bus-allocation", "/api/algorithms/road-maintenance"])
@pytest.mark.parametrize("budget", [-5, 10**9])
def test_budget_bounds(client, path, budget):
    # Regression: -5 crashed with IndexError; 10**9 allocated a DP table large enough to kill the process.
    assert client.post(path, json={"budget": budget}).status_code == 422


def test_unknown_time_of_day_rejected(client):
    assert client.post("/api/simulation/rush-hour", json={"time_of_day": "midnight"}).status_code == 422


def test_invalid_node_is_client_error(client):
    res = client.post("/api/algorithms/traffic-signals", json={"node_id": "zzz"})
    assert 400 <= res.status_code < 500


@pytest.mark.parametrize("body", [{"flow": -1, "capacity": 100, "distance": 1}, {"flow": 10, "capacity": 0, "distance": 1}])
def test_congestion_prediction_validation(client, body):
    assert client.post("/api/ml/predict-congestion", json=body).status_code == 422


def test_congestion_prediction(client):
    res = client.post("/api/ml/predict-congestion", json={"flow": 2500, "capacity": 3000, "distance": 5.0})
    assert res.status_code == 200, res.text


def test_mst(client):
    res = client.post("/api/algorithms/mst", json={})
    assert res.status_code == 200, res.text


def test_algorithm_race(client):
    res = client.post("/api/visualization/race", json={"algorithm_a": "dijkstra", "algorithm_b": "astar", "source": "1", "target": "3"})
    assert res.status_code == 200
    bad = client.post("/api/visualization/race", json={"algorithm_a": "bogus", "source": "1", "target": "3"})
    assert bad.status_code == 400
