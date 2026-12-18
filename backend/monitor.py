"""Measurements for the local service process only."""
import time

import psutil


def resources():
    proc = psutil.Process()
    times = proc.cpu_times()
    return {"cpu_seconds": times.user + times.system,
            "rss_mib": round(proc.memory_info().rss / 1048576, 2),
            "uptime_seconds": int(time.time() - proc.create_time())}
