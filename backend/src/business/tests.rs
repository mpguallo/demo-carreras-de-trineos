use chrono::{DateTime, Duration, TimeZone, Utc};
use uuid::Uuid;

use super::{memory::MemoryRepository, service::points_for, *};

fn service() -> RaceService<MemoryRepository> {
    RaceService::new(MemoryRepository::default())
}

fn at(secs: i64) -> DateTime<Utc> {
    Utc.with_ymd_and_hms(2026, 1, 1, 0, 0, 0).unwrap() + Duration::seconds(secs)
}

fn lap(pilot: &str, ms: i64) -> NewLap {
    NewLap {
        id: Uuid::new_v4(),
        pilot_id: pilot.into(),
        track_id: "aldea".into(),
        lap_ms: ms,
        recorded_at: at(0),
    }
}

#[tokio::test]
async fn minimum_lap_time() {
    let s = service();
    assert!(matches!(s.register(lap("nico", 39_999)).await, Err(RaceError::LapTooShort(39_999))));
    assert_eq!(s.register(lap("nico", 40_000)).await.unwrap(), Outcome::Created);
}

#[tokio::test]
async fn unknown_pilot_and_track_are_rejected() {
    let s = service();
    assert!(matches!(s.register(lap("nadie", 50_000)).await, Err(RaceError::UnknownPilot(_))));
    let mut wrong = lap("nico", 50_000);
    wrong.track_id = "luna".into();
    assert!(matches!(s.register(wrong).await, Err(RaceError::UnknownTrack(_))));
}

#[tokio::test]
async fn same_id_is_stored_once_and_not_modified() {
    let s = service();
    let first = lap("nico", 50_000);
    let mut again = first.clone();
    again.lap_ms = 41_000;
    assert_eq!(s.register(first).await.unwrap(), Outcome::Created);
    assert_eq!(s.register(again).await.unwrap(), Outcome::Duplicate);
    let board = s.leaderboard("aldea", None).await.unwrap().entries;
    assert_eq!(board.len(), 1);
    assert_eq!(board[0].lap_ms, 50_000);
}

#[tokio::test]
async fn best_lap_per_pilot_order_tiebreak_and_points() {
    let s = service();
    s.register(lap("nico", 60_000)).await.unwrap();
    s.register(lap("nico", 45_000)).await.unwrap();
    let mut late = lap("teo", 50_000);
    late.recorded_at = at(100);
    s.register(late).await.unwrap();
    s.register(lap("luna", 50_000)).await.unwrap();
    let board = s.leaderboard("aldea", None).await.unwrap().entries;
    let got: Vec<_> = board.iter().map(|e| (e.pilot_id.as_str(), e.position, e.points)).collect();
    assert_eq!(got, [("nico", 1, 25), ("luna", 2, 18), ("teo", 3, 15)]);
}

#[test]
fn only_the_first_ten_positions_score() {
    // Solo hay 6 pilotos, así que la posición 11 se prueba en la regla de puntos.
    let points: Vec<u32> = (0..12).map(points_for).collect();
    assert_eq!(points, [25, 18, 15, 12, 10, 8, 6, 4, 2, 1, 0, 0]);
}

#[tokio::test]
async fn updated_after_returns_only_rows_that_changed() {
    let s = service();
    s.register_at(lap("nico", 45_000), at(1)).await.unwrap();
    s.register_at(lap("luna", 50_000), at(2)).await.unwrap();
    // Teo entra segundo: cambian Teo (nuevo) y Luna (baja), no Nico.
    s.register_at(lap("teo", 47_000), at(10)).await.unwrap();
    let changed = s.leaderboard("aldea", Some(at(5))).await.unwrap().entries;
    let got: Vec<_> = changed.iter().map(|e| (e.pilot_id.as_str(), e.position)).collect();
    assert_eq!(got, [("teo", 2), ("luna", 3)]);
    assert!(s.leaderboard("aldea", Some(at(10))).await.unwrap().entries.is_empty());
}
