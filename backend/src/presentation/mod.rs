//! CAPA DE PRESENTACIÓN: HTTP y JSON.
//! Solo traduce peticiones a llamadas del servicio y resultados a códigos HTTP.
//! No decide qué es una vuelta válida.

use std::sync::Arc;

use axum::{
    Json, Router,
    extract::{Query, State},
    http::StatusCode,
    routing::{get, post},
};
use chrono::{DateTime, Utc};
use serde::Deserialize;
use serde_json::{Value, json};
use tower_http::cors::CorsLayer;

use crate::business::{NewLap, Outcome, RaceError, RaceRepository, RaceService};

type Reply = (StatusCode, Json<Value>);

pub fn router<R: RaceRepository>(service: RaceService<R>) -> Router {
    Router::new()
        .route("/laps", post(post_lap::<R>))
        .route("/sync/batch", post(post_batch::<R>))
        .route("/leaderboard", get(get_leaderboard::<R>))
        // La app en el navegador se sirve desde otro puerto y necesita CORS.
        // Abierto a cualquier origen: válido solo para la demo local.
        .layer(CorsLayer::permissive())
        .with_state(Arc::new(service))
}

fn error_reply(e: RaceError, not_found: bool) -> Reply {
    let (status, message) = match &e {
        RaceError::Repository(detail) => {
            eprintln!("repositorio: {detail}");
            // El detalle interno no se envía al cliente.
            (StatusCode::INTERNAL_SERVER_ERROR, "error interno".to_string())
        }
        RaceError::UnknownTrack(_) if not_found => (StatusCode::NOT_FOUND, e.to_string()),
        _ => (StatusCode::UNPROCESSABLE_ENTITY, e.to_string()),
    };
    (status, Json(json!({ "error": message })))
}

async fn post_lap<R: RaceRepository>(
    State(service): State<Arc<RaceService<R>>>,
    Json(lap): Json<NewLap>,
) -> Reply {
    let id = lap.id;
    match service.register(lap).await {
        Ok(outcome) => {
            let status = match outcome {
                Outcome::Created => StatusCode::CREATED,
                Outcome::Duplicate => StatusCode::OK,
            };
            (status, Json(json!({ "id": id, "status": outcome })))
        }
        Err(e) => error_reply(e, false),
    }
}

#[derive(Deserialize)]
struct Batch {
    // Se reciben como JSON genérico para que una vuelta mal formada
    // no invalide el lote completo.
    laps: Vec<Value>,
}

async fn post_batch<R: RaceRepository>(
    State(service): State<Arc<RaceService<R>>>,
    Json(batch): Json<Batch>,
) -> Reply {
    let mut results = Vec::with_capacity(batch.laps.len());
    for raw in batch.laps {
        let id = raw.get("id").cloned().unwrap_or(Value::Null);
        let lap: NewLap = match serde_json::from_value(raw) {
            Ok(lap) => lap,
            Err(e) => {
                results.push(json!({ "id": id, "status": "rejected", "reason": e.to_string() }));
                continue;
            }
        };
        match service.register(lap).await {
            Ok(outcome) => results.push(json!({ "id": id, "status": outcome })),
            // Fallo del servidor: se aborta y el móvil reintenta (es idempotente).
            Err(e @ RaceError::Repository(_)) => return error_reply(e, false),
            Err(e) => results.push(json!({ "id": id, "status": "rejected", "reason": e.to_string() })),
        }
    }
    (StatusCode::OK, Json(json!({ "results": results })))
}

#[derive(Deserialize)]
struct LeaderboardQuery {
    track_id: String,
    updated_after: Option<DateTime<Utc>>,
}

async fn get_leaderboard<R: RaceRepository>(
    State(service): State<Arc<RaceService<R>>>,
    Query(q): Query<LeaderboardQuery>,
) -> Reply {
    match service.leaderboard(&q.track_id, q.updated_after).await {
        Ok(board) => (
            StatusCode::OK,
            Json(json!({
                "track_id": q.track_id,
                "server_time": board.server_time,
                "entries": board.entries,
            })),
        ),
        Err(e) => error_reply(e, true),
    }
}
