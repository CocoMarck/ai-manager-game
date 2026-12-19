# Changelog
#### `2026-12-17`
- **LISTO**: `Player`/`Person`, al morir por golpes, ya no spawnea el player aunque tenga vidas. Cuando se muere por salir del limite del mapa, no si spawnea bien.
- **LISTO**: `Person`/`Fighter` al morir por golpes no mostraba cadáver; ahora se recoge `DeathPerson` también cuando la muerte ocurre por hurtbox.
- **NUEVO**: `InputMap` incluye `walk`; `PlayerController` usa Shift para caminar.
- **NUEVO**: `Person` soporta `walk` (menos velocidad) y estado `knockout` (10s inmóvil; se quita por golpe o al quedar en el aire).
- **NUEVO**: `Fighter` bloquea movimiento mientras defiende; si se rompe el escudo entra en `knockout`.
- **NUEVO**: Estructura `resources/images`, `resources/sfx`, `data/maps`; mapa por defecto en `data/maps/default.map`.
- **NUEVO**: `Npc` (`Person`+`NpcController`) y `Enemy` hereda de `Npc`; `Player` aplica `PlayerController` por defecto.
- **NUEVO**: `FighterConfig` carga TOML (`npc_1..3.toml` aleatorio por enemigo, `player.toml` para player) desde la carpeta del `.map`; si no existen, usa defaults.
- **NUEVO**: SVGs de personajes (`resources/images/player.svg`, `enemy.svg`) exportados a PNG con Inkscape; `Player/Enemy` los cargan si existen.
- **NUEVO**: `PersonStates` y `PersonFrame` (con `VerticalForceSignals` + estados) para animación/lógica; `NpcController` usa `_last_frame`.

## 2026-12-18
- Refactor de arquitectura: `core/game.py` + `core/map_loader.py`, `Node2D` como base con alias `image/surf`.
- Integración de dependencias visuales/animación: `visual` bindeado en `Solid`, `Person/Fighter` (`Animation2D`), `Victory` y `DeathPerson`.
- Fondo B/N (`background.svg/png`) con tinte azul cielo clarito en runtime.
- Limpieza de wrappers/archivos viejos no usados (`map_loader.py` raíz, `entities/gravity_object.py`, `entities/item.py`, duplicados de `unordered/*`).
