/// Estado de sincronización de una vuelta guardada en el teléfono.
enum SyncStatus { pending, synced, rejected }

class Lap {
  const Lap({
    required this.id,
    required this.pilotId,
    required this.trackId,
    required this.lapMs,
    required this.recordedAt,
    this.status = SyncStatus.pending,
    this.reason,
  });

  final String id;
  final String pilotId;
  final String trackId;
  final int lapMs;
  final DateTime recordedAt;
  final SyncStatus status;
  final String? reason;

  /// Cuerpo que entiende el backend.
  Map<String, Object> toJson() => {
        'id': id,
        'pilot_id': pilotId,
        'track_id': trackId,
        'lap_ms': lapMs,
        'recorded_at': recordedAt.toUtc().toIso8601String(),
      };

  Map<String, Object?> toRow() => {...toJson(), 'sync_status': status.name, 'reason': reason};

  factory Lap.fromRow(Map<String, Object?> r) => Lap(
        id: r['id'] as String,
        pilotId: r['pilot_id'] as String,
        trackId: r['track_id'] as String,
        lapMs: r['lap_ms'] as int,
        recordedAt: DateTime.parse(r['recorded_at'] as String),
        status: SyncStatus.values.byName(r['sync_status'] as String),
        reason: r['reason'] as String?,
      );
}

class RankingRow {
  const RankingRow(this.position, this.points, this.lap);
  final int position;
  final int points;
  final Lap lap;
}

const _points = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1];

/// Clasificación que se muestra sin conexión. Repite la regla del servidor
/// (mejor vuelta por piloto, empate para quien corrió antes) solo para
/// pintar la pantalla; la clasificación oficial es la del backend.
List<RankingRow> rankLaps(Iterable<Lap> laps) {
  int compare(Lap a, Lap b) {
    final byTime = a.lapMs.compareTo(b.lapMs);
    if (byTime != 0) return byTime;
    final byDate = a.recordedAt.compareTo(b.recordedAt);
    return byDate != 0 ? byDate : a.id.compareTo(b.id);
  }

  final best = <String, Lap>{};
  for (final lap in laps.where((l) => l.status != SyncStatus.rejected)) {
    final current = best[lap.pilotId];
    if (current == null || compare(lap, current) < 0) best[lap.pilotId] = lap;
  }
  final ordered = best.values.toList()..sort(compare);
  return [
    for (var i = 0; i < ordered.length; i++) RankingRow(i + 1, i < _points.length ? _points[i] : 0, ordered[i]),
  ];
}

String formatLap(int ms) {
  final minutes = ms ~/ 60000;
  final seconds = (ms % 60000) ~/ 1000;
  final millis = ms % 1000;
  return '$minutes:${seconds.toString().padLeft(2, '0')}.${millis.toString().padLeft(3, '0')}';
}
