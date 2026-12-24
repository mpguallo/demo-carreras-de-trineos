//! CAPA DE NEGOCIO: reglas del juego.
//! No importa axum ni sqlx: las reglas deben valer igual si cambiamos el
//! protocolo (HTTP) o la base de datos, y así se prueban sin levantar nada.

mod catalog;
mod model;
mod repository;
mod service;

#[cfg(test)]
pub mod memory;
#[cfg(test)]
mod tests;

pub use model::{Lap, NewLap, Outcome, RaceError};
pub use repository::{RaceRepository, RepoError};
pub use service::RaceService;
