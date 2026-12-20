## Data
**ESTO HACE REFERENCIA A [CODE](./06_code.md)**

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

### Configs nivel entidad

Donde existe el `file.map`, buscar `toml`.

¿Que `toml` deberia encontrar?:
- `npc_1.toml`, del `1-3`: Info para `FighterConfig`, que se usara en `Npc`. Selección aleatorea por cada instancia, entre estos tres.
- `player.toml`: Info para `FighterConfig`, que se usara en `Player`.
- `music.toml`: Info para `MusicConfig`, que se usara en `MusicManager`.

Si no existen, no cambiar config.