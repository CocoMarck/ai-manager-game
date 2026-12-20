import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.map_validator import MapValidator
from settings import MAP_FILE


def main():
    parser = argparse.ArgumentParser(description="Valida alcanzabilidad de un mapa.")
    parser.add_argument("map_file", nargs="?", default=MAP_FILE)
    args = parser.parse_args()
    report = MapValidator(args.map_file).validate()
    for line in report["summary"]:
        print(line)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
