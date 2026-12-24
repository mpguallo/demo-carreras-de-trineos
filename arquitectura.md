# Arquitectura

## Capas del backend

```mermaid
flowchart TB
    App[App Flutter] -->|HTTP JSON| P
    subgraph Backend en Rust
        P["presentation/<br/>axum: rutas, JSON, códigos HTTP"]
        B["business/<br/>RaceService: reglas<br/>trait RaceRepository"]
        R["persistence/<br/>PgRaceRepository (sqlx)"]
        P --> B
        R -. implementa .-> B
    end
    R --> DB[(PostgreSQL)]
    T[cargo test] --> B
    M[MemoryRepository] -. implementa .-> B
```

La capa de negocio no importa `axum` ni `sqlx`: depende solo del trait que ella misma define. Por eso las reglas se prueban con un repositorio en memoria.

| Regla | Dónde vive | Por qué |
|---|---|---|
| `lap_ms >= 40000`, piloto y circuito válidos | business | Es regla del juego, no depende de HTTP ni de la base |
| Mejor vuelta, desempate y puntos | business | Se prueba sin base de datos |
| No duplicar el `id` | business lo exige, persistence lo garantiza | Solo la clave primaria es atómica con peticiones simultáneas |
| `201` / `200` / `422` | presentation | Es lenguaje HTTP |

## Modelo de datos

```mermaid
erDiagram
    LAPS {
        uuid id PK "lo genera el móvil"
        text pilot_id
        text track_id
        bigint lap_ms
        timestamptz recorded_at "reloj del móvil"
        timestamptz server_updated_at "reloj del servidor"
    }
    LAPS_LOCAL {
        text id PK
        text sync_status "pending, synced, rejected"
        text reason
    }
    RANKING_CACHE {
        text track_id PK
        text pilot_id PK
        int lap_ms
    }
    META {
        text key PK "cursor por circuito y servidor"
        text value
    }
```

`LAPS` está en PostgreSQL; las demás tablas, en el SQLite del teléfono.

## Sincronización offline-first

```mermaid
sequenceDiagram
    actor J as Jugador
    participant A as App
    participant L as SQLite
    participant S as Backend
    participant D as PostgreSQL

    J->>A: Registrar vuelta (sin red)
    A->>L: INSERT (pending)
    A->>L: leer clasificación
    J->>A: Sincronizar (con red)
    A->>S: POST /sync/batch
    S->>D: INSERT ... ON CONFLICT DO NOTHING
    S-->>A: created / duplicate / rejected
    A->>L: marcar synced o rejected
    loop cada circuito
        A->>S: GET /leaderboard?updated_after=cursor
        S-->>A: filas que cambiaron + server_time
        A->>L: reemplazar filas y guardar cursor
    end
```

Si la red falla en cualquier punto, las vueltas siguen en `pending` y el reintento no duplica.

**Cómo funciona `updated_after`:** el servidor calcula la clasificación con todas las vueltas y también la que había en ese instante; devuelve solo las filas distintas. `server_time` se entrega 5 segundos atrasado para no perder una escritura en curso; repetir una fila no daña porque el móvil la reemplaza.

La clasificación que ve el móvil combina la copia descargada con sus vueltas locales y es provisional; la oficial es la del servidor.

## App móvil

La misma app corre en el navegador para la demo: `sqflite` usa `sqflite_common_ffi_web`, que guarda SQLite en el almacenamiento de la página. La sirve un contenedor nginx y por eso el backend habilita CORS (abierto, solo para la demo local).

- `data/`: lo único que toca SQLite y la red.
- `game/`: `track.dart` y `race.dart` son lógica pura con pruebas; `race_scene.dart` es lo único que dibuja en 3D.
- `ui/`: pantallas, joystick y nieve.

**Motor 3D:** `flutter_scene`, porque carga GLB en tiempo de ejecución, funciona en Android, Windows y web, y usa la API de GPU de Flutter. Los 6 competidores comparten `moto.glb`; la app cambia el color del nodo `Carroceria` y añade el modelo del piloto.
