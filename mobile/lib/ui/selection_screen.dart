import 'dart:math';

import 'package:flutter/material.dart';

import '../audio/audio.dart';
import '../data/catalog.dart';
import '../data/garage.dart';
import '../data/local_db.dart';
import '../game/track.dart';
import 'game_style.dart';
import 'garage_screen.dart';
import 'race_screen.dart';
import 'sled_preview.dart';
import 'snowfall.dart';
import 'sound_button.dart';

/// Elegir piloto, circuito y hora antes de la carrera.
class SelectionScreen extends StatefulWidget {
  const SelectionScreen({super.key, required this.db, required this.defaultServer});
  final LocalDb db;
  final String defaultServer;

  @override
  State<SelectionScreen> createState() => _SelectionScreenState();
}

class _SelectionScreenState extends State<SelectionScreen> {
  var pilot = pilots.first;
  var track = tracks.first;
  var garage = Garage();

  /// Mientras hay otra pantalla encima, la vista 3D de aquí se apaga.
  var covered = false;

  static final _shapes = {for (final t in tracks) t.id: Track(t).points};

  @override
  void initState() {
    super.initState();
    Garage.load(widget.db).then((g) {
      if (mounted) setState(() => garage = g);
    });
    widget.db.meta('pilot').then((id) {
      if (mounted && id != null) setState(() => pilot = pilotById(id));
    });
  }

  Future<void> _open(Widget screen) async {
    Audio.play('clic');
    setState(() => covered = true);
    await Navigator.of(context).push(MaterialPageRoute(builder: (_) => screen));
    if (mounted) setState(() => covered = false);
  }

  void _pick(Pilot p) {
    Audio.play('clic');
    setState(() => pilot = p);
    widget.db.setMeta('pilot', p.id);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: GameBackground(
        child: Stack(children: [
          const Positioned.fill(child: Snowfall()),
          SafeArea(
            child: Column(children: [
              const Padding(
                padding: EdgeInsets.fromLTRB(8, 4, 8, 0),
                child: Row(children: [
                  BackButton(),
                  Expanded(child: Center(child: OutlinedTitle('ELIGE TU PILOTO', size: 34, color: accent))),
                  SoundButton(),
                ]),
              ),
              Expanded(
                child: LayoutBuilder(builder: (context, size) {
                  if (size.maxWidth > size.maxHeight) {
                    return Padding(
                      padding: const EdgeInsets.all(12),
                      child: Row(children: [
                        Expanded(flex: 9, child: _showcase(size.maxHeight)),
                        const SizedBox(width: 14),
                        Expanded(flex: 11, child: _controls(size.maxHeight, wide: true)),
                      ]),
                    );
                  }
                  return Padding(
                    padding: const EdgeInsets.all(12),
                    child: Column(children: [
                      Expanded(child: _showcase(size.maxHeight * 0.4)),
                      const SizedBox(height: 8),
                      _controls(size.maxHeight, wide: false),
                    ]),
                  );
                }),
              ),
            ]),
          ),
        ]),
      ),
    );
  }

  /// El piloto elegido, en grande y en 3D.
  Widget _showcase(double height) => Column(children: [
        Expanded(child: covered ? const SizedBox.expand() : SledPreview(pilot: pilot, garage: garage, distance: 11)),
        OutlinedTitle(pilot.name.toUpperCase(), size: (height / 14).clamp(22.0, 46.0)),
      ]);

  Widget _controls(double height, {required bool wide}) {
    final roomy = height > 560;
    final cards = wide
        // Dos filas de tres que ocupan todo el alto disponible.
        ? Expanded(
            child: Column(children: [
              for (var row = 0; row < 2; row++)
                Expanded(
                  child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                    for (final p in pilots.skip(row * 3).take(3)) Expanded(child: _card(p)),
                  ]),
                ),
            ]),
          )
        : SizedBox(
            height: 130,
            child: SingleChildScrollView(
              scrollDirection: Axis.horizontal,
              child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [for (final p in pilots) SizedBox(width: 100, child: _card(p))]),
            ),
          );
    return Column(mainAxisSize: wide ? MainAxisSize.max : MainAxisSize.min, children: [
      cards,
      SizedBox(height: roomy ? 14 : 6),
      SizedBox(height: roomy ? 100 : 68, child: Row(children: [for (final t in tracks) Expanded(child: _circuit(t))])),
      SizedBox(height: roomy ? 14 : 6),
      Row(children: [for (final e in Garage.hours.entries) Expanded(child: _hour(e.key, e.value))]),
      SizedBox(height: roomy ? 14 : 6),
      Row(children: [
        _button('Mi moto', Icons.palette, const Color(0xFF1E9FB8), roomy,
            () => _open(GarageScreen(db: widget.db, pilot: pilot, garage: garage))),
        const SizedBox(width: 10),
        Expanded(
          child: _button('CORRER', Icons.sports_score, const Color(0xFFE8352B), roomy,
              () => _open(RaceScreen(db: widget.db, pilot: pilot, track: track, garage: garage)), big: true),
        ),
      ]),
    ]);
  }

  /// Retrato de medio cuerpo sobre el color del piloto.
  Widget _card(Pilot p) {
    final chosen = p == pilot;
    return GestureDetector(
      onTap: () => _pick(p),
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 180),
        margin: EdgeInsets.all(chosen ? 2 : 6),
        clipBehavior: Clip.antiAlias,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(18),
          gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [p.color, Color.lerp(p.color, navy, 0.75)!]),
          boxShadow: chosen ? [BoxShadow(color: accent.withValues(alpha: 0.8), blurRadius: 16)] : null,
        ),
        foregroundDecoration: BoxDecoration(
          borderRadius: BorderRadius.circular(18),
          border: Border.all(color: chosen ? accent : Colors.white38, width: chosen ? 5 : 2),
        ),
        child: Stack(fit: StackFit.expand, children: [
          Transform.scale(
            scale: 1.45,
            alignment: Alignment.topCenter,
            child: Image.asset(p.portrait, fit: BoxFit.contain, alignment: Alignment.topCenter),
          ),
          Align(
            alignment: Alignment.bottomCenter,
            child: Container(
              width: double.infinity,
              color: const Color(0xD90A1538),
              padding: const EdgeInsets.symmetric(vertical: 3, horizontal: 4),
              child: Text(p.name,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  textAlign: TextAlign.center,
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.w900, color: chosen ? accent : Colors.white)),
            ),
          ),
        ]),
      ),
    );
  }

  /// Circuito con el dibujo de su recorrido.
  Widget _circuit(TrackInfo t) {
    final chosen = t == track;
    return GestureDetector(
      onTap: () {
        Audio.play('clic');
        setState(() => track = t);
      },
      child: Container(
        margin: const EdgeInsets.symmetric(horizontal: 3),
        padding: const EdgeInsets.all(5),
        decoration: BoxDecoration(
          color: panel,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: chosen ? accent : Colors.white24, width: chosen ? 3 : 1),
        ),
        child: Column(children: [
          Expanded(child: CustomPaint(size: Size.infinite, painter: _Shape(_shapes[t.id]!, chosen ? accent : Colors.white))),
          Text(t.name, maxLines: 2, textAlign: TextAlign.center, style: const TextStyle(fontSize: 10, height: 1.05, fontWeight: FontWeight.w800)),
        ]),
      ),
    );
  }

  Widget _hour(String id, String label) {
    final chosen = garage.hour == id;
    const icons = {'cambiante': Icons.brightness_4, 'dia': Icons.wb_sunny, 'noche': Icons.nightlight_round};
    return GestureDetector(
      onTap: () {
        Audio.play('clic');
        setState(() => garage.hour = id);
        garage.save(widget.db);
      },
      child: Container(
        height: 38,
        margin: const EdgeInsets.symmetric(horizontal: 3),
        decoration: BoxDecoration(
          color: chosen ? accent : panel,
          borderRadius: BorderRadius.circular(20),
        ),
        child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          Icon(icons[id], size: 18, color: chosen ? navy : Colors.white),
          const SizedBox(width: 6),
          Flexible(
            child: Text(label,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(fontWeight: FontWeight.w900, color: chosen ? navy : Colors.white)),
          ),
        ]),
      ),
    );
  }

  Widget _button(String label, IconData icon, Color color, bool roomy, VoidCallback onTap, {bool big = false}) => FilledButton.icon(
        style: FilledButton.styleFrom(
          backgroundColor: color,
          foregroundColor: Colors.white,
          side: const BorderSide(color: Colors.white, width: 3),
          minimumSize: Size(0, roomy ? 66 : 48),
          textStyle: TextStyle(fontSize: big ? (roomy ? 30 : 22) : 15, fontWeight: FontWeight.w900, letterSpacing: big ? 2 : 0),
        ),
        onPressed: onTap,
        icon: Icon(icon, size: big ? min(34, roomy ? 34 : 26) : 20),
        label: Text(label),
      );
}

class _Shape extends CustomPainter {
  _Shape(this.points, this.color);
  final List<Point2> points;
  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final wide = points.fold(0.0, (m, p) => max(m, p.x.abs()));
    final tall = points.fold(0.0, (m, p) => max(m, p.z.abs()));
    final scale = min(size.width / 2 / wide, size.height / 2 / tall) * 0.85;
    canvas.drawPath(
      Path()..addPolygon([for (final p in points) Offset(size.width / 2 + p.x * scale, size.height / 2 + p.z * scale)], true),
      Paint()
        ..color = color
        ..style = PaintingStyle.stroke
        ..strokeJoin = StrokeJoin.round
        ..strokeWidth = 3,
    );
  }

  @override
  bool shouldRepaint(_Shape old) => old.color != color;
}
