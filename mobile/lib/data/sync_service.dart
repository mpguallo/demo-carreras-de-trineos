import 'dart:convert';

import 'package:http/http.dart' as http;

import 'catalog.dart';
import 'local_db.dart';
import 'models.dart';

class SyncResult {
  const SyncResult(this.sent, this.rejected);
  final int sent;
  final int rejected;
}

/// Envía las vueltas pendientes y descarga los cambios.
/// Se puede repetir sin riesgo: el servidor ignora un `id` que ya tiene.
class SyncService {
  SyncService(this.db, {http.Client? client}) : _client = client ?? http.Client();

  final LocalDb db;
  final http.Client _client;
  static const _timeout = Duration(seconds: 10);

  Future<SyncResult> sync(String serverUrl) async {
    final base = serverUrl.trim().replaceAll(RegExp(r'/+$'), '');
    if (await db.meta('synced_server') != base) {
      await db.forgetServerData();
      await db.setMeta('synced_server', base);
    }
    final result = await _push(base);
    await _pull(base);
    return result;
  }

  Future<SyncResult> _push(String base) async {
    final pending = await db.laps(status: SyncStatus.pending);
    if (pending.isEmpty) return const SyncResult(0, 0);
    final response = await _client
        .post(
          Uri.parse('$base/sync/batch'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'laps': pending.map((l) => l.toJson()).toList()}),
        )
        .timeout(_timeout);
    final body = _decode(response);
    var sent = 0, rejected = 0;
    for (final item in (body['results'] as List).cast<Map<String, dynamic>>()) {
      final ok = item['status'] == 'created' || item['status'] == 'duplicate';
      ok ? sent++ : rejected++;
      await db.setStatus(item['id'] as String, ok ? SyncStatus.synced : SyncStatus.rejected, reason: item['reason'] as String?);
    }
    return SyncResult(sent, rejected);
  }

  Future<void> _pull(String base) async {
    for (final track in tracks) {
      final cursor = await db.meta('cursor:${track.id}');
      final uri = Uri.parse('$base/leaderboard').replace(
        queryParameters: {'track_id': track.id, 'updated_after': ?cursor},
      );
      final body = _decode(await _client.get(uri).timeout(_timeout));
      await db.saveRanking(track.id, (body['entries'] as List).cast<Map<String, dynamic>>());
      // El cursor avanza solo después de guardar las filas.
      await db.setMeta('cursor:${track.id}', body['server_time'] as String);
    }
  }

  Map<String, dynamic> _decode(http.Response r) {
    if (r.statusCode != 200) throw http.ClientException('El servidor respondió ${r.statusCode}', r.request?.url);
    return jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, dynamic>;
  }
}
