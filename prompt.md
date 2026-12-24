# Carreras de trineos

## 1. Objetivo

Construye un proyecto base funcional de un juego de carreras estilo kart, centrado en la telemetría y los tiempos de vuelta:

- un **backend en Rust** con arquitectura de 3 capas;
- una **app móvil en Flutter**, *offline-first*, con una pista 3D y carros-trineo controlados con joystick.

La prioridad es que la arquitectura, la sincronización y las reglas de negocio funcionen y se puedan explicar en clase. El acabado gráfico es secundario.

## 2. Stack

| Parte | Tecnología |
|---|---|
| Backend | Rust, axum, serde, sqlx, uuid, chrono |
| Base de datos | PostgreSQL |
| Despliegue | Docker Compose |
| App móvil | Flutter, sqflite y un motor 3D compatible con Flutter que cargue modelos GLB |

Antes de elegir el motor 3D, comprueba que funcione en Android con la versión de Flutter instalada, y explica la elección en `arquitectura.md`.

## 3. Modelo de datos

Una **vuelta** (`lap`) tiene:

| Campo | Tipo | Notas |
|---|---|---|
| `id` | UUID | Lo genera el móvil; es la clave de idempotencia |
| `pilot_id` | texto | Uno de los 6 pilotos |
| `track_id` | texto | Uno de los 5 circuitos |
| `lap_ms` | entero | Duración de la vuelta en milisegundos |
| `recorded_at` | fecha UTC | Momento en que se corrió, según el móvil |
| `server_updated_at` | fecha UTC | La asigna el servidor; se usa para sincronizar |

En SQLite se añade `sync_status`: `pending`, `synced` o `rejected`.

## 4. Backend (`backend/`)

### `src/presentation/` (HTTP)

| Endpoint | Comportamiento |
|---|---|
| `POST /laps` | Registra una vuelta. `201` si es nueva, `200` si el `id` ya existía (no se duplica ni se modifica), `422` si es inválida |
| `POST /sync/batch` | Recibe las vueltas pendientes y responde un resultado por vuelta: `created`, `duplicate` o `rejected` (con motivo). Una vuelta inválida no cancela las demás |
| `GET /leaderboard?track_id=...&updated_after=...` | Clasificación del circuito y `server_time` para la siguiente sincronización |

### `src/business/` (reglas)

- `RaceService` y el trait `RaceRepository`.
- Una vuelta es válida si `lap_ms >= 40000` y el piloto y el circuito existen. El mínimo evita trampas y datos corruptos.
- No puede haber dos vueltas con el mismo `id`.
- La clasificación toma **la mejor vuelta de cada piloto en cada circuito**, ordenada de menor a mayor tiempo. En caso de empate, gana la que tenga `recorded_at` más antiguo.
- Puntos por posición: 25, 18, 15, 12, 10, 8, 6, 4, 2 y 1.
- `updated_after` es opcional. Las posiciones y los puntos se calculan con **todas** las vueltas; el filtro solo limita las filas que se devuelven, que son las que cambiaron (tiempo, posición o puntos). Explica cómo se detecta ese cambio.
- Prohibido importar `axum` o `sqlx` en esta capa.

### `src/persistence/` (datos)

- `PgRaceRepository` implementa `RaceRepository` con PostgreSQL.
- El `id` es clave primaria, para que la idempotencia se cumpla también con peticiones simultáneas.

### Pruebas

`cargo test` debe pasar **sin PostgreSQL**, usando un repositorio en memoria. Como mínimo debe cubrir:

- vuelta de 39999 ms rechazada y de 40000 ms aceptada;
- el mismo `id` enviado dos veces;
- orden, desempate y puntos, incluido un piloto en posición 11 o posterior (0 puntos);
- un lote con vueltas válidas, duplicadas e inválidas.

## 5. App móvil (`mobile/`)

### Pantallas

1. **Selección:** piloto y circuito.
2. **Carrera:** pista 3D, carro-trineo, joystick virtual (dirección y aceleración), cronómetro y botón **Iniciar / Registrar vuelta**.
3. **Clasificación:** por circuito, con el estado de sincronización de cada vuelta y el botón **Sincronizar**.

### Offline-first

- Cada vuelta se guarda al instante en SQLite con un UUID y `sync_status = 'pending'`, haya o no conexión.
- La clasificación **siempre se lee primero de SQLite**.
- **Sincronizar** envía las pendientes a `POST /sync/batch`, marca como `synced` las creadas o duplicadas y como `rejected` las inválidas, y después descarga los cambios con `updated_after`.
- Si la red falla, las vueltas siguen en `pending` y se puede reintentar sin duplicarlas.
- La dirección del servidor debe ser configurable (emulador o teléfono físico).

## 6. Contenido del juego

### Vehículo

Todos usan una moto de nieve roja de estilo dibujo animado (dos esquís, oruga, escape cromado y faros), modelada en Blender (`arte/modelos.py`) y exportada a `mobile/assets/models/`. Comparten el modelo; solo cambian el piloto y el color de la carrocería.

### Pilotos

| Piloto | Personaje | Color |
|---|---|---|
| Nico Escarcha | Chico | Turquesa |
| Luna Boreal | Zorra ártica | Naranja |
| Teo Jengibre | Pingüino | Rojo |
| Mila Canela | Osa | Morado |
| Bruno Ventisca | Yeti | Verde oliva |
| Sofi Estrella | Coneja | Dorado |

El jugador puede correr con cualquiera de los 6. Los rivales controlados por la máquina son opcionales.

### Circuitos

1. Aldea Nevada
2. Bosque de Pinos
3. Lago Congelado
4. Fábrica de Juguetes
5. Montaña Aurora

Cada circuito debe tener un recorrido distinto, con salida, meta y puntos de control para que no se puedan acortar las vueltas. Una vuelta normal debe durar más de 40 segundos.

## 7. Entregables

- Árbol de carpetas de `backend/` y `mobile/`, y `docker-compose.yml`.
- Código completo, con comentarios que expliquen **por qué cada regla vive en su capa**.
- `README.md`: requisitos, instalación, ejecución y pruebas.
- `arquitectura.md` con diagramas Mermaid: capas, modelo de datos y secuencia de sincronización.
- Guion de la demo (sección 8).

## 8. Guion de demo en clase

| Paso | Acción | Resultado esperado |
|---|---|---|
| 1 | Activar el modo avión y registrar 2 vueltas | Aparecen al instante como `pending` |
| 2 | Reconectar y pulsar **Sincronizar** | Pasan a `synced` y salen en la clasificación |
| 3 | Reenviar el mismo lote (petición de ejemplo en el README) | Responde `duplicate` y no hay filas nuevas |
| 4 | Enviar una vuelta de 1000 ms a `POST /laps` | Responde `422` y no se guarda |

## 9. Orden de trabajo

1. Capa de negocio y sus pruebas.
2. Persistencia, API y Docker Compose.
3. App: SQLite, sincronización y clasificación.
4. Carrera 3D: carro, joystick y circuitos.
5. Documentación y ensayo de la demo.

Al terminar cada paso, compila y ejecuta las pruebas antes de continuar, e indica claramente lo que no se haya podido verificar.
