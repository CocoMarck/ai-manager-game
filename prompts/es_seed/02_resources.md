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

- Sonidos entidad como: Pasos, saltar, golpear, recibir daño, Morir, Recoger Items, Victoria.

- Sonido `climate` `default` listo para loop de 30-60 segundos.

Si haces scripts python para gen de SFX, guárdalos en `tools`.

#### Música
- Intenta mantener la música teóricamente correcta
- Duración de música sugeridas; 30-120 seg. (Opcional)
- Lista para loop.

1. Para peleas, drum and bass de ritmo rápido. Lista para loop.
2. Para menu, melodía simple, ritmo relajado.
3. Para escape, melodía rápida con delay, con intención de quitar enfoque.
4. Para victoria, para motivar y felicitar al jugador.