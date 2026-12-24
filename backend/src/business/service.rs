use std::collections::HashMap;

use chrono::{DateTime, Duration, SubsecRound, Utc};

use super::{
    catalog::{PILOTS, TRACKS},
    model::{Lap, LeaderboardEntry, NewLap, Outcome, RaceError},
    repository::{RaceRepository, RepoError},
};

/// Ninguna vuelta real baja de 40 s: menos es trampa o dato corrupto.
pub const MIN_LAP_MS: i64 = 40_000;
/// Puntos estilo F1 para las diez primeras posiciones.
const POINTS: [u32; 10] = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1];
/// Margen del cursor de sincronización: cubre una escritura que todavía no
/// era visible al leer. Repetir una fila no daña, porque el móvil reemplaza.
const CURSOR_OVERLAP_SECS: i64 = 5;

pub struct Leaderboard {
    pub entries: Vec<LeaderboardEntry>,
    /// Valor que el cliente debe enviar como `updated_after` la próxima vez.
    pub server_time: DateTime<Utc>,
}

pub struct RaceService<R> {
    repo: R,
}

impl<R: RaceRepository> RaceService<R> {
    pub fn new(repo: R) -> Self {
        Self { repo }
    }

    pub async fn register(&self, lap: NewLap) -> Result<Outcome, RaceError> {
        self.register_at(lap, Utc::now()).await
    }

    /// Igual que `register`, con el reloj como parámetro para poder probarlo.
    pub async fn register_at(&self, lap: NewLap, now: DateTime<Utc>) -> Result<Outcome, RaceError> {
        if lap.lap_ms < MIN_LAP_MS {
            return Err(RaceError::LapTooShort(lap.lap_ms));
        }
        if !PILOTS.contains(&lap.pilot_id.as_str()) {
            return Err(RaceError::UnknownPilot(lap.pilot_id));
        }
        if !TRACKS.contains(&lap.track_id.as_str()) {
            return Err(RaceError::UnknownTrack(lap.track_id));
        }
        let stored = Lap {
            id: lap.id,
            pilot_id: lap.pilot_id,
            track_id: lap.track_id,
            lap_ms: lap.lap_ms,
            // PostgreSQL guarda microsegundos; recortamos para comparar igual.
            recorded_at: lap.recorded_at.trunc_subsecs(6),
            server_updated_at: now.trunc_subsecs(6),
        };
        let inserted = self.repo.insert_if_absent(&stored).await.map_err(storage)?;
        Ok(if inserted { Outcome::Created } else { Outcome::Duplicate })
    }

    /// Posiciones y puntos se calculan siempre con TODAS las vueltas.
    /// `updated_after` solo filtra las filas devueltas: se calcula también la
    /// clasificación que había en ese instante y se devuelven las que cambiaron.
    pub async fn leaderboard(
        &self,
        track_id: &str,
        updated_after: Option<DateTime<Utc>>,
    ) -> Result<Leaderboard, RaceError> {
        if !TRACKS.contains(&track_id) {
            return Err(RaceError::UnknownTrack(track_id.to_string()));
        }
        let server_time = Utc::now() - Duration::seconds(CURSOR_OVERLAP_SECS);
        let laps = self.repo.laps_by_track(track_id).await.map_err(storage)?;
        let mut entries = rank(laps.iter());
        if let Some(since) = updated_after {
            let before = rank(laps.iter().filter(|l| l.server_updated_at <= since));
            entries.retain(|e| !before.contains(e));
        }
        Ok(Leaderboard { entries, server_time })
    }
}

fn storage(e: RepoError) -> RaceError {
    RaceError::Repository(e.0)
}

/// Mejor vuelta de cada piloto, de menor a mayor; en empate gana quien corrió antes.
fn rank<'a>(laps: impl Iterator<Item = &'a Lap>) -> Vec<LeaderboardEntry> {
    let key = |l: &Lap| (l.lap_ms, l.recorded_at, l.id);
    let mut best: HashMap<&str, &Lap> = HashMap::new();
    for lap in laps {
        let current = best.entry(lap.pilot_id.as_str()).or_insert(lap);
        if key(lap) < key(current) {
            *current = lap;
        }
    }
    let mut ordered: Vec<&Lap> = best.into_values().collect();
    ordered.sort_by_key(|l| key(l));
    ordered
        .into_iter()
        .enumerate()
        .map(|(i, l)| LeaderboardEntry {
            position: i as u32 + 1,
            pilot_id: l.pilot_id.clone(),
            lap_id: l.id,
            lap_ms: l.lap_ms,
            points: points_for(i),
            recorded_at: l.recorded_at,
        })
        .collect()
}

pub(super) fn points_for(index: usize) -> u32 {
    POINTS.get(index).copied().unwrap_or(0)
}
