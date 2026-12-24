//! Repositorio en memoria: permite `cargo test` sin PostgreSQL.

use std::sync::Mutex;

use super::{Lap, RaceRepository, RepoError};

#[derive(Default)]
pub struct MemoryRepository {
    laps: Mutex<Vec<Lap>>,
}

impl RaceRepository for MemoryRepository {
    async fn insert_if_absent(&self, lap: &Lap) -> Result<bool, RepoError> {
        let mut laps = self.laps.lock().unwrap();
        if laps.iter().any(|l| l.id == lap.id) {
            return Ok(false);
        }
        laps.push(lap.clone());
        Ok(true)
    }

    async fn laps_by_track(&self, track_id: &str) -> Result<Vec<Lap>, RepoError> {
        let laps = self.laps.lock().unwrap();
        Ok(laps.iter().filter(|l| l.track_id == track_id).cloned().collect())
    }
}
