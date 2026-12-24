import 'dart:math';

import 'package:flutter/material.dart';
import 'package:flutter_scene/scene.dart';
import 'package:vector_math/vector_math.dart' as vm;

import '../data/catalog.dart';
import '../data/garage.dart';
import '../game/sled.dart';

/// Moto y piloto girando en 3D; se arrastra para darle la vuelta.
class SledPreview extends StatefulWidget {
  const SledPreview({super.key, required this.pilot, required this.garage, this.distance = 10});
  final Pilot pilot;
  final Garage garage;
  final double distance;

  /// Las pruebas lo apagan: no tienen tarjeta gráfica.
  static bool enabled = true;

  @override
  State<SledPreview> createState() => _SledPreviewState();
}

class _SledPreviewState extends State<SledPreview> {
  Scene? scene;
  Node? sled;
  var request = 0;
  var angle = 0.6;
  var shown = '';
  String? error;

  /// Cambia cuando hay que volver a armar la moto.
  String get _look => '${widget.pilot.id} ${widget.garage.encode()}';

  @override
  void initState() {
    super.initState();
    _rebuild();
  }

  @override
  void didUpdateWidget(SledPreview old) {
    super.didUpdateWidget(old);
    if (_look != shown) _rebuild();
  }

  Future<void> _rebuild() async {
    shown = _look;
    if (!SledPreview.enabled) return;
    final mine = ++request;
    try {
      await Scene.initializeStaticResources();
      final next = await buildSled(widget.pilot, widget.garage);
      // Si se eligió otra cosa mientras cargaba, esta ya no sirve.
      if (!mounted || mine != request) return;
      final stage = scene ??= Scene();
      if (sled != null) stage.remove(sled!);
      stage.add(next);
      setState(() {
        sled = next;
        error = null;
      });
    } catch (e) {
      if (mounted) setState(() => error = '$e');
    }
  }

  @override
  Widget build(BuildContext context) => CustomPaint(
        painter: _Podium(widget.pilot.color),
        child: error != null
            ? Center(child: Text(error!, textAlign: TextAlign.center))
            : sled == null
                ? const Center(child: CircularProgressIndicator())
                : GestureDetector(
                    onHorizontalDragUpdate: (d) => angle += d.delta.dx * 0.012,
                    child: SceneView(
                      scene!,
                      cameraBuilder: (_) => PerspectiveCamera(
                        position: vm.Vector3(cos(angle), 0.38, sin(angle)) * widget.distance,
                        target: vm.Vector3(0, 1.45, 0),
                      ),
                      onTick: (_, dt) => angle += min(dt, 0.05) * 0.5,
                    ),
                  ),
      );
}

/// Plataforma luminosa bajo la moto, del color del piloto.
class _Podium extends CustomPainter {
  _Podium(this.color);
  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height * 0.72);
    final width = min(size.width * 0.9, size.height * 1.5);
    canvas.drawCircle(
      Offset(size.width / 2, size.height * 0.5),
      width * 0.55,
      Paint()..shader = RadialGradient(colors: [color.withValues(alpha: 0.55), color.withValues(alpha: 0)])
          .createShader(Rect.fromCircle(center: Offset(size.width / 2, size.height * 0.5), radius: width * 0.55)),
    );
    final disc = Rect.fromCenter(center: center, width: width, height: width * 0.28);
    canvas.drawOval(disc.translate(0, 10), Paint()..color = const Color(0xFF0A1538));
    canvas.drawOval(disc, Paint()..color = const Color(0xFFDDEBFA));
    canvas.drawOval(disc, Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 4
      ..color = color);
  }

  @override
  bool shouldRepaint(_Podium old) => old.color != color;
}
