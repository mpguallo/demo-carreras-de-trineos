//! Punto de entrada: une las tres capas (inyección de dependencias).

mod business;
mod persistence;
mod presentation;

use business::RaceService;
use persistence::PgRaceRepository;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let url = std::env::var("DATABASE_URL").map_err(|_| "falta DATABASE_URL")?;
    let addr = std::env::var("BIND_ADDR").unwrap_or_else(|_| "0.0.0.0:8080".into());
    let repo = PgRaceRepository::connect(&url).await?;
    let app = presentation::router(RaceService::new(repo));
    let listener = tokio::net::TcpListener::bind(&addr).await?;
    println!("escuchando en {addr}");
    axum::serve(listener, app)
        .with_graceful_shutdown(async {
            let _ = tokio::signal::ctrl_c().await;
        })
        .await?;
    Ok(())
}
