import 'package:sqflite/sqflite.dart';

import 'models.dart';

/// SQLite del teléfono: la fuente que la interfaz lee siempre primero.
class LocalDb {
  LocalDb._(this._db);
  final Database _db;

  static const defaultServer = String.fromEnvironment('SERVER_URL');

  static Future<LocalDb> open({DatabaseFactory? factory, String? path}) async {
    final f = factory ?? databaseFactory;
    final db = await f.openDatabase(
      path ?? '${await f.getDatabasesPath()}/trineos.db',
      options: OpenDatabaseOptions(
        version: 1,
        onCreate: (db, _) async {
          await db.execute('CREATE TABLE laps (id TEXT PRIMARY KEY, pilot_id TEXT NOT NULL, track_id TEXT NOT NULL, '
              'lap_ms INTEGER NOT NULL, recorded_at TEXT NOT NULL, sync_status TEXT NOT NULL, reason TEXT)');
          // Copia local de la clasificación del servidor: una fila por piloto y circuito.
          await db.execute('CREATE TABLE ranking_cache (track_id TEXT NOT NULL, pilot_id TEXT NOT NULL, lap_id TEXT NOT NULL, '
              'lap_ms INTEGER NOT NULL, recorded_at TEXT NOT NULL, PRIMARY KEY (track_id, pilot_id))');
          await db.execute('CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)');
        },
      ),
    );
    return LocalDb._(db);
  }

  Future<void> close() => _db.close();

  Future<void> insertLap(Lap lap) => _db.insert('laps', lap.toRow());

  Future<List<Lap>> laps({String? trackId, SyncStatus? status}) async {
    final where = [if (trackId != null) 'track_id = ?', if (status != null) 'sync_status = ?'];
    final rows = await _db.query(
      'laps',
      where: where.isEmpty ? null : where.join(' AND '),
      whereArgs: [?trackId, ?status?.name],
      orderBy: 'recorded_at DESC',
    );
    return rows.map(Lap.fromRow).toList();
  }

  Future<void> setStatus(String id, SyncStatus status, {String? reason}) =>
      _db.update('laps', {'sync_status': status.name, 'reason': reason}, where: 'id = ?', whereArgs: [id]);

  /// Vueltas para la clasificación: las del teléfono más las descargadas.
  Future<List<Lap>> rankingSource(String trackId) async {
    final cached = await _db.query('ranking_cache', where: 'track_id = ?', whereArgs: [trackId]);
    return [
      ...await laps(trackId: trackId),
      for (final r in cached) Lap.fromRow({...r, 'id': r['lap_id'], 'sync_status': 'synced'}),
    ];
  }

  Future<void> saveRanking(String trackId, List<Map<String, dynamic>> entries) async {
    final batch = _db.batch();
    for (final e in entries) {
      batch.insert(
        'ranking_cache',
        {
          'track_id': trackId,
          'pilot_id': e['pilot_id'],
          'lap_id': e['lap_id'],
          'lap_ms': e['lap_ms'],
          'recorded_at': e['recorded_at'],
        },
        conflictAlgorithm: ConflictAlgorithm.replace,
      );
    }
    await batch.commit(noResult: true);
  }

  Future<String?> meta(String key) async {
    final rows = await _db.query('meta', where: 'key = ?', whereArgs: [key]);
    return rows.isEmpty ? null : rows.first['value'] as String;
  }

  Future<void> setMeta(String key, String value) =>
      _db.insert('meta', {'key': key, 'value': value}, conflictAlgorithm: ConflictAlgorithm.replace);

  /// Al cambiar de servidor, los cursores y la copia anterior dejan de valer.
  Future<void> forgetServerData() async {
    await _db.delete('ranking_cache');
    await _db.delete('meta', where: "key LIKE 'cursor:%'");
  }
}
