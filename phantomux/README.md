# PhantomUX

**PhantomUX** is a high-performance, standalone Python load-testing tool inspired by Gatling. It uses an asynchronous engine (`asyncio` + `aiohttp`) to generate high concurrency from a single machine.

## Features

- **High Concurrency**: Pure `asyncio` architecture with `uvloop` support (on Linux).
- **Interactive CLI**: Live terminal dashboard with real-time metrics (RPS, Latency P99).
- **Web Dashboard**: Optional real-time WebSocket-based web UI.
- **Reporting**: JSON reports with granular time-series data.
- **Standalone**: No external databases or heavy dependencies required.

## Installation

Requires Python 3.8+.

```bash
git clone https://github.com/your/phantomux.git
cd phantomux
pip install -e .
```

## Usage

### Basic CLI Mode
Run a load test with live terminal stats:
```bash
phantomux https://target.com --users 50 --duration 60
```

### Interactive Mode
Guided question-driven setup:
```bash
phantomux interactive
```

### Protocol Detection
PhantomUX automatically detects whether you are testing a **REST API** or a **WebSocket** based on the URL:
- **REST API**: URLs starting with `http://` or `https://`.
- **WebSocket**: URLs starting with `ws://` or `wss://`.

### Distributed Testing (Massive Scale)
To simulate **lakhs of users (100,000+)**, use the Master-Worker architecture:

1. **Start Workers**: On auxiliary servers, run:
   ```bash
   phantomux worker --port 9000
   ```
2. **Coordinate from Master**: On your main machine, trigger the load across nodes:
   ```bash
   phantomux start https://target.com --users 100000 --nodes node1:9000,node2:9000
   ```

### Options
- `--users, -u`: Concurrent users (default: 10).
- `--duration, -d`: Duration in seconds (default: 60).
- `--rps, -r`: Global RPS limit (default: 0 = unlimited).
- `--ramp`: Staggered start duration in seconds.
- `--method, -m`: HTTP Method (GET, POST, etc.).
- `--header, -H`: Custom headers (Key:Value).
- `--body, -b`: Request body.
- `--origin`: Origin header (Critical for WS).
- `--referer`: Referer header.
- `--web, -w`: Enable live Web Dashboard on port 8000.
- `--nodes`: Comma-separated list of worker nodes.

## System Tuning for Scalability
To handle high concurrency (>1,000 users), adjust your system limits:

```bash
# Increase open file limit
ulimit -n 65535
```

## Configuration & Excel Support (CSV/XLSX)
You can load complex test configurations from JSON, CSV, or Excel (.xlsx).
Supported Columns: `url`, `users`, `duration`, `ramp`, `method`, `origin`, `referer`, `payload`, `header`.

```bash
# Load from resources
phantomux load Resources/config.xlsx
```

### Web Dashboard
Run with the `--web` flag to see live metrics:
```bash
phantomux start https://target.com --web
```
Access the dashboard at `http://localhost:8000`.

## Reporting
PhantomUX generates aggregated reports in `reports/`:
- **JSON**: Summary statistics.
- **HTML**: Interactive dashboard.
