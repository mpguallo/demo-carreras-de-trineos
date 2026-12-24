import 'package:flutter/material.dart';

import '../data/catalog.dart';
import '../data/local_db.dart';
import '../data/models.dart';
import '../data/sync_service.dart';
import 'game_style.dart';

class LeaderboardScreen extends StatefulWidget {
  const LeaderboardScreen({super.key, required this.db, required this.initialTrack, required this.defaultServer, this.sync});
  final LocalDb db;
  final TrackInfo initialTrack;
  final String defaultServer;
  final SyncService? sync;

  @override
  State<LeaderboardScreen> createState() => _LeaderboardScreenState();
}

class _LeaderboardScreenState extends State<LeaderboardScreen> {
  late var track = widget.initialTrack;
  late final sync = widget.sync ?? SyncService(widget.db);
  final server = TextEditingController();
  List<RankingRow> ranking = [];
  List<Lap> laps = [];
  var syncing = false;

  @override
  void initState() {
    super.initState();
    widget.db.meta('server').then((v) => server.text = v ?? widget.defaultServer);
    _reload();
  }

  @override
  void dispose() {
    server.dispose();
    super.dispose();
  }

  /// Siempre se lee de SQLite; la red solo actualiza esa copia.
  Future<void> _reload() async {
    final source = await widget.db.rankingSource(track.id);
    final mine = await widget.db.laps(trackId: track.id);
    if (!mounted) return;
    setState(() {
      ranking = rankLaps(source);
      laps = mine;
    });
  }

  Future<void> _sync() async {
    setState(() => syncing = true);
    final messenger = ScaffoldMessenger.of(context);
    String message;
    try {
      await widget.db.setMeta('server', server.text.trim());
      final r = await sync.sync(server.text);
      message = 'Sincronizado: ${r.sent} enviadas, ${r.rejected} rechazadas';
    } catch (e) {
      message = 'Sin conexión con el servidor. Las vueltas siguen pendientes.\n$e';
    }
    await _reload();
    if (!mounted) return;
    setState(() => syncing = false);
    messenger.showSnackBar(SnackBar(content: Text(message)));
  }

  static const _statusText = {SyncStatus.pending: 'pendiente', SyncStatus.synced: 'sincronizada', SyncStatus.rejected: 'rechazada'};
  static const _statusIcon = {SyncStatus.pending: Icons.schedule, SyncStatus.synced: Icons.cloud_done, SyncStatus.rejected: Icons.error};
  var showServer = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: GameBackground(
        child: SafeArea(
          child: Column(children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(8, 4, 8, 4),
              child: Row(children: [
                const BackButton(),
                const Expanded(child: Center(child: OutlinedTitle('CLASIFICACIÓN', size: 34, color: accent))),
                IconButton(
                  tooltip: 'Servidor',
                  onPressed: () => setState(() => showServer = !showServer),
                  icon: const Icon(Icons.settings),
                ),
              ]),
            ),
            Expanded(
              child: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 760),
                  child: ListView(padding: const EdgeInsets.fromLTRB(16, 4, 16, 16), children: [
                    Wrap(alignment: WrapAlignment.center, spacing: 8, runSpacing: 8, children: [
                      for (final t in tracks)
                        ChoiceChip(
                          label: Text(t.name),
                          selected: t == track,
                          selectedColor: accent,
                          labelStyle: TextStyle(fontWeight: FontWeight.w800, color: t == track ? navy : Colors.white),
                          showCheckmark: false,
                          onSelected: (_) {
                            track = t;
                            _reload();
                          },
                        ),
                    ]),
                    if (showServer)
                      Padding(
                        padding: const EdgeInsets.only(top: 12),
                        child: TextField(controller: server, decoration: const InputDecoration(labelText: 'Servidor'), keyboardType: TextInputType.url),
                      ),
                    const SizedBox(height: 18),
                    if (ranking.isEmpty) _empty() else _podium(),
                    for (final row in ranking.skip(3)) _row(row),
                    const SizedBox(height: 16),
                    Center(
                      child: FilledButton.icon(
                        style: FilledButton.styleFrom(
                          backgroundColor: const Color(0xFF1E9FB8),
                          foregroundColor: Colors.white,
                          side: const BorderSide(color: Colors.white, width: 3),
                          padding: const EdgeInsets.symmetric(horizontal: 30, vertical: 16),
                          textStyle: const TextStyle(fontSize: 17, fontWeight: FontWeight.w900),
                        ),
                        onPressed: syncing ? null : _sync,
                        icon: const Icon(Icons.sync),
                        label: Text(syncing ? 'Sincronizando…' : 'Sincronizar'),
                      ),
                    ),
                    if (laps.isNotEmpty) ...[
                      const SizedBox(height: 20),
                      const OutlinedTitle('Mis vueltas en este equipo', size: 20),
                      for (final lap in laps) _lap(lap),
                    ],
                  ]),
                ),
              ),
            ),
          ]),
        ),
      ),
    );
  }

  Widget _empty() => Container(
        padding: const EdgeInsets.all(24),
        decoration: BoxDecoration(color: panel, borderRadius: BorderRadius.circular(20), border: Border.all(color: Colors.white24, width: 2)),
        child: Column(children: [
          const Icon(Icons.emoji_events, size: 90, color: accent),
          const SizedBox(height: 8),
          Text('Aún no hay tiempos en ${track.name}', textAlign: TextAlign.center, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w900)),
          const SizedBox(height: 6),
          const Text('Termina una carrera y pulsa «Registrar vuelta» para aparecer aquí.', textAlign: TextAlign.center),
        ]),
      );

  /// Los tres mejores sobre sus escalones: segundo, primero y tercero.
  Widget _podium() {
    const places = [(1, 120.0, Color(0xFFC9D3E0)), (0, 156.0, Color(0xFFFFC928)), (2, 96.0, Color(0xFFD98A4E))];
    return Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
      for (final (i, height, medal) in places)
        Expanded(child: i < ranking.length ? _step(ranking[i], height, medal) : const SizedBox()),
    ]);
  }

  Widget _step(RankingRow row, double height, Color medal) {
    final pilot = pilotById(row.lap.pilotId);
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 5),
      child: Column(children: [
        Image.asset(pilot.portrait, height: 104, fit: BoxFit.contain),
        Text(pilot.name, textAlign: TextAlign.center, maxLines: 2, style: const TextStyle(fontWeight: FontWeight.w900)),
        const SizedBox(height: 4),
        Container(
          width: double.infinity,
          height: height,
          decoration: BoxDecoration(
            gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [medal, Color.lerp(medal, navy, 0.6)!]),
            borderRadius: const BorderRadius.vertical(top: Radius.circular(14)),
          ),
          child: FittedBox(
            fit: BoxFit.scaleDown,
            child: Padding(
              padding: const EdgeInsets.all(6),
              child: Column(children: [
                Text('${row.position}', style: const TextStyle(fontSize: 38, fontWeight: FontWeight.w900, color: navy)),
                Text(formatLap(row.lap.lapMs), style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w900, color: navy)),
                Text('${row.points} pts', style: const TextStyle(fontWeight: FontWeight.w800, color: navy)),
              ]),
            ),
          ),
        ),
      ]),
    );
  }

  Widget _row(RankingRow row) {
    final pilot = pilotById(row.lap.pilotId);
    return Card(
      color: panel,
      child: ListTile(
        leading: CircleAvatar(backgroundColor: pilot.color, child: Text('${row.position}')),
        title: Text(pilot.name, style: const TextStyle(fontWeight: FontWeight.w800)),
        subtitle: Text(formatLap(row.lap.lapMs)),
        trailing: Text('${row.points} pts'),
      ),
    );
  }

  Widget _lap(Lap lap) => Card(
        color: panel,
        child: ListTile(
          dense: true,
          leading: Icon(_statusIcon[lap.status], color: accent),
          title: Text('${pilotById(lap.pilotId).name} · ${formatLap(lap.lapMs)}'),
          subtitle: Text(lap.reason == null ? _statusText[lap.status]! : '${_statusText[lap.status]}: ${lap.reason}'),
        ),
      );
}
