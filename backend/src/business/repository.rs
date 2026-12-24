use std::future::Future;

use super::model::Lap;

#[derive(Debug)]
pub struct RepoError(pub String);

/// Puerto de persistencia. El negocio declara QUÉ necesita guardar y leer;
/// la capa de persistencia decide CÓMO.
pub trait RaceRepository: Send + Sync + 'static {
    /// Inserta solo si el id no existe. Debe ser atómico: así la regla de
    /// "no duplicar" se cumple también con peticiones simultáneas.
    /// Devuelve `true` si se insertó.
    fn insert_if_absent(&self, lap: &Lap) -> impl Future<Output = Result<bool, RepoError>> + Send;

    fn laps_by_track(&self, track_id: &str) -> impl Future<Output = Result<Vec<Lap>, RepoError>> + Send;
}
