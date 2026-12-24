//! CAPA DE PERSISTENCIA: traduce el puerto `RaceRepository` a SQL.
//! Aquí no hay reglas de juego; solo la garantía de unicidad del id, porque
//! la base de datos es la única que puede asegurarla ante concurrencia.

use sqlx::{PgPool, Row, postgres::PgRow};

use crate::business::{Lap, RaceRepository, RepoError};

const SCHEMA: &str = "
CREATE TABLE IF NOT EXISTS laps (
    id                UUID PRIMARY KEY,
    pilot_id          TEXT        NOT NULL,
    track_id          TEXT        NOT NULL,
    lap_ms            BIGINT      NOT NULL,
    recorded_at       TIMESTAMPTZ NOT NULL,
    server_updated_at TIMESTAMPTZ NOT NULL
);
CREATE INDEX IF NOT EXISTS laps_track_idx ON laps (track_id);
";

pub struct PgRaceRepository {
    pool: PgPool,
}

impl PgRaceRepository {
    pub async fn connect(url: &str) -> Result<Self, sqlx::Error> {
        let pool = PgPool::connect(url).await?;
        sqlx::raw_sql(SCHEMA).execute(&pool).await?;
        Ok(Self { pool })
    }
}

fn db(e: sqlx::Error) -> RepoError {
    RepoError(e.to_string())
}

fn to_lap(row: &PgRow) -> Result<Lap, sqlx::Error> {
    Ok(Lap {
        id: row.try_get("id")?,
        pilot_id: row.try_get("pilot_id")?,
        track_id: row.try_get("track_id")?,
        lap_ms: row.try_get("lap_ms")?,
        recorded_at: row.try_get("recorded_at")?,
        server_updated_at: row.try_get("server_updated_at")?,
    })
}

impl RaceRepository for PgRaceRepository {
    async fn insert_if_absent(&self, lap: &Lap) -> Result<bool, RepoError> {
        let done = sqlx::query(
            "INSERT INTO laps (id, pilot_id, track_id, lap_ms, recorded_at, server_updated_at)
             VALUES ($1, $2, $3, $4, $5, $6) ON CONFLICT (id) DO NOTHING",
        )
        .bind(lap.id)
        .bind(&lap.pilot_id)
        .bind(&lap.track_id)
        .bind(lap.lap_ms)
        .bind(lap.recorded_at)
        .bind(lap.server_updated_at)
        .execute(&self.pool)
        .await
        .map_err(db)?;
        Ok(done.rows_affected() == 1)
    }

    async fn laps_by_track(&self, track_id: &str) -> Result<Vec<Lap>, RepoError> {
        let rows = sqlx::query("SELECT * FROM laps WHERE track_id = $1")
            .bind(track_id)
            .fetch_all(&self.pool)
            .await
            .map_err(db)?;
        rows.iter().map(to_lap).collect::<Result<_, _>>().map_err(db)
    }
}
