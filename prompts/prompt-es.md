# AI Manager Game Prompt
Videojuego de plataformas 2D. Gravedad tipo Mario Bros. Golpes sencillos, con items locos, que permiten disparar, golpear, etc.

¿Porque AI Manager?: Sencillo, este sera un juego base, para que después una AI pueda crear niveles, no solo con mapa distinto, sino enemigos con stats distintos, player con stats distintos. Es decir variantes de todo, sin cambiar code, solo settings.

Nombre de juego: `AI Manager Game`.

> Esto no es solo un prompt, también es una posible seed de generación de proyecto/videojuego.

## Code
- Escrito en `pygame`. Intenta solo usar `pygame`.
- Mantén el naming, estilo `python`. 
- Estructura los archivos como bien te convenga.
- Preferir `exception`, crash directo, a evitar crash.
- Comentarios español, código en ingles.

> Recordatorio para el DEV: Pygame, espera de atributos de sprite, `image`, y `rect`. Evitar remplazar estos atributos de las dependencias.

#### Git
- Si no esta `git`, no hagas `git init`. Solo menciona que no esta.
- Rama principal: `main`
- `.gitignore` con lo que no se quiere meter al git.

#### Orden de desarrollo
1. Validar dependencias para entorno de desarrollo
    
    Lee [requirements.txt](../requirements.txt). 
    
    Si no exista alguna, decirle al usuario/dev que las instale.

2. Code: Base funcional

    1. Hacer dependencias no `pygame`.
    2. Hacer dependencias entities `pygame`.
    3. Debug: Validación de dependencias funcionales.
    4. Hacer entidades de juego.
    5. Debug: Validación de dependencias funcionales.
    6. Debug: Probar todo. Si jala, seguir con los siguientes pasos.

3. Recursos: Lo visual/sonoro
    
    1. Hacer iconos -> Debug.
    2. Hacer background -> Debug.
    3. Hacer imágenes de entidades -> Debug.
    4. Hacer SFX -> Debug.
    5. Hacer música -> Debug.

4. Uso de recursos: Implementación final
    
    > Debug significa validar que funcione.
    1. Usar icono -> Debug.
    2. Usar background -> Debug.
    3. Usar imágenes de entidades -> Debug.
    4. Usar SFX -> Debug.
    5. Usar música -> Debug.
    6. Debug: Validar que todo funcione.

5. Abrir el juego de forma asíncrona.

#### Estructura de carpetas
- Intenta hacer que cada clase tenga archivo independiente.
- La data es importante separarla.
```
controllers/ # Controllers que no son `pygame.Sprite`.
entities/
    area/
    animation/
    audio/
    controllers/ # Controles, que son `pygame.Sprite` también.
helpers/
    frame/
core/ # No se, capaz las dependencias no pygame de `entities`.
    audio/
resources/
    images/
    icons/
    audio/
        sfx/
        music/
data/
    maps/
tools/ # Scripts phython
z_unordered/ # Lo que no tiene carpeta especifica.
```

---

## Game engine
- Loop en delta time/segundos.
- FPS a trabajar: `30`. Pero basa todo en delta, que no te importen los `30` fps
- Resolución por defecto, con escalado permitido: `1280x720`. Trabajar con `16:9`.
- Tile size: `32px`.


---

## Juego por defecto
- Mapa con player, piso, y enemigos.
- `Player` con tres vidas.
- Al perder todas las vidas, reiniciar juego.

---

## Recursos

- Si algo se te hace difícil, no lo hagas, y menciona porque no lo hiciste.
- Si ya existe un recurso que planeabas hacer, descarta hacerlo, y mencionado.

### Iconos
- Logo: `SVG`, unicamente rostro de robot rojo malvado con sonrisa grande.

### Imágenes/Sprites
Si prefieres puedes usar full figuras nativas `pygame`. Pero guardalas en un `temp_game_surfaces.py`.

Hacer `archivos.svg`, y pasarlos a `archivos.png` con `inkscape`.

No borres los `svg`. También son recursos de importancia.

#### Fondo de juego
Siempre color blanco y negro, sin color.

Degradado simple, `16:9`, SVG a png; `1280x720`.

#### Animaciones

- Opción 1:
    
    Puedes hacer animaciones de max 16 cuadros. Haz el `svg`, y después pásalo a png con `inkscape`.

- Opción 2:

    Puedes hacer rotación de la misma imagen. Y que cada cambio de rotación sea un cuadro.

### Sonidos
Dale enfoque a los `SFX`.

#### Formato
- `SFX`: formato `wav`.
- `Música`: formato `ogg`.

#### Herramientas SFX
- Puedes utilizar síntesis de audio con Python para generar efectos que no sean musicales. `math, random, wave, struct, array`, ya tu sabe.
- Que el `.gitignore` no almacene MIDI, PDF, solo el audio y el `.ly`.

#### Herramientas Música
- Utiliza `lilypond` code para componer MIDI. Para la música
- Utiliza `timidity` para sintetizar los MIDI.

#### SFX
Es preferible tres variaciones de sonido.

Sonidos como: Pasos, saltar, golpear, recibir daño, Morir, Recoger Items, Victoria.

Si haces scripts python para gen de SFX, guárdalos en `tools`.

#### Música
- Intenta mantener la música teóricamente correcta
- Duración de música sugeridas; 30-120 seg. (Opcional)
- Lista para loop.

1. Para peleas, drum and bass de ritmo rápido. Lista para loop.
2. Para menu, melodía simple, ritmo relajado.
3. Para escape, melodía rápida con delay, con intención de quitar enfoque.
4. Para victoria, para motivar y felicitar al jugador.

---
## Data game
Que información especifica para este juego hay.

#### Map
Un `file_name.map`, un texto `utf-8`.
- `.`: Espacio en cuadricula.
- `p`: Player.
- `s`: Solid.
- `e`: Enemigo NPC.
- `v`: Victoria.

Ejemplo:
```
.................
.................
.................
p.........e....v.
sssssssssssssssss
```

---

## Clases espeak
#### Espeak
- `EspeakManager`
    
    Sencillo, se enfoca a reproducir audio con `espeak-ng`. 
    
    Usos:
    - Se usara in game, para que la AI diga cosas mientras se juega.
    - Se usara para que los diálogos de juego de `Npc`, o `Player`.

    Atributos:
    - `volume: float`, base `1.0`.

    Métodos:
    - `play(text: str)`

## Clases python nativas

#### Dependencia Física (conceptual no probado)
- `PhysicsStats`
    
    Información genérica de física. Referente a `Gravity2D`

- `PersonPhysicsStats`: `PhysicsStats`. Física de un `Person`.

    Información de física de person. Salto.

- `JumpReach` data

- clase estática `Physics`:

    > Misión: Saber altura máxima de salto, y distancia horizontal máxima de salto.

    Preferible que esta clase jale sin `import pygame`, para que la AI no tenga muchos problemas para usarla.
    
    - La física avanza con paso fijo `PHYSICS_STEP = 1/120`s (acumulando `dt`).
    - La lógica de gravedad y movimiento vive en funciones puras (sin pygame).
    - `calculate_jump_reach(stats)` -> `JumpReach` simula un salto con esas mismas funciones y devuelve `max_height_tiles`, `max_gap_tiles` y `air_time`. Nunca se escribe a mano.
    - El validador de niveles y el generador de la AI usan esta función para decidir alturas y huecos.

#### Map
- `MapData`: `dataclass`
- `MapParser`: Lee el `.map` y devuelve un `MapData`. Solo acepta limitada cantidad caracteres especificados en code.

- `MapBuilder`: 
    
    Convierte `MapData` en entidades. Celda `(c, r)` esta en `c*tile_size, r*tile_size)`, origen, arriba a la izquierda.

- Calcula límites del mapa, según min y max pos `xy`.

#### Animation
- `Animation`:
    
    Data, con información/atributos simples:
    `name: str, frames: list[pygame.Surface/Image], speed: float`.

    Velocidad, se esperan segundos. Bonito para delta time.

- `AnimationController`:
    
    En el init, `animations: list[Animation]`. 

    Funciones publicas: `play(dt: float, name: str) -> Surface/Image`, reproduce `Animation`, si no existe, reproduce la default.

    Posibles atributos privados helpers de `play`: `_last_frame_index: int`, `_last_animation_name, _count_time`.

##### Camera
- `CameraFollow`: Se le indican limites xy. Para no mostrar mas de eso. Se le indica con atributo `target`, el `pygame.Sprite` que tiene que centrar en cámara.

#### Frame

- `VerticalForceSignals`:
    
    Probablemente atributos como:
    - `on_floor, force, last_force`

- `PersonStates`:

    > Para animaciones
    - En piso: `idle, moving, walk, taking_damage`
    - En aire: `air_moving, falling, raising, jumping, air_taking_damage`
    > `raising` es cuando esta en subiendo, pero sin haber saltado.


- `PersonFrame`: 

    Contiene información relevante para el NPC, y estadísticas.
    Utiliza `VerticalForceSignals`, `PersonStates`.


##### Music
- `MusicState`
    
    Un enum simple: `MENU, EXPLORE, FIGHT, VICTORY, DEATH, ESCAPE`

- `MusicManager`

    Este es el cerebro. No reproduce directo, decide prioridad.
    
    Solo busca en el dir `resources/audio/music`.

    Prioridades:
    1. Menu: `MENU`.
    2. GameOver. `DEATH`.
    3. Victory. `VICTORY`.
    4. Silencio de 30-120 segundos. Probabilidades `50, 30, 20`.
    5. Gameplay default. `EXPLORE`.
    6. Player <= 80% de vida. Probabilidad del 50%. `FIGHT`.
    7. Player <= 50% de vida. `ESCAPE`.


#### Dependencias Juego
- `InputMap`: `dataclass` con bools `move_right, move_left, move_down, move_up, walk, jump, grab, attack, defend`.

#### Map
No se. Generalo como te convenga.

---

## Configs nivel clase

Aca lo que lo que se podrá configurar, sin codear.

#### Entidades de juego
- `PersonConfig`:

    Data que se escribe al leer un `toml` con datos concretos. Información que se puede poner en los `Person`.
    
    Atributos:
    - `PersonPhysicsStats`

- `FighterConfig`: `PersonConfig`.
    
    Data que se escribe al leer un `toml` con datos concretos. Información que se puede poner en los `Fighter`. 

- `StickConfig`: 
    
    Data que se escribe Leer un `toml` con datos concretos. Información que se puede poner en los `Stick`.

#### Music
- `MusicConfig`

    Sale de `toml` del nivel. Algo asi:
    ```toml
    [tracks]
    menu = "menu.ogg"
    explore = "explore.ogg"
    fight = "fight.ogg"
    escape = "escape.ogg"
    ```

    Si no existe toml, usa defualts.

---

## Clases Pygame

##### Dependencias principales
- `Node2D`: `pygame.Sprite`
    
    Init con `position`, `surf`.
    
    Tiene métodos para hacer `bind`, de otros `Node2D`. Borrarlos, etc. Los almacena en su cache. Probablemente `_bind_nodes`.

    Atributos: 
    - `surf`: `pygame.Surface/Image`
    - `rect`: `pygame.Rect`, sacado de `surf`.

    - Métodos publicos: `save_surf` Actualiza `surf`, y `rect`
    - Métodos privados: `_update_rect`. Actualiza `rect` según `surf`.

- `Collider2D`: `Node2D`

    Detecta colisiones. Puede ser con update, con signals o como prefieras. Dice con que colisiono.

    Atributos:
    - `solid: bool`

#### Dependencias Animation
- `Animation2D`: `Node2D`
    
    El `init` espera un `AnimationController`, y una `default: str`, siendo la anim `default`.

#### Dependencias Area
- `Area2D`: `Node2D` Detección cada que un objeto entra en el. Guarda en cache que entro, cuando sale, lo borra de su cache.
- `Hurtbox2D`: `Area2D`, Para hacer daño, tiene `parent`, a este no le hace daño. Tiene `exceptions`, lista de clases ignoradas.

#### Dependencias Juego
- `Gravity2D`: 
    Hijo de `Node2D`:

    Detecta colisión con colliders `solid`.

    Atributos con bind:
    - `collider: Collider2D`
    
    Atributos:
    - Los necesarios para gravedad. Movimiento vertical.
    - Stats: `weight`.
    - `_max_vertical_force`: Fuerza vertical máxima, para evitar traspasos de sólidos.
    - `vertical_force`: Fuerza vertical.
    - El al final del proceso de gravedad y colisión, retorna cada frame `VerticalForceSignals`

#### Dependencies Item
- `DroppedItem`: `Gravity2D`

    Atributos con bind: `image: Node 2D`.
    
    Atributos init:
    - `using_item: UsingItem` cuando es usado.

    Métodos:
    - Use. Cuando se usa spawn y uso de `using_item`, luego borrar `self`.

- `UsingItem`: `Node2D`
    Atributos init:
    - `dropped_item: DroppedItem`
    
    Métodos:
    - Drop. Al hacer drop, se spawn de `dropped_item`, luego borrar `self`.

#### Dependencias Audio
- `Audio2D`: Sprite, por defecto invisible, que reproduce el sonido a volumen reducido, max volumen cuando esta en medio de la pantalla, volumen nulo cuando no esta en pantalla. Con play reproduce el sonido. Este objeto se espera que estara bind al objeto que lo reproducira.

- `AudioStack2D`: Sprite, por defecto invisible, Pila de `Audio2D`. Los almacena en cache `_audios`. Tendra atributos para guardar, borrar, obtener, y reproducir.

#### Juego Controllers
- `PersonController2D`: `Node2D`
    
    Tiene que detectar que esta adentro de un `Person`, sino `exception`. Guarda a su en atributo privado `_person`.
    
    Función principal, `get_input_map(frame: PersonFrame) -> InputMap`.

- `NpcController2D`: `PersonController2D`

    Utiliza `PersonFrame`. para obtener info relevante, establecer el `InputMap`, según esa data. La visión del `Npc`, podría ser los objetos que entran en un `vision` `Area2D`.

    Con `vision: Area2D`, para saber donde viven.

- `PlayerController2D`: `PersonController2D`. 

    Super sencillo, establece `InputMap`, según lo presionado en el teclado. Teclas del jugador.

##### Juego Solidos
- `Solid`: `Node2D`
    
    Atributos: 
    - Rugosidad
    
    Atributos con bind:
    - `visual: Node2D`
    - `collider: Collider2D` `solid`.


##### Juego Items
- `DroppedStick`: `DroppedItem`

    `using_item` `UsingStick`

- `UsingStick`: `UsingItem`

    `dropped_item` `DroppedStick`


##### Juego Characters
- `DeathPerson`: `Gravity2D`

    Tiempo indefinido existente, o eliminación automatico, segun `time > 0`.

    Con atributo bind: `visual: Node2D`.

- `Person`: 

    Hijo de `Gravity2D`.
    
    Atributos movimiento vertical:
    - Atributos para poder saltar.

    Atributos movimiento horizontal:
    - Atributos para poder moverse horizontalmente.

    Atributos input, puros bool:
    - `_move_left, _move_right, _move_down, _move_up, _walk, _jump, _grab`.

    Atributos flag:
    - `_taken` -> cuando eres agarrado.

    Atributos con bind:
    - `visual: Animation2D`, para visual, anims
    - `controller: PersonController2D`

    Atributos paso:

    > Solo que suene el paso, si esta `on_floor`
    - `_step_distance: float` Acumulador en pixeles (o tiles) recorridos mientras esta en el suelo.
    - `step_interval: float` Umbral en píxeles para disparar un paso. (ajustable desde el `.toml`).

    Atributos stats:
    - `_max_hp`: Vida máxima posible, por defecto `100`.
    - `hp` y `_spawned_hp`: Vida actual (en spawn es `_max_hp`), y vida de spawn.
    - `_spawned_xy`, se usa para su `respawn`.

    Atributos flags input:
    - `_grab`: Por defecto solo sirve para agarrar `DroppedItem`, y aventar `UsingItem`.
    - `_walk`: Activo, se pone a caminar; menor velocidad horizontal. En `false` alcanza su velocidad máxima, `run`.
    - `_jump`: Salta.
    - `_move_down`: Permite agacharse, activo multiplica x2 su fuerza vertical.
    - `_move_up`: Acciones arriba, por defecto solo mira arriba.
    - `_move_left, _move_right`: Movimiento horizontal.

    Atributos controller:
    - `controller: PersonController2D`
    - `_last_frame`: Por cada `frame`, se construye/cambia un `PersonFrame`. Al principio no tiene ninguno.

    Métodos controller: 
    - Método especial: `collect_controller_input`. Con `InputMap` de `PersonController` remplaza los flags de movimiento.
    - Debe poder jalar sin `person_controller`, claro que sin controlador, no hara nada.
    - Se le indican limites `xy` para si los pasa muere.

    Métodos:
    - Para recibir daño. Cada daño recibido es cooldown+knockback según el daño recibido.
    - Ser arrojado, usando knockback.
    - Morir.
    - Pedir `respawn` con delay/espera.
    - First frame de muerte: 
        
        spawn de `DeathPerson`, en xy de muerte, por defecto 10 segundos de instancia viva de `DeathPerson`.

        Al morir, si esta usando un `UsingItem`, dropearlo (`DroppedItem`).
    
    - `respawn`: Reiniciar contadores, poner aceleración `xy` en 0. eliminar cooldowns, knockout, etc, resetiar todo.

    Notas sobre states:
    - `knockout` state: Cuando se esta en este estado, estas 10 segundos sin poder moverte, un golpe o estar en el aire, te quita el `knockout`.

- `Fighter`: `Person`, 

    Atributos flags movimientos:
    - `_defend`: 
        
        Protege siempre y cuando shield sea `> 0`, tiene cooldown por cada golpe recibido. Cada que se usa, se ve el escudo, de manera traslucida.
        
        Mientras se usa el escudo no se puede mover.

        Cuando se rompe el escudo, pasa a quedarse inmóvil como castigo `knockout`.
    
    - `_attack`: Hace un movimiento de ataque, genera hurtbox. Si tiene `Item`, hace el movimiento de ataque del `Item`.

    Atributos shield:
    - `_max_shield_percentage`, por defecto `100`.
    - `_shield_percentage`: Se carga solo hasta `_max_shield_percentage`. Solo cuando no se esta defendiendo, cuando se defiende o es golpeada la defensa se desgasta.
    
    Uso de movimientos de `Person`:
    
    - Utiliza `grab` también para arrojar `Person` objects.

        Especifico para `Person`:
        - Si pasa `x` tiempo suelta lo suelta. Con los `UsingItem` no pasa.


- `Npc`: `Person` con `controller` `NpcController2D`.

- `Player`: `Person` con `controller` `PlayerController2D`.

- `Enemy`: `Npc` enfocado a hacer daño a `Player`.

#### Map
- `Victory`: `Area2D` 

    Con atributo `visual: Node2D`. Cuando se detecta objeto `Player` se gana. 

- `Sign`: `Node2D`

    Atributos:
    - `message: str` Si no hay texto de `message` crash.

    Métodos:
    - Al usarse, pedir mostrar texto en pantalla.

- `ElectronicSign`: `Sign`

    Metodos
    - Al usarse, podir reproducir el texto con `EspeakManager`.

---

## Fondo de juego
Si existe imagen de fondo usarla, se asume que es blanco y negro, por lo que se le puede cambiar el color con `pygame`. Por defecto, colorear a azul cielo clarito.

---

## Configs nivel entidad
Donde existe el `file.map`, buscar `toml`.

¿Que `toml` deberia encontrar?:
- `npc_1.toml`, del `1-3`: Info para `FighterConfig`, que se usara en `Npc`. Selección aleatorea por cada instancia, entre estos tres.
- `player.toml`: Info para `FighterConfig`, que se usara en `Player`.
- `music.toml`: Info para `MusicConfig`, que se usara en `MusicManager`.

Si no existen, no cambiar config.