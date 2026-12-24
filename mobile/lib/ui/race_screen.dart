import 'dart:math';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_scene/scene.dart' show SceneView;
import 'package:uuid/uuid.dart';

import '../audio/audio.dart';
import '../data/catalog.dart';
import '../data/garage.dart';
import '../data/local_db.dart';
import '../data/models.dart';
import '../game/daylight.dart';
import '../game/race.dart';
import '../game/race_scene.dart';
import '../game/rivals.dart';
import '../game/track.dart';
import 'celebration.dart';
import 'game_style.dart';
import 'joystick.dart';
import 'snowfall.dart';
import 'sound_button.dart';

enum _Phase { ready, counting, racing, finished, saved }

class RaceScreen extends StatefulWidget {
  const RaceScreen({super.key, required this.db, required this.pilot, required this.track, required this.garage});
  final LocalDb db;
  final Pilot pilot;
  final TrackInfo track;
  final Garage garage;

  @override
  State<RaceScreen> createState() => _RaceScreenState();
}

class _RaceScreenState extends State<RaceScreen> {
  late final race = Race(Track(widget.track));
  late final Future<RaceScene> loading =
      RaceScene.load(race, rivals, widget.pilot, widget.garage).then((s) => s..place(race, rivals, 0));
  late final rivals = Rivals(race.track, race.course, widget.pilot.id, [for (final p in pilots) p.id],
      seed: DateTime.now().millisecondsSinceEpoch);
  late final sky = ValueNotifier(Daylight.at(widget.garage.hour, 0).night);
  var countdown = 0.0;

  /// Segundos celebrando antes de enseñar el podio.
  var party = 0.0;
  static const _partyTime = 2.8;
  final hud = ValueNotifier(0);
  var phase = _Phase.ready;
  double steer = 0, throttle = 0;

  /// Teclas hundidas. Si la ventana pierde el foco el navegador no avisa que se
  /// soltaron, así que se olvidan.
  final keys = <LogicalKeyboardKey>{};
  late final AppLifecycleListener lifecycle;

  bool _onKey(KeyEvent event) {
    event is KeyUpEvent ? keys.remove(event.logicalKey) : keys.add(event.logicalKey);
    return false;
  }

  @override
  void initState() {
    super.initState();
    Audio.music('musica_carrera');
    HardwareKeyboard.instance.addHandler(_onKey);
    lifecycle = AppLifecycleListener(onStateChange: (_) {
      keys.clear();
      steer = throttle = 0;
    });
  }

  @override
  void dispose() {
    HardwareKeyboard.instance.removeHandler(_onKey);
    lifecycle.dispose();
    hud.dispose();
    sky.dispose();
    Audio.stopEngine();
    Audio.music('musica_menu');
    super.dispose();
  }

  void _tick(RaceScene scene, double dt) {
    double axis(LogicalKeyboardKey plus, LogicalKeyboardKey minus) =>
        (keys.contains(plus) ? 1.0 : 0.0) - (keys.contains(minus) ? 1.0 : 0.0);
    if (phase == _Phase.counting) {
      final before = countdown.ceil();
      countdown -= dt;
      if (countdown <= 0) {
        Audio.play('salida');
        setState(() => phase = _Phase.racing);
      } else if (countdown.ceil() < before) {
        Audio.play('cuenta');
      }
    }
    if (phase == _Phase.racing) {
      if (keys.contains(LogicalKeyboardKey.space)) race.useTurbo();
      final s = steer + axis(LogicalKeyboardKey.arrowRight, LogicalKeyboardKey.arrowLeft);
      final t = throttle + axis(LogicalKeyboardKey.arrowUp, LogicalKeyboardKey.arrowDown);
      race.update(min(dt, 0.05), s.clamp(-1.0, 1.0), t.clamp(-1.0, 1.0));
      rivals.update(min(dt, 0.05), race);
      for (final sound in race.sounds) {
        Audio.play(sound);
      }
      race.sounds.clear();
      Audio.engine(race.speed / Race.maxSpeed);
      if (race.finished) {
        Audio.stopEngine();
        Audio.play('meta');
        Audio.play('publico', volume: 0.6);
        Audio.play('fuegos', volume: 0.7);
        party = 0;
        setState(() => phase = _Phase.finished);
      }
    } else if (phase == _Phase.finished || phase == _Phase.saved) {
      // La moto cruza la meta y los demás terminan su carrera.
      party += dt;
      race.coast(min(dt, 0.05));
      rivals.update(min(dt, 0.05), race);
    }
    sky.value = scene.place(race, rivals, min(dt, 0.05)).night;
    // Cambia siempre que algo se mueve, para refrescar el marcador.
    hud.value = switch (phase) {
      _Phase.counting => -(countdown * 100).round(),
      _Phase.racing => _lapMs,
      _ => (rivals.time * 1000).round(),
    };
  }

  int get _lapMs => (race.time * 1000).round();

  void _start() {
    race.reset();
    rivals.reset();
    countdown = 3;
    Audio.play('cuenta');
    setState(() => phase = _Phase.counting);
  }

  /// Se guarda en SQLite al instante, haya o no conexión.
  Future<void> _save() async {
    final ms = _lapMs;
    setState(() => phase = _Phase.saved);
    await widget.db.insertLap(Lap(
      id: const Uuid().v4(),
      pilotId: widget.pilot.id,
      trackId: widget.track.id,
      lapMs: ms,
      recordedAt: DateTime.now().toUtc(),
    ));
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Vuelta ${formatLap(ms)} guardada (pendiente)')));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('${widget.track.name} · ${widget.pilot.name}'),
        actions: const [SoundButton(), SizedBox(width: 8)],
      ),
      body: FutureBuilder(
        future: loading,
        builder: (context, snapshot) {
          if (snapshot.hasError) {
            return Center(child: Padding(padding: const EdgeInsets.all(24), child: Text('No se pudo iniciar el motor 3D:\n${snapshot.error}')));
          }
          final scene = snapshot.data;
          if (scene == null) return const Center(child: CircularProgressIndicator());
          return Stack(children: [
            Positioned.fill(child: _Sky(night: sky)),
            Positioned.fill(
              child: SceneView(
                scene.scene,
                cameraBuilder: (_) => scene.camera(race),
                onTick: (_, dt) => _tick(scene, dt),
              ),
            ),
            const Positioned.fill(child: Snowfall()),
            Positioned(
              top: 12,
              left: 12,
              child: ValueListenableBuilder(
                valueListenable: hud,
                builder: (_, _, _) => Card(
                  child: Padding(
                    padding: const EdgeInsets.all(12),
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(formatLap(phase == _Phase.counting ? 0 : _lapMs), style: Theme.of(context).textTheme.headlineMedium),
                      Text('${_place()}º de ${pilots.length}', style: Theme.of(context).textTheme.titleLarge),
                      Text('Controles ${race.passed}/${Track.checkpointCount}'),
                      Text('🎁 ${race.gifts}   💥 ${race.hits}'),
                      if (phase == _Phase.racing && race.offRoad) const Text('¡Fuera de pista!', style: TextStyle(color: Colors.red)),
                    ]),
                  ),
                ),
              ),
            ),
            // Cuenta regresiva y avisos.
            Positioned(
              top: 90,
              left: 0,
              right: 0,
              child: IgnorePointer(
                child: ValueListenableBuilder(
                  valueListenable: sky,
                  builder: (context, _, _) => ValueListenableBuilder(
                    valueListenable: hud,
                    builder: (context, _, _) => _Banner(
                      phase == _Phase.counting
                          ? '${countdown.ceil().clamp(1, 3)}'
                          : race.messageTime > 0
                              ? race.message
                              : '',
                    ),
                  ),
                ),
              ),
            ),
            Positioned(top: 12, right: 12, child: _MiniMap(race: race, rivals: rivals, color: widget.pilot.color, hud: hud)),
            if (phase == _Phase.racing || phase == _Phase.counting) Positioned(
              right: 24,
              bottom: 82,
              child: ValueListenableBuilder(
                valueListenable: hud,
                builder: (_, _, _) => _TurboButton(energy: race.energy, onPressed: phase == _Phase.racing ? race.useTurbo : null),
              ),
            ),
            if (phase != _Phase.finished && phase != _Phase.saved) Positioned(left: 24, bottom: 24, child: Joystick(onChanged: (s, t) {
              steer = s;
              throttle = t;
            })),
            if (phase != _Phase.finished && phase != _Phase.saved) Positioned(
              right: 24,
              bottom: 24,
              child: FilledButton.icon(
                onPressed: switch (phase) { _Phase.ready || _Phase.saved => _start, _Phase.finished => _save, _Phase.racing || _Phase.counting => null },
                icon: Icon(phase == _Phase.finished ? Icons.save : Icons.flag),
                label: Text(switch (phase) {
                  _Phase.ready => 'Iniciar',
                  _Phase.saved => 'Otra carrera',
                  _Phase.counting => 'Preparados…',
                  _Phase.racing => 'En carrera…',
                  _Phase.finished => 'Registrar vuelta',
                }),
              ),
            ),
            if (phase == _Phase.finished || phase == _Phase.saved) ...[
              const Positioned.fill(child: Celebration()),
              Positioned.fill(
                child: ValueListenableBuilder(
                  valueListenable: hud,
                  builder: (_, _, _) => party < _partyTime
                      // Primero se ve la llegada.
                      ? const Align(alignment: Alignment(0, -0.35), child: OutlinedTitle('¡META!', size: 96, color: accent))
                      : Center(
                          child: Padding(
                            padding: const EdgeInsets.all(8),
                            child: _Results(
                              standings: rivals.standings(race),
                              playerId: widget.pilot.id,
                              saved: phase == _Phase.saved,
                              onSave: _save,
                              onAgain: _start,
                              onMenu: () => Navigator.of(context).pop(),
                            ),
                          ),
                        ),
                ),
              ),
            ],
          ]);
        },
      ),
    );
  }

  int _place() => rivals.standings(race).indexWhere((s) => s.pilotId == widget.pilot.id) + 1;
}

class _MiniMap extends StatelessWidget {
  const _MiniMap({required this.race, required this.rivals, required this.color, required this.hud});
  final Race race;
  final Rivals rivals;
  final Color color;
  final Listenable hud;

  @override
  Widget build(BuildContext context) => Container(
        width: 130,
        height: 130,
        decoration: BoxDecoration(color: const Color(0x66000000), borderRadius: BorderRadius.circular(12)),
        child: CustomPaint(painter: _MapPainter(race, rivals, color, hud)),
      );
}

class _MapPainter extends CustomPainter {
  _MapPainter(this.race, this.rivals, this.color, Listenable repaint) : super(repaint: repaint);
  final Race race;
  final Rivals rivals;
  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final points = race.track.points;
    final extent = points.fold(0.0, (m, p) => max(m, max(p.x.abs(), p.z.abs())));
    final scale = size.width / 2 / (extent + 15);
    Offset at(double x, double z) => Offset(size.width / 2 + x * scale, size.height / 2 + z * scale);
    canvas.drawPath(
      Path()..addPolygon([for (final p in points) at(p.x, p.z)], true),
      Paint()
        ..color = Colors.white
        ..style = PaintingStyle.stroke
        ..strokeWidth = 4,
    );
    if (!race.finished) {
      final goal = race.track.checkpoints[race.next];
      canvas.drawCircle(at(goal.x, goal.z), 4, Paint()..color = Colors.amber);
    }
    for (final r in rivals.list) {
      canvas.drawCircle(at(r.x, r.z), 4.5, Paint()..color = pilotById(r.pilotId).color);
    }
    canvas.drawCircle(at(race.x, race.z), 7, Paint()..color = Colors.white);
    canvas.drawCircle(at(race.x, race.z), 5.5, Paint()..color = color);
  }

  @override
  bool shouldRepaint(_MapPainter old) => false;
}

/// Cielo que pasa de día a atardecer y a noche estrellada.
class _Sky extends StatelessWidget {
  const _Sky({required this.night});
  final ValueListenable<double> night;

  @override
  Widget build(BuildContext context) => CustomPaint(painter: _SkyPainter(night));
}

class _SkyPainter extends CustomPainter {
  _SkyPainter(this.night) : super(repaint: night);
  final ValueListenable<double> night;

  @override
  void paint(Canvas canvas, Size size) {
    final light = Daylight(night.value);
    final rect = Offset.zero & size;
    canvas.drawRect(
      rect,
      Paint()
        ..shader = LinearGradient(begin: Alignment.topCenter, end: Alignment.center, colors: [light.zenith, light.horizon]).createShader(rect),
    );
    final dark = light.lamps;
    if (dark == 0) return;
    final random = Random(3);
    final star = Paint()..color = Colors.white.withValues(alpha: dark);
    for (var i = 0; i < 90; i++) {
      canvas.drawCircle(Offset(random.nextDouble() * size.width, random.nextDouble() * size.height * 0.4), 0.6 + random.nextDouble(), star);
    }
    // Luna creciente.
    final moon = Offset(size.width * 0.3, size.height * 0.13);
    canvas.drawCircle(moon, 20, star);
    canvas.drawCircle(moon + const Offset(9, -5), 18, Paint()..color = light.zenith.withValues(alpha: dark));
  }

  @override
  bool shouldRepaint(_SkyPainter old) => false;
}

class _Banner extends StatelessWidget {
  const _Banner(this.text);
  final String text;

  @override
  Widget build(BuildContext context) => text.isEmpty
      ? const SizedBox.shrink()
      : Text(
          text,
          textAlign: TextAlign.center,
          style: TextStyle(
            fontSize: text.length == 1 ? 96 : 34,
            fontWeight: FontWeight.w900,
            color: Colors.white,
            shadows: const [Shadow(blurRadius: 8, color: Color(0xFF10234A)), Shadow(offset: Offset(2, 3), color: Color(0xFF10234A))],
          ),
        );
}

/// Se llena con regalos; también se activa con la barra espaciadora.
class _TurboButton extends StatelessWidget {
  const _TurboButton({required this.energy, required this.onPressed});
  final double energy;
  final VoidCallback? onPressed;

  @override
  Widget build(BuildContext context) => SizedBox.square(
        dimension: 76,
        child: Stack(fit: StackFit.expand, children: [
          CircularProgressIndicator(value: energy, strokeWidth: 7, color: Colors.amber, backgroundColor: const Color(0x66000000)),
          Padding(
            padding: const EdgeInsets.all(8),
            child: IconButton.filled(
              tooltip: 'Turbo',
              iconSize: 32,
              style: IconButton.styleFrom(backgroundColor: const Color(0xFFE8552B)),
              onPressed: energy >= 1 ? onPressed : null,
              icon: const Icon(Icons.bolt),
            ),
          ),
        ]),
      );
}

/// Podio de la carrera: los tres primeros en sus escalones y el resto debajo.
class _Results extends StatelessWidget {
  const _Results({
    required this.standings,
    required this.playerId,
    required this.saved,
    required this.onSave,
    required this.onAgain,
    required this.onMenu,
  });

  final List<Standing> standings;
  final String playerId;
  final bool saved;
  final VoidCallback onSave, onAgain, onMenu;

  String _time(Standing s) => s.finished ? formatLap((s.time * 1000).round()) : 'corriendo…';

  Widget _step(int i, double height, Color medal) {
    final s = standings[i];
    final pilot = pilotById(s.pilotId);
    final mine = s.pilotId == playerId;
    return Expanded(
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 4),
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          Image.asset(pilot.portrait, height: i == 0 ? 92 : 76, fit: BoxFit.contain),
          Text(mine ? '¡TÚ!' : pilot.name,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: TextStyle(fontSize: 12, fontWeight: FontWeight.w900, color: mine ? accent : Colors.white)),
          Container(
            width: double.infinity,
            height: height,
            alignment: Alignment.center,
            decoration: BoxDecoration(
              gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [medal, Color.lerp(medal, navy, 0.55)!]),
              borderRadius: const BorderRadius.vertical(top: Radius.circular(12)),
              border: mine ? Border.all(color: Colors.white, width: 3) : null,
            ),
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: Column(children: [
                Text('${i + 1}', style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w900, color: navy)),
                Text(_time(s), style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w900, color: navy)),
              ]),
            ),
          ),
        ]),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final place = standings.indexWhere((s) => s.pilotId == playerId) + 1;
    return Container(
      width: 440,
      decoration: BoxDecoration(
        color: const Color(0xEB14265C),
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: accent, width: 4),
        boxShadow: const [BoxShadow(color: Color(0x99000000), blurRadius: 24)],
      ),
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(12),
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          OutlinedTitle(
            place == 1 ? '🏆 ¡GANASTE! 🏆' : (place <= 3 ? '¡AL PODIO! Puesto $place' : 'Puesto $place, ¡a por la revancha!'),
            size: 30,
            color: accent,
          ),
          const SizedBox(height: 6),
          Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
            _step(1, 62, const Color(0xFFC9D3E0)),
            _step(0, 84, const Color(0xFFFFC928)),
            _step(2, 48, const Color(0xFFD98A4E)),
          ]),
          const SizedBox(height: 6),
          for (final (i, s) in standings.indexed.skip(3))
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 2),
              decoration: BoxDecoration(
                color: s.pilotId == playerId ? pilotById(s.pilotId).color.withValues(alpha: 0.45) : null,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Row(children: [
                SizedBox(width: 28, child: Text('${i + 1}º')),
                Expanded(child: Text(s.pilotId == playerId ? '${pilotById(s.pilotId).name} (tú)' : pilotById(s.pilotId).name)),
                Text(_time(s)),
              ]),
            ),
          const SizedBox(height: 8),
          Wrap(spacing: 8, runSpacing: 4, alignment: WrapAlignment.center, children: [
            FilledButton.icon(
              style: FilledButton.styleFrom(backgroundColor: const Color(0xFF1E9FB8), foregroundColor: Colors.white),
              onPressed: saved ? null : onSave,
              icon: const Icon(Icons.save),
              label: Text(saved ? 'Vuelta guardada' : 'Registrar vuelta'),
            ),
            FilledButton.icon(
              style: FilledButton.styleFrom(backgroundColor: const Color(0xFFE8352B), foregroundColor: Colors.white),
              onPressed: onAgain,
              icon: const Icon(Icons.replay),
              label: const Text('Otra carrera'),
            ),
            TextButton(onPressed: onMenu, child: const Text('Menú')),
          ]),
        ]),
      ),
    );
  }
}
