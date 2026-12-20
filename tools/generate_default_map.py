import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.map_validator import MapValidator
from settings import MAP_FILE

HEIGHT = 50
WIDTH = 50


def build_debug_map():
    grid = [["." for _ in range(WIDTH)] for _ in range(HEIGHT)]
    for row in range(HEIGHT):
        grid[row][0] = "s"
        grid[row][WIDTH - 1] = "s"
    for col in range(WIDTH):
        grid[0][col] = "s"
        grid[HEIGHT - 1][col] = "s"

    def add_platform(row, start, end):
        if row <= 0 or row >= HEIGHT - 1:
            return
        for col in range(max(1, start), min(WIDTH - 1, end + 1)):
            grid[row][col] = "s"

    # Staircase of platforms connecting bottom (p) to top (v)
    platform_rows = [45, 41, 37, 33, 29, 25, 21, 17, 13, 9, 5]
    spans = [
        (8, 42),   # row 45
        (15, 45),  # row 41
        (5, 35),   # row 37
        (12, 42),  # row 33
        (8, 38),   # row 29
        (15, 45),  # row 25
        (5, 35),   # row 21
        (12, 42),  # row 17
        (8, 38),   # row 13
        (15, 45),  # row 9
        (10, 40),  # row 5
    ]

    for row, (start, end) in zip(platform_rows, spans):
        add_platform(row, start, end)

    # Place player at bottom
    grid[44][25] = "p"
    # Place victory at top center
    grid[4][25] = "v"

    # Place items and enemies alternately on platforms
    items_count = 0
    enemies_count = 0
    target_items = 16
    target_enemies = 15

    for idx, (row, (start, end)) in enumerate(zip(platform_rows, spans)):
        if row in (45, 5):
            continue
        mid = (start + end) // 2
        if items_count < target_items and idx % 2 == 0:
            grid[row - 1][mid - 4] = "i"
            items_count += 1
        if items_count < target_items and idx % 2 == 1:
            grid[row - 1][mid + 4] = "i"
            items_count += 1
        if enemies_count < target_enemies and idx % 3 == 0:
            grid[row - 1][mid] = "e"
            enemies_count += 1

    # Fill remaining items/enemies if needed
    for row, (start, end) in zip(platform_rows, spans):
        if row in (45, 5):
            continue
        for c in range(start + 2, end - 2, 6):
            if items_count < target_items and grid[row - 1][c] == ".":
                grid[row - 1][c] = "i"
                items_count += 1
            elif enemies_count < target_enemies and grid[row - 1][c] == ".":
                grid[row - 1][c] = "e"
                enemies_count += 1

    return grid


def main():
    parser = argparse.ArgumentParser(description="Genera mapa debug seguro y valido.")
    parser.add_argument("output", nargs="?", default=MAP_FILE)
    args = parser.parse_args()

    output = Path(args.output)
    backup = output.with_name("default_predebug.map")
    if output.exists() and not backup.exists():
        backup.write_text(output.read_text(encoding="utf-8"), encoding="utf-8")

    grid = build_debug_map()
    output.write_text(
        "\n".join("".join(row) for row in grid) + "\n",
        encoding="utf-8",
    )

    report = MapValidator(output).validate()
    for line in report["summary"]:
        print(line)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
