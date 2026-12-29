"""Check all scored camera poses against two rigid-motion models (no dependencies)."""
from pathlib import Path
from math import cos, sin, radians, dist
import csv
import json


def apply(matrix, vector):
    return [sum(a*b for a, b in zip(row, vector)) for row in matrix]


def compose(left, right):
    return [list(row) for row in zip(*(apply(left, col) for col in zip(*right)))]


def pose(native, family, angle):
    p, R = native["p"], native["R"]
    c, s = cos(radians(angle)), sin(radians(angle))
    if family == "yaw":
        # Local axis. The optical center does not move.
        return p, compose(R, [[c, 0, s], [0, 1, 0], [-s, 0, c]])
    if family != "orbit":
        raise ValueError(family)
    # Intersect the optical ray (local -Z) with the plane x=0.
    z = [row[2] for row in R]
    offset = [p[0] * x / z[0] for x in z]
    pivot = [x - y for x, y in zip(p, offset)]
    rot = [[c, -s, 0], [s, c, 0], [0, 0, 1]]
    center = [x + y for x, y in zip(pivot, apply(rot, offset))]
    return center, compose(rot, R)


def verify():
    data = Path(__file__).resolve().parent / "data"
    poses = json.loads((data / "poses.json").read_text())
    with (data / "round2.csv").open() as stream:
        expected = {r["family"]+"_"+r["angle"] for r in csv.DictReader(stream)}
    if set(poses) != expected:
        raise ValueError("Pose table and episode conditions differ")
    for key, recorded in poses.items():
        f, a = key.split("_")
        p, R = pose(poses["yaw_0"], f, int(a))
        position_error = dist(p, recorded["p"])
        rotation_error = max(dist(u, v) for u, v in zip(R, recorded["R"]))
        if not (position_error < 1e-8 and rotation_error < 1e-8):
            raise ValueError(f"{key}: {position_error=}, {rotation_error=}")
    return len(poses)


if __name__ == "__main__":
    print(f"Verified {verify()} camera poses against the recorded pose table.")
