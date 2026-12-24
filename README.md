# Carreras de trineos

Juego de carreras en motos de nieve con telemetría de vueltas: backend en Rust (3 capas) y app Flutter *offline-first* con pista 3D.

![Salida](docs/meta.png)

## Jugar en el navegador (no necesita Android Studio)

Con Docker Desktop abierto:

```powershell
powershell -ExecutionPolicy Bypass -File .\jugar.ps1
```

El juego queda en **http://localhost:8090**. Para verlo como un teléfono, en Chrome pulsa **F12** y después **Ctrl+Shift+M**, elige un modelo (por ejemplo, Pixel 7) y gíralo a horizontal. El puerto 8088 es solo la API y no tiene página.

## Requisitos

| Para | Necesitas |
|---|---|
| Juego en el navegador | Docker Desktop, Flutter 3.47.6 o superior y Chrome |
| Pruebas del backend | Rust |
| App en Windows (opcional) | Visual Studio con C++ y el Modo de desarrollador |
| App en Android (opcional) | SDK de Android |

## Backend

```powershell
docker compose up -d --build      # API en http://localhost:8088
docker compose down               # detener (los datos se conservan)
docker compose down -v            # detener y BORRAR los datos

cd backend; cargo test            # pruebas, sin PostgreSQL
```

El puerto se cambia con la variable `BACKEND_PORT` y la clave de la base con `POSTGRES_PASSWORD`.

| Endpoint | Respuesta |
|---|---|
| `POST /laps` | `201` nueva, `200` repetida, `422` inválida |
| `POST /sync/batch` | `created`, `duplicate` o `rejected` por cada vuelta |
| `GET /leaderboard?track_id=aldea&updated_after=...` | `entries` y `server_time` |

## App

```powershell
cd mobile
flutter pub get
flutter test
flutter run -d windows --enable-flutter-gpu
flutter run --enable-flutter-gpu          # Android (emulador o teléfono)
```

El campo **Servidor** de la clasificación (botón del engranaje) trae `http://localhost:8088` en Windows y `http://10.0.2.2:8088` en el emulador de Android. En un teléfono físico escribe la IP de tu PC, por ejemplo `http://192.168.1.20:8088`.

**Controles:** joystick (arriba acelera, abajo frena) o las flechas del teclado. Hay que pasar por los 12 puntos de control en orden. Al cruzar la meta, pulsa **Registrar vuelta**.

**La carrera:** compiten los seis pilotos; tú eliges uno y el juego maneja a los otros cinco. El marcador muestra tu puesto y al final sale el podio. Solo tu vuelta se registra en la clasificación.

**Sonido:** música en el menú y en la carrera, motor y efectos. El botón del altavoz lo silencia. Todo el audio es propio y se regenera con `python arte/audio/generar_audio.py`. La imagen de la portada se genera con `arte/portada.py` en Blender.

**En la pista:**
- **Regalos:** cuatro llenan el turbo. Se activa con el botón del rayo o la barra espaciadora.
- **Rampas:** dan un salto con impulso; en el aire se pasa por encima de los obstáculos.
- **Obstáculos:** vallas, barreras, hielo, troncos, conos, llantas y bolas de nieve que cruzan rodando.
- **Recorrido:** se pasa por la casa de Santa, la cascada de chocolate y la fábrica de regalos.
- **Hora:** de día, de noche o cambiando durante la carrera.

**Garaje** (botón *Personalizar mi moto*): color de la moto, de los esquís y de los tubos, estela y accesorios. Se guarda en el teléfono y no afecta los tiempos.

Los modelos del escenario se regeneran en Blender con `arte/escenario/generar.py`.

## Guion de la demo en clase

Antes de empezar: `docker compose down -v; docker compose up -d` para partir de cero.

1. **Modo avión** (para simularlo: `docker compose stop backend`). Corre y registra 2 vueltas. En **Clasificación** aparecen al instante como `pendiente`.
2. **Reconecta** (`docker compose start backend`) y pulsa **Sincronizar**. Pasan a `sincronizada`.
3. **Idempotencia.** Envía dos veces la misma vuelta:

```powershell
$vuelta = @{ id = [guid]::NewGuid().ToString(); pilot_id = 'luna'; track_id = 'aldea'; lap_ms = 52000; recorded_at = (Get-Date).ToUniversalTime().ToString('o') }
$lote = @{ laps = @($vuelta) } | ConvertTo-Json -Depth 3
Invoke-RestMethod -Method Post -Uri http://localhost:8088/sync/batch -ContentType 'application/json' -Body $lote | ConvertTo-Json -Depth 3   # created
Invoke-RestMethod -Method Post -Uri http://localhost:8088/sync/batch -ContentType 'application/json' -Body $lote | ConvertTo-Json -Depth 3   # duplicate
```

4. **Tiempo inválido.** Una vuelta de 1000 ms responde `422` y no se guarda:

```powershell
$vuelta.id = [guid]::NewGuid().ToString(); $vuelta.lap_ms = 1000
try { Invoke-RestMethod -Method Post -Uri http://localhost:8088/laps -ContentType 'application/json' -Body ($vuelta | ConvertTo-Json) }
catch { $_.Exception.Response.StatusCode.value__ }    # 422
Invoke-RestMethod "http://localhost:8088/leaderboard?track_id=aldea" | ConvertTo-Json -Depth 3
```

## Estructura

```
├── docker-compose.yml
├── backend/
│   ├── Dockerfile
│   └── src/
│       ├── main.rs            une las capas
│       ├── presentation/      HTTP (axum)
│       ├── business/          reglas, trait RaceRepository y pruebas
│       └── persistence/       PostgreSQL (sqlx)
├── mobile/
│   ├── assets/                modelos GLB e imágenes
│   ├── lib/
│   │   ├── data/              SQLite, sincronización, catálogo
│   │   ├── game/              pista, movimiento y escena 3D
│   │   └── ui/                selección, carrera, clasificación
│   └── test/
└── arte/                      scripts de Blender que generan los modelos
```

La arquitectura se explica en [arquitectura.md](arquitectura.md).
