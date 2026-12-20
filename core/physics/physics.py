from core.physics.jump_reach import JumpReach


class Physics:
    """Funciones puras de fisica 2D con paso fijo."""

    PHYSICS_STEP = 1.0 / 120.0

    @staticmethod
    def consume(dt, accumulator=0.0):
        total = accumulator + max(0.0, float(dt))
        steps = 0
        while total >= Physics.PHYSICS_STEP:
            total -= Physics.PHYSICS_STEP
            steps += 1
        return steps, total

    @staticmethod
    def integrate_vertical(velocity_y, stats, dt):
        velocity = float(velocity_y) + float(stats.gravity) * dt
        if velocity > stats.max_fall_speed:
            velocity = stats.max_fall_speed
        return velocity, velocity * dt

    @staticmethod
    def integrate_horizontal(velocity_x, stats, dt, move_dir=0, on_ground=True, walk=False, crouch=False):
        velocity = float(velocity_x)
        accel = stats.accel_ground if on_ground else stats.accel_air
        friction = stats.friction if on_ground else stats.air_friction
        speed = stats.speed
        if walk:
            speed *= 0.45
        if crouch:
            speed *= 0.55
        if move_dir != 0:
            velocity += move_dir * accel * dt
            if abs(velocity) > speed:
                velocity = speed * (1 if velocity > 0 else -1)
        elif velocity > 0:
            velocity = max(0.0, velocity - friction * dt)
        elif velocity < 0:
            velocity = min(0.0, velocity + friction * dt)
        return velocity, velocity * dt

    @staticmethod
    def calculate_jump_reach(stats):
        if stats.jump_force >= 0:
            return JumpReach(0.0, 0.0, 0.0)
        step = Physics.PHYSICS_STEP
        position_y = 0.0
        velocity_y = float(stats.jump_force)
        velocity_x = 0.0
        min_y = 0.0
        gap_px = 0.0
        air_time = 0.0
        on_ground = True
        max_time = 20.0
        while air_time < max_time:
            velocity_x, delta_x = Physics.integrate_horizontal(
                velocity_x,
                stats,
                step,
                move_dir=1,
                on_ground=on_ground,
            )
            velocity_y, delta_y = Physics.integrate_vertical(velocity_y, stats, step)
            position_y += delta_y
            gap_px += delta_x
            air_time += step
            if position_y < min_y:
                min_y = position_y
            on_ground = False
            if position_y >= 0.0 and velocity_y > 0:
                break
        return JumpReach(
            max_height_tiles=(-min_y) / stats.tile_size,
            max_gap_tiles=gap_px / stats.tile_size,
            air_time=air_time,
        )
