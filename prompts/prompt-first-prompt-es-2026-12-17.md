# AI Manager Game Prompt
Videojuego de plataformas 2D. Gravedad tipo Mario Bros. Golpes sencillos, con items locos, que permiten disparar, golpear, etc.

¿Porque AI Manager?: Sencillo, este sera un juego base, para que después una AI pueda crear niveles, no solo con mapa distinto, sino enimigos con stats distintos, player con stats distintos. Es decir variantes de todo, sin cambiar code, solo settings.

## Code
- Escrito en `pygame`. Intenta solo usar `pygame`.
- Mantén el naming, estilo `python`. 
- Estructura los archivos como bien te convenga.
- Preferir `exception` directo, a usar un `try`.
- Comentarios español, código en ingles.

#### Git
- Si no esta `git`, no hagas `git init`. Solo menciona que no esta.
- Rama principal: `main`
- `.gitignore` con lo que no se quiere meter al git.

#### Estructura de carpetas
- Intenta hacer que cada clase tenga archivo independiente.
- La data es importante separarla.
```
controllers/
entities/
helpers
    frame/
unordered/ # Lo que no tiene carpeta especifica.
resources/
    images/
    icons/
    audio/
        sfx/
        music/
data/
    maps/
tools/ # Scripts phython
```


## Game engine
- Loop delta time.
- FPS a trabajar: `30`. Pero basa todo en delta, que no te importen los `30` fps
- Resolución por defecto, con escalado permitido: `1280x720`. Trabajar con `16:9`.

## Juego por defecto
- Mapa con player, piso, y enemigos.
- `Player` con tres vidas.
- Al perder todas las vidas, reiniciar juego.

## Icono
SVG, unicamente rostro de robot rojo malvado con sonrisa grande. Si ya existe el icono que planeabas hacer, no hagas nada, solo menciona que ya existe.

## Imágenes/Sprites
Puedes usar full figuras nativas `pygame`. 

#### IGNORAR SI SE THE HACE DIFÍCIL
Hacer `archivos.svg`, y pasarlos a `archivos.png` con `inkscape`.

No borres los `svg`. También son recursos de importancia.

## Sonidos
**IGNORAR SI SE THE HACE DIFÍCIL**
Dale enfoque a los `SFX`, la música puede esperar si se te hace muy difícil.

Si ya existen los archivos que planeabas hacer, no hacer nada, solo mencionar que ya existen.

#### Formato
- `SFX`: formato `wav`.
- `Música`: formato `ogg`.

#### Herramientas
- Utiliza `lilypond` code para componer MIDI. Para la música
- Utiliza `timidity` para sintetizar los MIDI.
- Puedes utilizar síntesis de audio con Python para generar efectos que no sean musicales. `math, random, wave, struct, array`, ya tu sabe.
- Que el `.gitignore` no almacene MIDI, PDF, solo el audio y el `.ly`.

#### SFX
Saltar, golpear, recibir daño, Morir, Recoger Items, Victoria.

Si haces scripts python para gen de SFX, guárdalos en `tools`.

#### Música
Música sencilla, para peleas, ritmo rápido, y drum and bass. Lista para loop.


## Mapa data conceptual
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

Todo lo que no sea carácter de mapa aceptado, no se cuenta. El limite es eso.

## Sizes
Un grid de 32 px cada una.

---

## Clases
#### Area
- `Area`: Detección cada que un objeto entra en el. Guarda en cache que entro, cuando sale, lo borra de su cache.
- `Hurtbox`: Area, Para hacer daño, tiene `parent`, a este no le hace daño. Tiene `exception_class_type`, lista de tipos de clase ignoradas.

##### Essentials
- `Solid`: Sprite. Con atributo rugosidad.

- `GravityObject`: 

    - Sprite, con atributos necesarios para gravedad. Movimiento vertical.
    - Atributos stats: `weight`.
    - Tiene `Hitbox`.
    - Colisión con `Solid`.
    - `_max_vertical_force`: Fuerza vertical máxima, para evitar traspasos de sólidos.
    - `vertical_force`: Fuerza vertical.
    - Retorna cada frame `VerticalForceSignals`

- `DroppedItem`: 
    Hijo de gravity body. Tiene flag privado `_grabbed`.

    Tiene método para que el item pueda ser arrojado.
    - Atributo: `returned`, tipo de clase, para cuando es agarrado, retornar un `item`

- `UsingItem`:
    - Genera `hurtbox` cada que se usa.

##### Items
- `Item`:
    
    Manager de `DroppedItem` y `UsingItem`. Permite hacer switch entre dropped y using.

- `Stick`
    
    Hijo de `Item`, sirve para golpear. Según su peso, hace mas o menos daño.

##### Camera
- `CameraFollow`: Se le indican limites xy. Para no mostrar mas de eso. Se le indica con atributo `target`, el Sprite que tiene que centrar en camara.

#### Frame

- `VerticalForceSignals`: Retorna cada frame el `GravityBody`.

- `PersonStates`:
    > Para animaciones
    - En piso: `idle, moving, walk, taking_damage`
    - En aire: `air_moving, falling, raising, jumping, air_taking_damage`
    > `raising` es cuando esta en subiendo, pero haber saltado.


- `PersonFrame`: 

    Contiene información relevante para el NPC, y estadísticas.
    Utiliza `VerticalForceSignals`, `PersonStates`.


##### Characters
- `InputMap`: `dataclass` con bools `move_right, move_left, move_down, move_up, walk, jump, grab, attack, defend`.

- `DeathPerson`: Hijo de `GravityBody`, tiempo indefinido existente, o eliminación automatico, segun `time > 0`.

- `Person`: 

    Hijo de `GravityObject`, tiene los atributos necesarios relacionados con el movimiento horizontal. Velocidad, aceleración en el piso, en el aire. 
    
    Tiene atributos para poder saltar. 
    
    Tiene flags privados tipo bool, `_move_left, _move_right, _move_down, _move_up, _walk, _jump, _grab`.

    - `_walk`: Activo, se pone a caminar, menor velocidad horizontal. En false simplemente max velocidad horizontal, state run.
    - `_max_hp`: Vida máxima posible, por defecto `100`.
    - `hp` y `_spawned_hp`: Vida actual (en spawn es `_max_hp`), y vida de spawn.
    - Atributo `_spawned_xy`, se usa en spawn.
    - `_move_down`: Por defecto solo permite agacharse.
    - `_grab`: Por defecto solo sirve para agarrar `DoppedItem`, y aventar `Item`.
    
    - Atributo especial: `controller = PersonController`
    - Método especial: `collect_controller_input`. Con `InputMap` de `PersonController` remplaza los flags de movimiento.
    - Debe poder jalar sin `person_controller`, claro que sin controlador, no hara nada.
    - Se le indican limites `xy` para si los pasa muere.

    - Tiene métodos para recibir daño. 
    - Cada daño recibido es cooldown+knockback según el daño recibido.
    - Tiene métodos para ser arrojado, usando knockback.
    - Tiene métodos para morir, y spawnear. 
    - First frame de muerte, spawn de `DeathPerson`, en xy de muerte, por defecto 10 segundos de instancia viva de `DeathPerson`.

    - `_last_frame`: Por cada `frame`, se construye/cambia un `PersonFrame`. Al principio no tiene ninguno.

    - `knockout` state: Cuando se esta en este estado, estas 10 segundo sin poder moverte, un golpe o estar en el aire, te quita el `knockout`.

    - spawn: Reiniciar contadores, poner aceleración `xy` en 0. eliminar cooldowns, knockout, etc, resetiar todo.

- `Fighter`:

    Hijo de `Person`, tiene flags privados `_attack, _defend, _shield_percentage`.

    - `_max_shield_percentage`, por defecto `100`.
    - `_shield_percentage`: Se carga solo hasta `_max_shield_percentage`. Solo cuando no se esta defendiendo, cuando se defiende o es golpeada la defensa se desgasta.
    
    - `_defend`: 
        
        Protege siempre y cuando shield sea `> 0`, tiene cooldown por cada golpe recibido. Cada que se usa, se ve el escudo, de manera traslucida.
        
        Mientras se usa el escudo no se puede mover.

        Cuando se rompe el escudo, pasa a quedarse inmóvil como castigo `knockout`.

    - Utiliza `grab` también para arrojar `Person` objects.
    
    - `_attack`: Hace un movimiento de ataque, genera hurtbox. Si tiene `Item`, hace el movimiento de ataque del `Item`.

- `Npc`: `Person` con `controller` `NpcController`.

- `Player`: `Person` con `controller` `PlayerController`.

- `Enemy`: `Npc` enfocado a hacer daño a `Player`.

#### Controllers
- `PersonController`:
    
    Tiene que detectar que esta adentro de un `Person`, sino `exception`. Guarda a su `papa` en `person`.
    
    Función principal, `get_input_map -> InputMap`.

- `NpcController`:
    
    Hijo de `PersonController`, utiliza `person` `PersonFrame`. para obtener info relevante, establecer el `InputMap`, según el npc. La visión del `Npc`, podria ser los objetos que entran en un `vision` `Area`.

- `PlayerController`:

    Hijo de `PersonController`. Super sencillo, establece `InputMap`, según lo presionado en el teclado. Teclas del jugador.

#### Map
No se. Generalo como te convenga.

- `Victory`: `Area`, cuando se detecta objeto `Person`, con `PlayerController` como controller, se gana.

#### Audio
- `Audio2D`: Sprite, por defecto invisible, que reproduce el sonido a volumen reducido, max volumen cuando esta en medio de la pantalla, volumen nulo cuando no esta en pantalla. Con play reproduce el sonido. Este objeto se espera que estara pagado al objeto que lo reproducira.

- `AudioStack2D`: Sprite, por defecto invisible, Pila de `Audio2D`. Los almacena en cache `_audios`. Tendra atributos para guardar, borrar, obtener, y reproducir.


#### Configs nivel entidad
- `FighterConfig`: Leer un `toml` con datos concretos. Información que se puede poner en los `Npc` que son `Fighter`, no solo `Person`. 


---

## Configs nivel entidad
Donde existe el `file.map`, buscar `toml`.

¿Que `toml` deberia encontrar?:
- `npc_1.toml`, del `1-3`: Info para `FighterConfig`, que se usara en `Npc`. Selección aleatorea por cada instancia, entre estos tres.
- `player.toml`: Info para `FighterConfig`, que se usara en `Player`.

Si no existen, no cambiar config.