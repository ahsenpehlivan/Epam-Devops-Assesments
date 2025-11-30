"""
Make snapshot

{"Tasks": {"total": 440, "running": 1, "sleeping": 354, "stopped": 1, "zombie": 0},
"%CPU": {"user": 14.4, "system": 2.2, "idle": 82.7},
"KiB Mem": {"total": 16280636, "free": 335140, "used": 11621308},
"KiB Swap": {"total": 16280636, "free": 335140, "used": 11621308},
"Timestamp": 1624400255}
"""
import argparse
import json
import os
import time

import psutil


class SystemSnapshot:
    """Collect and dump system state snapshots."""

    def __init__(self, interval, filename, quantity):
        self.interval = interval
        self.filename = filename
        self.quantity = quantity

    def clean_output_file(self):
        """Truncate output file content at start of the script."""
        with open(self.filename, "w", encoding="utf-8") as file:
            file.write("")

    def create_snapshot(self):
        """Create a single snapshot of the current system state."""
        tasks = self._get_tasks_info()
        cpu = self._get_cpu_info()
        mem = self._get_mem_info()
        swap = self._get_swap_info()
        timestamp = int(time.time())
        snapshot = {
            "Tasks": tasks,
            "%CPU": cpu,
            "KiB Mem": mem,
            "KiB Swap": swap,
            "Timestamp": timestamp,
        }
        return snapshot

    def _get_tasks_info(self):
        """Return info about processes grouped by state."""
        running = 0
        sleeping = 0
        stopped = 0
        zombie = 0
        total = 0

        for proc in psutil.process_iter(["status"]):
            total += 1
            status = proc.info.get("status")
            if status == psutil.STATUS_RUNNING:
                running += 1
            elif status in (psutil.STATUS_SLEEPING, psutil.STATUS_DISK_SLEEP):
                sleeping += 1
            elif status == psutil.STATUS_STOPPED:
                stopped += 1
            elif status == psutil.STATUS_ZOMBIE:
                zombie += 1

        return {
            "total": total,
            "running": running,
            "sleeping": sleeping,
            "stopped": stopped,
            "zombie": zombie,
        }

    def _get_cpu_info(self):
        """Return CPU usage in percents."""
        times = psutil.cpu_times_percent(interval=None)
        return {
            "user": round(times.user, 1),
            "system": round(times.system, 1),
            "idle": round(times.idle, 1),
        }

    def _get_mem_info(self):
        """Return memory usage in KiB."""
        mem = psutil.virtual_memory()
        return {
            "total": int(mem.total / 1024),
            "free": int(mem.free / 1024),
            "used": int(mem.used / 1024),
        }

    def _get_swap_info(self):
        """Return swap usage in KiB."""
        swap = psutil.swap_memory()
        return {
            "total": int(swap.total / 1024),
            "free": int(swap.free / 1024),
            "used": int(swap.used / 1024),
        }

    def run(self):
        """Run main loop: collect and write snapshots."""
        self.clean_output_file()
        clear_cmd = "cls" if os.name == "nt" else "clear"

        for index in range(self.quantity):
            snapshot = self.create_snapshot()

            # console output
            os.system(clear_cmd)
            print(snapshot, end="\r")

            # file output
            with open(self.filename, "a", encoding="utf-8") as file:
                json.dump(snapshot, file)
                file.write("\n")

            if index != self.quantity - 1:
                time.sleep(self.interval)


def main():
    """Snapshot tool entry point."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-i",
        help="Interval between snapshots in seconds",
        type=int,
        default=30,
    )
    parser.add_argument(
        "-f",
        help="Output file name",
        default="snapshot.json",
    )
    parser.add_argument(
        "-n",
        help="Quantity of snapshots to output",
        type=int,
        default=20,
    )
    args = parser.parse_args()

    monitor = SystemSnapshot(args.i, args.f, args.n)
    monitor.run()


if __name__ == "__main__":
    main()
