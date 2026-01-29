import time
import math
from dataclasses import dataclass, field
from typing import List, Dict, Optional

class MetricsCollector:
    def __init__(self, window_seconds: int = 60):
        self.window_seconds = window_seconds
        self.start_time = time.time()
        
        # Aggregated stats (Global)
        self.total_count = 0
        self.total_errors = 0
        self.total_latency = 0.0
        
        # Latency Buckets for Quantiles (Simplified HDR Histogram approach)
        self.buckets = {} 
        
        # Rolling window stats (Last X seconds)
        self.window_buckets = {} # timestamp -> {"count": 0, "errors": 0, "latency": 0.0}

    def add_sample(self, latency_ms: float, status: int, error: Optional[str] = None):
        now = int(time.time())
        
        # 1. Update Global Aggregates
        self.total_count += 1
        self.total_latency += latency_ms
        if status >= 400 or error:
            self.total_errors += 1
            
        # 2. Update Latency Buckets (for P99)
        bucket_key = int(latency_ms)
        self.buckets[bucket_key] = self.buckets.get(bucket_key, 0) + 1
        
        # 3. Update Rolling Window Buckets
        if now not in self.window_buckets:
            self.window_buckets[now] = {"count": 0, "errors": 0, "latency": 0.0}
        
        b = self.window_buckets[now]
        b["count"] += 1
        b["latency"] += latency_ms
        if status >= 400 or error:
            b["errors"] += 1
            
        if self.total_count % 100 == 0:
            self._prune_window()

    def _prune_window(self):
        cutoff = int(time.time()) - self.window_seconds
        keys_to_del = [k for k in self.window_buckets if k < cutoff]
        for k in keys_to_del:
            del self.window_buckets[k]

    def _calculate_quantile(self, q: float) -> float:
        if not self.buckets: return 0.0
        total = sum(self.buckets.values())
        target = total * q
        current = 0
        for latency in sorted(self.buckets.keys()):
            current += self.buckets[latency]
            if current >= target:
                return float(latency)
        return 0.0

    def get_snapshot(self) -> Dict:
        self._prune_window()
        w_count = sum(b["count"] for b in self.window_buckets.values())
        w_errors = sum(b["errors"] for b in self.window_buckets.values())
        w_latency = sum(b["latency"] for b in self.window_buckets.values())
            
        elapsed = min(time.time() - self.start_time, self.window_seconds)
        rps = w_count / elapsed if elapsed > 0 else 0.0
        avg = (w_latency / w_count) if w_count > 0 else 0.0
        err_rate = (w_errors / w_count * 100) if w_count > 0 else 0.0

        return {
            "rps": round(rps, 2),
            "avg_latency": round(avg, 2),
            "p50": self._calculate_quantile(0.5),
            "p90": self._calculate_quantile(0.9),
            "p99": self._calculate_quantile(0.99),
            "error_rate": round(err_rate, 2),
            "count": self.total_count
        }
