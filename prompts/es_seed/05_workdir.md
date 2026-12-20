## Directorio de trabajo
- Intenta hacer que cada clase tenga archivo independiente.

### Estructura de carpetas
```
controllers/ # Controllers que no son `pygame.Sprite`.
entities/
    ui/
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
            climate/
        music/
data/
    maps/
tools/ # Scripts phython
z_unordered/ # Lo que no tiene carpeta especifica.
```