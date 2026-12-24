use chrono::{DateTime, Utc};
use serde::{Deserialize, Serialize};
use uuid::Uuid;

/// Vuelta tal como la envía el móvil.
#[derive(Debug, Clone, Deserialize)]
pub struct NewLap {
    pub id: Uuid,
    pub pilot_id: String,
    pub track_id: String,
    pub lap_ms: i64,
    pub recorded_at: DateTime<Utc>,
}

/// Vuelta ya aceptada por el servidor.
#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct Lap {
    pub id: Uuid,
    pub pilot_id: String,
    pub track_id: String,
    pub lap_ms: i64,
    pub recorded_at: DateTime<Utc>,
    /// La asigna el servidor: los relojes de los teléfonos no son de fiar.
    pub server_updated_at: DateTime<Utc>,
}

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct LeaderboardEntry {
    pub position: u32,
    pub pilot_id: String,
    pub lap_id: Uuid,
    pub lap_ms: i64,
    pub points: u32,
    pub recorded_at: DateTime<Utc>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "lowercase")]
pub enum Outcome {
    Created,
    Duplicate,
}

#[derive(Debug)]
pub enum RaceError {
    LapTooShort(i64),
    UnknownPilot(String),
    UnknownTrack(String),
    Repository(String),
}

impl std::fmt::Display for RaceError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::LapTooShort(ms) => write!(f, "lap_ms={ms} es menor que el mínimo válido"),
            Self::UnknownPilot(p) => write!(f, "piloto desconocido: {p}"),
            Self::UnknownTrack(t) => write!(f, "circuito desconocido: {t}"),
            Self::Repository(e) => write!(f, "error de almacenamiento: {e}"),
        }
    }
}
