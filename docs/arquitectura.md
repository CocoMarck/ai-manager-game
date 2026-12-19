# Arquitectura (dependencias de juego)

## Loop principal
- `main.py` -> `core/game.py` (`Game.run()`).
- Loop: eventos -> `update(dt)` -> `draw_world()` -> `draw_ui()` -> `present()`.
- `dt` en segundos (`clock.tick(FPS)/1000`, cap `0.05`); lógica no depende de FPS fijo.
- Render lógico `1280x720` (16:9) escalado a ventana.

## Carga de nivel
- `core/map_loader.py` lee `.map` UTF-8 (grid 32px): `p` player, `s` solid, `e` enemy, `v` victory.
- Config por mapa (`data/maps/`): `player.toml` y `npc_1..3.toml` -> `helpers/fighter_config.py`.
- Límites del mundo se pasan a personajes para muerte por salida.

## Dependencias base (composición)
- `Node2D` (`entities/node_2d.py`): base `Sprite` con `surf/image` (alias), `rect`, `bind/unbind`, `save_surf()`.
- `Collider2D`: colisión; flag `solid`.
- `Area2D`: detección por cache (`update_detection`); `Hurtbox2D` añade `parent`, `damage`, `exceptions`, `lifetime`.
- `Gravity2D`: física vertical + movimiento/colisión contra sólidos; retorna `VerticalForceSignals`.
- `Animation`/`AnimationController`: datos y reproducción por `name` con `dt`.
- `Animation2D`: nodo visual que aplica frames del controller.
- `Audio2D`/`AudioStack2D`: SFX posicional según cámara/pantalla (volumen 0 fuera de pantalla).

## Entidades de juego
- `Solid`: `visual` + `collider` bindeados.
- `Victory`: `Area2D` con `visual`; gana si entra `Person` con `PlayerController`.
- `Person(Gravity2D)`: movimiento, salto, daño/knockback, estados (`PersonStates/PersonFrame`), `visual: Animation2D`.
- `Fighter(Person)`: ataque (`Hurtbox2D`), defensa/escudo, knockout, uso de item.
- `Npc/Enemy`: `Fighter` + `NpcController` (IA simple por frame/distancia).
- `Player`: `Fighter` + `PlayerController` (teclado) + vidas.
- `DeathPerson`: cuerpo temporal con física/gravedad y `visual`.
- Items: `DroppedItem/UsingItem` (`DroppedStick/UsingStick`).

## Recursos
- Fondo B/N `resources/images/background.png` (desde SVG) con tinte azul clarito en runtime.
- Sprites/visuales: `solid`, `player`, `enemy`, `victory`, `death_person` (`.svg` + `.png`).
- SFX WAV en `resources/audio/sfx`; música OGG opcional.
