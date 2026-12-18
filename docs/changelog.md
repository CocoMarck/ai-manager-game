# Changelog
#### `2026-12-17`
- **LISTO**: `Player`/`Person`, al morir por golpes, ya no spawnea el player aunque tenga vidas. Cuando se muere por salir del limite del mapa, no si spawnea bien.
- **LISTO**: `Person`/`Fighter` al morir por golpes no mostraba cadáver; ahora se recoge `DeathPerson` también cuando la muerte ocurre por hurtbox.
- **NUEVO**: `InputMap` incluye `walk`; `PlayerController` usa Shift para caminar.
- **NUEVO**: `Person` soporta `walk` (menos velocidad) y estado `knockout` (10s inmóvil; se quita por golpe o al quedar en el aire).
- **NUEVO**: `Fighter` bloquea movimiento mientras defiende; si se rompe el escudo entra en `knockout`.
