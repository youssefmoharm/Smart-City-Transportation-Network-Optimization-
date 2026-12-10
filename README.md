# Smart City Transportation Network Optimization Project

[![CI](https://github.com/youssefmoharm/Smart-City-Transportation-Network-Optimization-/actions/workflows/ci.yml/badge.svg)](https://github.com/youssefmoharm/Smart-City-Transportation-Network-Optimization-/actions/workflows/ci.yml)

**Live demo (full app with React frontend):** [cairo-transport.vercel.app](https://cairo-transport.vercel.app/) · **Team repository:** [veronica4111/Cairo-Transport](https://github.com/veronica4111/Cairo-Transport)

This repository holds the Python core (algorithms, SQLite data layer, simulations, CLI and FastAPI backend). The React visualizer lives in the team repository linked above.

This project implements a complete transportation optimization system for Greater Cairo using graph algorithms, dynamic programming, greedy methods, simulation, and visualization. The system models districts and facilities as nodes, roads as weighted edges, and traffic demand as time-dependent congestion data.

## Features

- Modified Kruskal MST for infrastructure network design with mandatory critical-node inclusion
- Dijkstra and time-aware Dijkstra for congestion-aware route planning
- A* emergency routing with signal-preemption weight reduction
- Dynamic programming for bus allocation, road maintenance planning, and memoized route reuse
- Greedy traffic signal optimization and emergency preemption analysis
- Scenario simulations for rush hour, emergencies, closures, and new road analysis
- Matplotlib and NetworkX visualizations saved to `output/`
- Interactive CLI menu for demos

## Project Structure

```text
Smart-City-Transportation-Network-Optimization-/
├── api.py               # FastAPI backend
├── tests/               # pytest suite (algorithms, data, database, scenarios, API)
├── main.py
├── requirements.txt
├── README.md
├── output/
└── cairo_transport/
    ├── __init__.py
    ├── data.py
    ├── database.py
    ├── graph.py
    ├── main.py
    ├── simulation.py
    ├── visualization.py
    └── algorithms/
        ├── __init__.py
        ├── mst.py
        ├── shortest_path.py
        ├── astar.py
        ├── dp_transit.py
        └── greedy_signals.py
```

## How to Run

The project has two parts:

- FastAPI backend: runs the algorithms and database API
- React/Vite frontend: runs the web interface

Open a terminal in the project folder.

### 1. Run the backend

If you are using Python directly, install the backend dependencies first:

```bash
pip install -r requirements.txt
```

Then start the backend:

```bash
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

If `python` is not available but `uv` is installed, you can run:

```bash
$env:UV_CACHE_DIR=".uv-cache-run"
uv run --with fastapi --with uvicorn --with pydantic --with scikit-learn --with matplotlib --with networkx --with tabulate uvicorn api:app --host 127.0.0.1 --port 8000
```

On Windows, this project also includes a helper script:

```bash
powershell -ExecutionPolicy Bypass -File .\run_backend.ps1
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Example API check:

```text
http://127.0.0.1:8000/api/network/summary
```

### 2. Run the frontend

Open a second terminal:

```bash
git clone https://github.com/veronica4111/Cairo-Transport && cd Cairo-Transport/frontend
npm install
npm run dev -- --host 127.0.0.1
```

The frontend will be available at:

```text
http://127.0.0.1:5173
```

The frontend automatically sends API requests to the backend through the Vite proxy.

### Optional: Run the CLI version

You can also run the command-line demo:

```bash
python main.py
```

## Database Integration

This project includes a SQLite-backed transport database in `cairo_transport/database.py`.
- `TransportDB` creates or opens `cairo_transport/cairo_transport.db`
- `seed_from_data_module()` populates the database from the existing `data.py` datasets
- `build_graph()` builds the same `TransportGraph` structure from the database
- `get_bus_routes()` and transport demand are also sourced from SQLite for bus allocation and scenario simulations
- The CLI automatically seeds the database if needed and loads the graph from SQLite

## Algorithms Implemented

### Modified Kruskal MST

- Uses Union-Find with path compression and union by rank
- Sorts existing roads by `distance / condition`
- Pre-includes best existing connections for `F9`, `F10`, and node `13`
- Suggests top three candidate roads by `capacity / construction_cost`
- Complexity: `O(E log E) + O(E alpha(V))`

### Dijkstra and Time-Aware Routing

- Uses congestion-aware edge weight: `distance * (1 + traffic[time] / capacity)`
- Compares all four time slots
- Supports alternate path discovery under road closures
- Complexity: `O((V + E) log V)`

### A* Emergency Routing

- Routes to the nearest facility of a requested type
- Heuristic uses Euclidean distance on node coordinates
- Emergency preemption halves effective road weight
- Complexity: `O(E log V)` average case

### Dynamic Programming

- Bus allocation uses 0/1 knapsack over route choices
- Road maintenance uses integer-budget DP over poor-condition roads
- Memoized planner caches repeated shortest-path queries
- Complexity: `O(n * W)` for the knapsack-style modules

### Greedy Signal Optimization

- Ranks incoming roads by flow-to-capacity ratio
- Assigns green time proportionally by rank
- Flags roads above 90% utilization
- Complexity: `O(degree(v) log degree(v))`

## Design Notes

- The graph stores both existing and candidate roads, but routing uses existing roads by default.
- Facility nodes with no resident population use a fixed plot size.
- `F9` and `F10` are represented for emergency and infrastructure analysis even though the provided road list leaves them isolated from the main road network.
- The maintenance requirement mixed fractional knapsack wording with DP, so the implementation uses integer-budget DP to preserve the course focus on dynamic programming.

## Testing

Run the comprehensive test suite:

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

GitHub Actions runs the suite (43 tests) on every push and pull request. API tests check request validation: budgets must be between 0 and 10,000 (the dynamic-programming tables are O(n × budget), so unbounded budgets could exhaust memory), `time_of_day` must be one of `morning`, `afternoon`, `evening`, `night`, and congestion inputs must be positive.

The test suite includes:
- Algorithm correctness tests (Dijkstra, A*, MST, DP, Greedy)
- Graph structure validation
- Database integrity checks
- Scenario simulations
- Data validation tests

## Documentation

See the complete technical report in `docs/technical_report.md` for:
- System architecture and design decisions
- Algorithm implementations with complexity analysis
- Data analysis and traffic patterns
- Results and evaluation
- References and citations

## Suggested Demo Flow

1. Show the network summary
2. Run shortest path from `7` to `3`
3. Run emergency routing from `1`
4. Run the modified MST and display the overlay
5. Run bus allocation with budget `80`
6. Run road maintenance with budget `350`
7. Optimize signals at node `3`
8. Run rush hour and road closure scenarios
9. Test airport access routing from any node

