import 'dart:math';

import 'package:flutter/material.dart';

/// Nieve cayendo, dibujada en 2D encima de la escena (no roba toques).
class Snowfall extends StatefulWidget {
  const Snowfall({super.key});

  @override
  State<Snowfall> createState() => _SnowfallState();
}

class _SnowfallState extends State<Snowfall> with SingleTickerProviderStateMixin {
  late final _time = AnimationController(vsync: this, duration: const Duration(seconds: 12))..repeat();

  @override
  void dispose() {
    _time.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => IgnorePointer(child: CustomPaint(size: Size.infinite, painter: _FlakesPainter(_time)));
}

class _FlakesPainter extends CustomPainter {
  _FlakesPainter(this.time) : super(repaint: time);
  final Animation<double> time;

  @override
  void paint(Canvas canvas, Size size) {
    final random = Random(7); // misma semilla: cada copo conserva su sitio
    final paint = Paint()..color = const Color(0xCCFFFFFF);
    for (var i = 0; i < 140; i++) {
      final speed = 1 + random.nextInt(3); // vueltas enteras: el ciclo no salta
      final y = (random.nextDouble() + time.value * speed) % 1;
      final x = random.nextDouble() * size.width + 14 * sin(2 * pi * (time.value * speed * 2) + i);
      canvas.drawCircle(Offset(x, y * size.height), 0.8 + speed * 0.8 * random.nextDouble() + 0.6, paint);
    }
  }

  @override
  bool shouldRepaint(_FlakesPainter old) => false;
}
