import json
import os
import time
from typing import Dict, List, Any
from jinja2 import Template

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>PhantomUX Report - {{ summary.timestamp }}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #121212; color: #e0e0e0; margin: 0; padding: 20px; }
        .container { max-width: 1000px; margin: 0 auto; }
        h1 { color: #00bcd4; border-bottom: 2px solid #333; padding-bottom: 10px; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }
        .card { background: #1e1e1e; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); text-align: center; border: 1px solid #333; }
        .card h3 { margin: 0; font-size: 0.9em; color: #888; }
        .card .value { font-size: 1.8em; font-weight: bold; margin-top: 10px; color: #fff; }
        .chart-box { background: #1e1e1e; padding: 20px; border-radius: 8px; margin-top: 20px; border: 1px solid #333; }
    </style>
</head>
<body>
    <div class="container">
        <h1>PhantomUX Performance Report</h1>
        <p>Target Meta: <strong>{{ summary.timestamp }}</strong></p>
        <div class="stats-grid">
            <div class="card"><h3>Total Requests</h3><div class="value">{{ summary.count }}</div></div>
            <div class="card"><h3>Avg Latency</h3><div class="value">{{ summary.avg_latency }} ms</div></div>
            <div class="card"><h3>P99 Latency</h3><div class="value">{{ summary.p99 }} ms</div></div>
            <div class="card"><h3>Error Rate</h3><div class="value">{{ summary.error_rate }}%</div></div>
        </div>
        <div class="chart-box"><canvas id="latencyChart"></canvas></div>
    </div>
    <script>
        const ctx = document.getElementById('latencyChart').getContext('2d');
        const labels = {{ time_series | map(attribute='timestamp') | list | tojson }}.map(ts => new Date(ts * 1000).toLocaleTimeString());
        const data = {{ time_series | map(attribute='latency') | list | tojson }};
        new Chart(ctx, { type: 'line', data: { labels, datasets: [{ label: 'Latency (ms)', data, borderColor: '#00bcd4', fill: true }] }});
    </script>
</body>
</html>
"""

def save_json_report(summary: Dict[str, Any], time_series: List[Dict[str, Any]], output_dir: str = "reports"):
    os.makedirs(output_dir, exist_ok=True)
    timestamp = int(time.time())
    filepath = os.path.join(output_dir, f"phantomux_result_{timestamp}.json")
    with open(filepath, "w") as f:
        json.dump({"summary": summary, "metadata": {"timestamp": timestamp}}, f, indent=2)
    return filepath

def save_html_report(summary: Dict[str, Any], time_series: List[Dict[str, Any]], output_dir: str = "reports"):
    os.makedirs(output_dir, exist_ok=True)
    timestamp = int(time.time())
    filepath = os.path.join(output_dir, f"phantomux_report_{timestamp}.html")
    summary['timestamp'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())
    if not time_series:
        time_series = [{"timestamp": time.time(), "latency": summary['avg_latency']}]
    html_content = Template(HTML_TEMPLATE).render(summary=summary, time_series=time_series)
    with open(filepath, "w") as f:
        f.write(html_content)
    return filepath
