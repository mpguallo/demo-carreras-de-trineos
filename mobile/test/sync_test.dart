import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';
import 'package:trineos/data/local_db.dart';
import 'package:trineos/data/models.dart';
import 'package:trineos/data/sync_service.dart';

Lap lap(String id, String pilot, int ms, {int second = 0}) => Lap(
    id: id, pilotId: pilot, trackId: 'aldea', lapMs: ms, recordedAt: DateTime.utc(2026, 1, 1, 0, 0, second));

void main() {
  sqfliteFfiInit();
  late LocalDb db;
  setUp(() async => db = await LocalDb.open(factory: databaseFactoryFfi, path: inMemoryDatabasePath));
  tearDown(() => db.close());

  test('clasificación: mejor vuelta, empate y puntos; ignora rechazadas', () {
    final rows = rankLaps([
      lap('1', 'nico', 60000),
      lap('2', 'nico', 45000),
      lap('3', 'teo', 50000, second: 9),
      lap('4', 'luna', 50000),
      Lap(id: '5', pilotId: 'mila', trackId: 'aldea', lapMs: 1, recordedAt: DateTime.utc(2026), status: SyncStatus.rejected),
    ]);
    expect([for (final r in rows) (r.lap.pilotId, r.points)], [('nico', 25), ('luna', 18), ('teo', 15)]);
  });

  test('sin red las vueltas siguen pendientes', () async {
    await db.insertLap(lap('a', 'nico', 45000));
    final offline = SyncService(db, client: MockClient((_) async => throw http.ClientException('sin red')));
    await expectLater(offline.sync('http://x'), throwsA(isA<http.ClientException>()));
    expect((await db.laps(status: SyncStatus.pending)).length, 1);
  });

  test('sincroniza, marca estados, descarga cambios y usa el cursor', () async {
    await db.insertLap(lap('a', 'nico', 45000));
    await db.insertLap(lap('b', 'luna', 100));
    var posts = 0;
    final cursors = <String?>[];
    final server = MockClient((request) async {
      if (request.method == 'POST') {
        posts++;
        final sent = (jsonDecode(request.body)['laps'] as List).cast<Map<String, dynamic>>();
        return http.Response(
            jsonEncode({
              'results': [
                for (final l in sent)
                  {'id': l['id'], 'status': (l['lap_ms'] as int) < 40000 ? 'rejected' : 'created', 'reason': null}
              ]
            }),
            200);
      }
      final track = request.url.queryParameters['track_id'];
      final cursor = request.url.queryParameters['updated_after'];
      if (track == 'aldea') cursors.add(cursor);
      return http.Response(
          jsonEncode({
            'server_time': '2026-01-01T00:00:10Z',
            'entries': [
              if (track == 'aldea' && cursor == null)
                {'pilot_id': 'teo', 'lap_id': 'z', 'lap_ms': 41000, 'recorded_at': '2026-01-01T00:00:00Z'}
            ]
          }),
          200);
    });
    final sync = SyncService(db, client: server);
    final result = await sync.sync('http://x/');
    expect((result.sent, result.rejected), (1, 1));
    await sync.sync('http://x');
    expect(posts, 1, reason: 'ya no quedan pendientes');
    expect(cursors, [null, '2026-01-01T00:00:10Z']);
    final rows = rankLaps(await db.rankingSource('aldea'));
    expect([for (final r in rows) r.lap.pilotId], ['teo', 'nico']);
  });
}

