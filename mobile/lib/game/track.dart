import 'dart:math';

import '../data/catalog.dart';

/// Recorrido cerrado en el plano X-Z. Lógica pura, sin motor 3D.
class Track {
  Track(this.info) {
    final raw = [
      for (var i = 0; i < _samples; i++) _shape(2 * pi * i / _samples),
    ];
    var perimeter = 0.0;
    for (var i = 0; i < raw.length; i++) {
      perimeter += raw[i].distanceTo(raw[(i + 1) % raw.length]);
    }
    final scale = length / perimeter;
    points = [for (final p in raw) Point2(p.x * scale, p.z * scale)];
    checkpoints = [for (var i = 0; i < checkpointCount; i++) points[i * _samples ~/ checkpointCount]];
  }

  static const length = 1320.0;
  static const halfWidth = 8.0;
  static const checkpointCount = 12;

  /// Cuánto hay que pasar la línea de meta para que cuente la vuelta.
  static const finishPast = 4.0;
  static const _samples = 480;

  final TrackInfo info;
  late final List<Point2> points;

  /// El primero es la salida y meta.
  late final List<Point2> checkpoints;

  Point2 _shape(double a) {
    final r = 1 + info.depth * sin(info.lobes * a) + info.wobble * cos(info.wobbles * a);
    return Point2(r * cos(a) * info.stretch, -r * sin(a));
  }

  double distanceToCenter(double x, double z) {
    final p = Point2(x, z);
    var best = double.infinity;
    for (final q in points) {
      best = min(best, p.distanceTo(q));
    }
    return best;
  }

  /// Rumbo (radianes) de la pista en la muestra [i].
  double headingAt(int i) {
    final a = points[i % points.length], b = points[(i + 1) % points.length];
    return atan2(-(b.z - a.z), b.x - a.x);
  }
}

class Point2 {
  const Point2(this.x, this.z);
  final double x;
  final double z;
  double distanceTo(Point2 o) => sqrt((x - o.x) * (x - o.x) + (z - o.z) * (z - o.z));
}
