import 'dart:math';

import 'track.dart';

/// Lo que hay sobre la pista: obstáculos, rampas, regalos y lugares que se
/// cruzan. Lógica pura y repetible: cada circuito sale siempre igual.
enum ItemKind {
  valla(2.4),
  barrera(2.0),
  hielo(2.1),
  tronco(2.4),
  cono(0.8),
  llanta(1.4),
  bolanieve(1.35),
  rampa(2.8),
  regalo(1.3);

  const ItemKind(this.radius);
  final double radius;

  bool get isObstacle => this != rampa && this != regalo;
  String get model => 'assets/models/esc_$name.glb';
}

class Item {
  Item(this.kind, this.sample, this.lateral, this.position, this.heading);
  final ItemKind kind;
  final int sample;

  /// Distancia al centro de la pista; positiva hacia la izquierda.
  final double lateral;
  Point2 position;
  final double heading;

  /// Regalo ya recogido o cono derribado.
  bool gone = false;
}

/// Construcción por dentro de la cual pasa la pista.
class Portal {
  const Portal(this.name, this.label, this.sample);
  final String name;
  final String label;
  final int sample;
}

class Course {
  Course(this.track) {
    const places = [
      ('santa', '¡Pasaste por la casa de Santa!'),
      ('chocolate', '¡Cascada de chocolate!'),
      ('fabrica', '¡Fábrica de regalos!'),
    ];
    final random = Random(track.info.id.codeUnits.fold<int>(7, (a, b) => a * 31 + b));
    final first = track.info.lobes % places.length;
    portals = [
      for (var i = 0; i < places.length; i++)
        Portal(places[(first + i) % places.length].$1, places[(first + i) % places.length].$2, 120 * (i + 1)),
    ];

    for (final sample in const [45, 150, 270, 390]) {
      items.add(_item(ItemKind.rampa, sample, 0));
    }

    const kinds = [ItemKind.valla, ItemKind.cono, ItemKind.hielo, ItemKind.tronco, ItemKind.llanta, ItemKind.barrera];
    var n = track.info.lobes;
    for (var sample = 32; sample < 455; sample += 21) {
      if (!_free(sample, 17)) continue;
      final side = n.isEven ? 1.0 : -1.0;
      items.add(_item(kinds[n % kinds.length], sample, side * (4.2 + random.nextDouble())));
      n++;
    }

    for (var sample = 22; sample < 460; sample += 25) {
      if (portals.any((p) => (p.sample - sample).abs() < 8)) continue;
      items.add(_item(ItemKind.regalo, sample, (random.nextDouble() - 0.5) * 5));
    }

    for (final (i, sample) in const [90, 210, 330].indexed) {
      items.add(_item(ItemKind.bolanieve, sample, 0)..position = _offset(sample, sin(i * 2.1) * ballSwing));
    }
  }

  static const ballSwing = 6.5;
  static const arches = [60, 180, 300, 420];

  final Track track;
  late final List<Portal> portals;
  final items = <Item>[];

  /// Lejos de rampas, construcciones, arcos y bolas rodantes.
  bool _free(int sample, int margin) => [45, 150, 270, 390, 90, 210, 330, ...arches, for (final p in portals) p.sample]
      .every((other) => (other - sample).abs() >= margin - (arches.contains(other) ? 9 : 0));

  Point2 _offset(int sample, double lateral) {
    final p = track.points[sample % track.points.length];
    final normal = track.headingAt(sample) + pi / 2;
    return Point2(p.x + cos(normal) * lateral, p.z - sin(normal) * lateral);
  }

  Item _item(ItemKind kind, int sample, double lateral) =>
      Item(kind, sample, lateral, _offset(sample, lateral), track.headingAt(sample));

  /// Las bolas de nieve cruzan la pista de lado a lado.
  void roll(double time) {
    var i = 0;
    for (final item in items) {
      if (item.kind != ItemKind.bolanieve) continue;
      item.position = _offset(item.sample, sin(time * 1.15 + i * 2.1) * ballSwing);
      i++;
    }
  }

  void reset() {
    for (final item in items) {
      item.gone = false;
    }
    roll(0);
  }
}
