import 'dart:math';

import 'package:flutter/material.dart';

/// Fuegos artificiales y confeti al cruzar la meta.
class Celebration extends StatefulWidget {
  const Celebration({super.key});

  @override
  State<Celebration> createState() => _CelebrationState();
}

class _CelebrationState extends State<Celebration> with SingleTickerProviderStateMixin {
  late final time = AnimationController(vsync: this, duration: const Duration(seconds: 6))..repeat();

  @override
  void dispose() {
    time.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => IgnorePointer(child: CustomPaint(size: Size.infinite, painter: _Party(time)));
}

class _Party extends CustomPainter {
  _Party(this.time) : super(repaint: time);
  final Animation<double> time;

  static const _colors = [Color(0xFFFF4B4B), Color(0xFFFFC928), Color(0xFF4CD964), Color(0xFF35C6FF), Color(0xFFB57BFF), Color(0xFFFF7AC0)];

  @override
  void paint(Canvas canvas, Size size) {
    final seconds = time.value * 6;
    final paint = Paint();
    // Cohetes que estallan en el cielo, uno tras otro.
    for (var i = 0; i < 8; i++) {
      final random = Random(i * 31 + 5);
      final age = (seconds - i * 0.75) % 6;
      if (age > 1.5) continue;
      final center = Offset(size.width * (0.08 + random.nextDouble() * 0.84), size.height * (0.08 + random.nextDouble() * 0.34));
      final color = _colors[i % _colors.length];
      final spread = size.shortestSide * 0.22 * (1 - pow(1 - age / 1.5, 3));
      paint.color = color.withValues(alpha: (1 - age / 1.5).clamp(0, 1));
      for (var k = 0; k < 36; k++) {
        final a = k * pi / 18 + i;
        final r = spread * (k.isEven ? 1 : 0.6);
        canvas.drawCircle(center + Offset(cos(a) * r, sin(a) * r + 30 * age * age), 3.2, paint);
      }
    }
    final random = Random(12);
    for (var i = 0; i < 130; i++) {
      final speed = 0.12 + random.nextDouble() * 0.2;
      final y = ((random.nextDouble() + seconds * speed) % 1.0) * (size.height + 20) - 10;
      final x = random.nextDouble() * size.width + sin(seconds * 2 + i) * 18;
      canvas.save();
      canvas.translate(x, y);
      canvas.rotate(seconds * 4 + i);
      canvas.drawRect(Rect.fromCenter(center: Offset.zero, width: 10, height: 5), paint..color = _colors[i % _colors.length]);
      canvas.restore();
    }
  }

  @override
  bool shouldRepaint(_Party old) => false;
}
