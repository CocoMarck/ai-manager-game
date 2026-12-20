import math
import tomllib
from dataclasses import dataclass
from pathlib import Path

from core.physics.person_physics_stats import PersonPhysicsStats
from core.physics.physics import Physics
from helpers.fighter_config import FighterConfig


@dataclass(frozen=True)
class Platform:
    row: int
    start: int
    end: int

    @property
    def key(self):
        return (self.row, self.start, self.end)


class MapValidator:
    """Valida que el mapa sea alcanzable con la fisica configurada."""

    MARKERS = ("p", "e", "i", "v")

    def __init__(self, map_file, stats=None):
        self.map_file = Path(map_file)
        self.lines = self.map_file.read_text(encoding="utf-8").splitlines()
        self.lines = [line.rstrip("\r") for line in self.lines]
        self.height = len(self.lines)
        self.width = max((len(line) for line in self.lines), default=0)
        self.solid_cells = {
            (row, col)
            for row, line in enumerate(self.lines)
            for col, char in enumerate(line)
            if char == "s"
        }
        self.markers = {
            marker: [
                (row, col)
                for row, line in enumerate(self.lines)
                for col, char in enumerate(line)
                if char == marker
            ]
            for marker in self.MARKERS
        }
        self.stats = stats if stats is not None else self._load_stats()
        self.reach = Physics.calculate_jump_reach(self.stats)
        self.body_width_tiles = self.stats.width / self.stats.tile_size
        self.body_height_tiles = self.stats.height / self.stats.tile_size
        self.headroom_tiles = math.ceil(self.body_height_tiles) + 1
        self.platforms = self._build_platforms()
        self._edge_cache = {}
        self.ceiling_conflicts = 0

    def _load_stats(self):
        config_path = self.map_file.parent / "player.toml"
        if config_path.exists():
            return FighterConfig.from_toml(config_path).to_person_physics_stats()
        return PersonPhysicsStats()

    def _char_at(self, row, col):
        if row < 0 or row >= self.height or col < 0 or col >= self.width:
            return "."
        line = self.lines[row]
        if col >= len(line):
            return "."
        return line[col]

    def _build_platforms(self):
        platforms = []
        for row in range(self.height):
            col = 0
            while col < self.width:
                exposed = (row, col) in self.solid_cells and self._char_at(row - 1, col) != "s"
                if not exposed:
                    col += 1
                    continue
                start = col
                while (
                    col + 1 < self.width
                    and (row, col + 1) in self.solid_cells
                    and self._char_at(row - 1, col + 1) != "s"
                ):
                    col += 1
                platforms.append(Platform(row, start, col))
                col += 1
        return platforms

    def _platform_at(self, row, col):
        candidates = [
            platform
            for platform in self.platforms
            if platform.start <= col <= platform.end and platform.row >= row
        ]
        if not candidates:
            return None
        return min(candidates, key=lambda platform: platform.row - row)

    def _platform_for_marker(self, marker):
        coords = self.markers.get(marker, [])
        if not coords:
            return None
        return self._platform_at(*coords[0])

    @staticmethod
    def _gap_between(source, target):
        if target.start > source.end:
            return target.start - source.end - 1
        if source.start > target.end:
            return source.start - target.end - 1
        return 0

    def _fall_reach(self, drop_tiles):
        drop_px = drop_tiles * self.stats.tile_size
        step = Physics.PHYSICS_STEP
        velocity_x = 0.0
        velocity_y = 0.0
        distance_px = 0.0
        fallen_px = 0.0
        elapsed = 0.0
        while fallen_px < drop_px and elapsed < 20.0:
            velocity_x, delta_x = Physics.integrate_horizontal(
                velocity_x,
                self.stats,
                step,
                move_dir=1,
                on_ground=False,
            )
            velocity_y, delta_y = Physics.integrate_vertical(velocity_y, self.stats, step)
            distance_px += delta_x
            fallen_px += delta_y
            elapsed += step
        return distance_px / self.stats.tile_size

    def _lateral_reach(self, vertical_tiles):
        if vertical_tiles >= 0:
            return self.reach.max_gap_tiles
        return max(self.reach.max_gap_tiles, self._fall_reach(-vertical_tiles))

    def _corridor_clear(self, source, target):
        row_start = min(source.row, target.row) + 1
        row_end = max(source.row, target.row)
        if row_end <= row_start:
            return True
        if target.start > source.end:
            columns = range(source.end + 1, target.start)
        elif source.start > target.end:
            columns = range(target.end + 1, source.start)
        else:
            columns = range(max(source.start, target.start), min(source.end, target.end) + 1)
        for row in range(row_start, row_end):
            for col in columns:
                if (row, col) in self.solid_cells:
                    return False
        return True

    def _platform_headroom_ok(self, platform):
        for offset in range(1, self.headroom_tiles + 1):
            row = platform.row - offset
            for col in range(platform.start, platform.end + 1):
                if self._char_at(row, col) == "s":
                    return False
        return True

    def _body_hits_solid(self, feet_x, feet_y, target=None):
        left = feet_x - self.body_width_tiles / 2.0
        right = feet_x + self.body_width_tiles / 2.0
        top = feet_y - self.body_height_tiles
        bottom = feet_y

        r_min = math.floor(top)
        r_max = math.ceil(bottom)
        c_min = math.floor(left)
        c_max = math.ceil(right)

        for row in range(r_min, r_max + 1):
            for col in range(c_min, c_max + 1):
                if (row, col) in self.solid_cells:
                    if target is not None and row == target.row and target.start <= col <= target.end:
                        if bottom >= float(row):
                            continue
                    box_left = float(col)
                    box_right = float(col + 1)
                    box_top = float(row)
                    box_bottom = float(row + 1)
                    if right > box_left and left < box_right and bottom > box_top and top < box_bottom:
                        return True
        return False

    def _x_in_platform(self, x, platform):
        left = float(platform.start)
        right = float(platform.end + 1)
        return left <= x <= right

    def _simulate_traversal(self, source, target):
        step = Physics.PHYSICS_STEP
        feet_x = float(source.start + source.end) / 2.0
        feet_y = float(source.row)
        target_y = float(target.row)

        if target.row <= source.row:
            velocity_y = float(self.stats.jump_force)
        else:
            velocity_y = 0.0
        velocity_x = 0.0

        dest_x = float(target.start + target.end) / 2.0
        max_time = 10.0
        elapsed = 0.0
        on_ground = True

        while elapsed < max_time:
            move_dir = 1 if dest_x > feet_x else (-1 if dest_x < feet_x else 0)
            velocity_x, delta_x = Physics.integrate_horizontal(
                velocity_x, self.stats, step, move_dir=move_dir, on_ground=on_ground
            )
            velocity_y, delta_y = Physics.integrate_vertical(velocity_y, self.stats, step)
            feet_x += delta_x / self.stats.tile_size
            feet_y += delta_y / self.stats.tile_size
            elapsed += step
            on_ground = False

            if target.row <= source.row:
                if feet_y <= target_y:
                    if self._x_in_platform(feet_x, target):
                        return True, None
            else:
                if velocity_y > 0 and feet_y >= target_y:
                    if self._x_in_platform(feet_x, target):
                        return True, None

            if self._body_hits_solid(feet_x, feet_y, target=target):
                if velocity_y < 0:
                    return False, "techo"
                return False, "solido"

            if feet_y > self.height + 2:
                return False, "caida"

        return False, "tiempo"

    def _can_traverse(self, source, target):
        key = (source.key, target.key)
        if key in self._edge_cache:
            return self._edge_cache[key]

        if not self._platform_headroom_ok(source) or not self._platform_headroom_ok(target):
            self._edge_cache[key] = False
            return False

        vertical_tiles = source.row - target.row
        if vertical_tiles > self.reach.max_height_tiles + 0.01:
            self._edge_cache[key] = False
            return False

        gap_tiles = self._gap_between(source, target)
        width_tiles = math.ceil(self.stats.width / self.stats.tile_size)
        lateral_limit = self._lateral_reach(vertical_tiles)
        if gap_tiles - width_tiles > lateral_limit + 0.01:
            self._edge_cache[key] = False
            return False

        ok, reason = self._simulate_traversal(source, target)
        if not ok:
            if reason == "techo":
                self.ceiling_conflicts += 1
            self._edge_cache[key] = False
            return False

        self._edge_cache[key] = True
        return True

    def _neighbors(self, platform):
        return [
            candidate
            for candidate in self.platforms
            if candidate.key != platform.key and self._can_traverse(platform, candidate)
        ]

    def _reachable_platforms(self, start):
        visited = {start.key}
        queue = [start]
        while queue:
            current = queue.pop(0)
            for neighbor in self._neighbors(current):
                if neighbor.key not in visited:
                    visited.add(neighbor.key)
                    queue.append(neighbor)
        return visited

    def validate(self):
        errors = []
        start = self._platform_for_marker("p")
        victory = self._platform_for_marker("v")
        if start is None:
            errors.append("No hay plataforma debajo de p")
        if victory is None:
            errors.append("No hay plataforma debajo de v")
        if errors:
            return {
                "ok": False,
                "errors": errors,
                "reach": self.reach,
                "reachable": 0,
                "platforms": len(self.platforms),
                "markers": {},
                "summary": errors,
            }

        visited = self._reachable_platforms(start)
        if victory.key not in visited:
            errors.append(
                "No hay ruta de p a v con "
                f"max_height={self.reach.max_height_tiles:.2f} "
                f"max_gap={self.reach.max_gap_tiles:.2f}"
            )

        markers = {}
        for marker in ("e", "i", "v"):
            coords = self.markers.get(marker, [])
            reachable = 0
            for row, col in coords:
                platform = self._platform_at(row, col)
                if platform is not None and platform.key in visited:
                    reachable += 1
            markers[marker] = {"total": len(coords), "reachable": reachable}

        for marker, info in markers.items():
            if info["reachable"] < info["total"]:
                errors.append(
                    f"Marcadores {marker} no alcanzables: "
                    f"{info['total'] - info['reachable']}/{info['total']}"
                )

        summary = [
            f"mapa: {self.map_file}",
            f"plataformas: {len(self.platforms)}",
            f"altura_max: {self.reach.max_height_tiles:.2f} tiles",
            f"salto_max: {self.reach.max_gap_tiles:.2f} tiles",
            f"aire: {self.reach.air_time:.3f} s",
            f"plataformas_alcanzables: {len(visited)}/{len(self.platforms)}",
        ]
        summary.extend(
            f"{marker}_alcanzables: {info['reachable']}/{info['total']}"
            for marker, info in markers.items()
        )
        summary.extend(errors)
        return {
            "ok": not errors,
            "errors": errors,
            "reach": self.reach,
            "reachable": len(visited),
            "platforms": len(self.platforms),
            "markers": markers,
            "summary": summary,
        }
