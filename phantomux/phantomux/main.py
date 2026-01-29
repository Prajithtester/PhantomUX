import typer
import asyncio
import time
import os
from typing import Optional, List
from rich.console import Console
from rich.live import Live
from rich.table import Table
from rich.layout import Layout
import questionary

from phantomux.core.engine import LoadEngine
from phantomux.utils.banner import p_banner, print_banner
from phantomux.utils.reporting import save_json_report, save_html_report

app = typer.Typer(add_completion=False)
console = Console()

def create_dashboard_table(stats: dict, target: str, users: int, duration: int, start_time: float) -> Table:
    elapsed = int(time.time() - start_time)
    remaining = max(0, duration - elapsed)
    
    table = Table(title="Live Metrics", border_style="cyan")
    table.add_column("Property", style="bold")
    table.add_column("Value")
    
    table.add_row("Target", target)
    table.add_row("Users", str(users))
    table.add_row("RPS", str(stats["rps"]))
    table.add_row("Avg Latency", f"{stats['avg_latency']} ms")
    table.add_row("P99 Latency", f"{stats['p99']} ms")
    table.add_row("Error Rate", f"{stats['error_rate']}%")
    table.add_row("Requests", str(stats["count"]))
    table.add_row("Time", f"{elapsed}s / {duration}s (Remaining: {remaining}s)")
    
    return table

async def broadcast_loop(engine, manager):
    while engine.running:
        stats = engine.metrics.get_snapshot()
        await manager.broadcast(stats)
        await asyncio.sleep(1)

def run_load_test(
    url: str,
    users: int,
    duration: int,
    rps: float = 0,
    ramp: int = 0,
    method: str = "GET",
    headers: Optional[dict] = None,
    body: Optional[str] = None,
    web: bool = False
):
    header_dict = headers or {}
    
    if web:
        import uvicorn
        from phantomux.api.dashboard import app as fast_app, get_manager
        print("Web Dashboard enabled at http://localhost:8000")
        config = uvicorn.Config(fast_app, host="0.0.0.0", port=8000, log_level="error")
        server = uvicorn.Server(config)
        
        async def main_with_web():
            manager = get_manager()
            engine = LoadEngine(url, users, duration, rps, ramp, method, header_dict, body)
            server_task = asyncio.create_task(server.serve())
            engine_task = asyncio.create_task(engine.start())
            broadcast_task = asyncio.create_task(broadcast_loop(engine, manager))
            await engine_task
            engine.running = False
            server.should_exit = True
            await server_task
            console.print("[bold green]Test Finished![/bold green]")
            stats = engine.metrics.get_snapshot()
            save_json_report(stats, [])
            save_html_report(stats, [])

        asyncio.run(main_with_web())
    else:
        async def run_cli_direct():
             engine = LoadEngine(url, users, duration, rps, ramp, method, header_dict, body)
             task = asyncio.create_task(engine.start())
             start_time = time.time()
             with Live(refresh_per_second=4, console=console) as live:
                while not task.done():
                    stats = engine.metrics.get_snapshot()
                    layout = Layout()
                    layout.split_column(Layout(p_banner(), size=10), Layout(create_dashboard_table(stats, url, users, duration, start_time)))
                    live.update(layout)
                    await asyncio.sleep(0.5)
             await task
             console.print("[bold green]Test Finished![/bold green]")
             stats = engine.metrics.get_snapshot()
             save_json_report(stats, [])
             save_html_report(stats, [])
        asyncio.run(run_cli_direct())

@app.command()
def start(
    url: str = typer.Argument(..., help="Target URL"),
    users: int = typer.Option(10, "--users", "-u"),
    duration: int = typer.Option(60, "--duration", "-d"),
    rps: float = typer.Option(0, "--rps", "-r"),
    ramp: int = typer.Option(0, "--ramp"),
    method: str = typer.Option("GET", "--method", "-m"),
    header: Optional[list[str]] = typer.Option(None, "--header", "-H"),
    body: str = typer.Option(None, "--body", "-b"),
    origin: str = typer.Option(None, "--origin"),
    referer: str = typer.Option(None, "--referer"),
    web: bool = typer.Option(False, "--web", "-w"),
    nodes: Optional[str] = typer.Option(None, "--nodes"),
):
    header_dict = {}
    if header:
        for h in header:
            if ":" in h:
                k, v = h.split(":", 1)
                header_dict[k.strip()] = v.strip()
    if origin: header_dict["Origin"] = origin
    if referer: header_dict["Referer"] = referer

    if nodes:
        import httpx
        node_list = [n.strip() for n in nodes.split(",")]
        users_per_node = users // len(node_list)
        console.print(f"[bold cyan]Distributed Mode:[/] {len(node_list)} nodes.")
        async def trigger_nodes():
            async with httpx.AsyncClient() as client:
                tasks = []
                for node in node_list:
                    p = {"url": url, "users": users_per_node, "duration": duration, "rps": rps/len(node_list) if rps>0 else 0, "ramp": ramp, "method": method, "body": body, "headers": header_dict}
                    tasks.append(client.post(f"http://{node}/run", json=p))
                await asyncio.gather(*tasks, return_exceptions=True)
        asyncio.run(trigger_nodes())
        return

    run_load_test(url, users, duration, rps, ramp, method, header_dict, body, web)

@app.command()
def worker(port: int = typer.Option(9000)):
    from fastapi import FastAPI, BackgroundTasks
    import uvicorn
    w_app = FastAPI()
    @w_app.post("/run")
    async def run_test(p: dict, bt: BackgroundTasks):
        bt.add_task(run_load_test, **p)
        return {"status": "started"}
    console.print(f"[bold green]Worker Active on port {port}[/]")
    uvicorn.run(w_app, host="0.0.0.0", port=port, log_level="error")

@app.command()
def load(file: str = typer.Argument(...)):
    import json, csv
    scenarios = []
    if file.endswith(".json"):
        with open(file) as f:
            d = json.load(f)
            scenarios = [d] if isinstance(d, dict) else d
    elif file.endswith(".csv"):
        with open(file) as f:
            scenarios = list(csv.DictReader(f))
    elif file.endswith(".xlsx"):
        from openpyxl import load_workbook
        ws = load_workbook(file, data_only=True).active
        h = [c.value for c in ws[1]]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if any(r): scenarios.append(dict(zip(h, r)))
    
    for p in scenarios:
        # Mini conversion for load
        u = p.get("url")
        if not u: continue
        h_in = p.get("header") or p.get("headers")
        if isinstance(h_in, str): h_in = [i.strip() for i in h_in.split(",") if ":" in i]
        start(url=u, users=int(p.get("users", 10)), duration=int(p.get("duration", 60)), rps=float(p.get("rps", 0)), ramp=int(p.get("ramp", 0)), method=p.get("method", "GET"), header=h_in, body=p.get("payload") or p.get("body"), origin=p.get("origin"), referer=p.get("referer"), web=p.get("web", False))

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    if ctx.invoked_subcommand is None:
        interactive()

def interactive():
    print_banner()
    url = questionary.text("Target URL:", default="https://example.com").ask()
    users = int(questionary.text("Users:", default="10").ask())
    duration = int(questionary.text("Duration (s):", default="60").ask())
    start(url=url, users=users, duration=duration)

if __name__ == "__main__":
    app()
