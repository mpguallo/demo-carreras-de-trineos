import 'dart:math';

import 'course.dart';
import 'race.dart';
import 'track.dart';

/// Un corredor manejado por el juego. Avanza por la pista sin salirse.
class Rival {
  Rival(this.pilotId, this.pace, this.lane, this.startSide);
  final String pilotId;

  /// Velocidad que intenta mantener.
  final double pace;

  /// Carril que busca y el que ocupa en la salida.
  final double lane;
  final double startSide;

  double distance = 0, lateral = 0, speed = 0, air = 0, stun = 0, shield = 0;
  double x = 0, z = 0, heading = 0;
  double? finishTime;

  double get height => air > 0 ? sin(pi * (1 - air / Race.jumpTime)) * 3.4 : 0;
}

/// Puesto de un corredor; [pilotId] incluye al jugador.
class Standing {
  const Standing(this.pilotId, this.distance, this.time, this.finished);
  final String pilotId;
  final double distance;

  /// Tiempo de llegada; si aún corre, el estimado.
  final double time;
  final bool finished;
}

/// Los otros cinco competidores. Lógica pura, para poder probarla.
class Rivals {
  Rivals(this.track, this.course, this.playerId, List<String> pilotIds, {int seed = 1}) {
    final random = Random(seed);
    // Ritmos repartidos al azar: cada carrera gana alguien distinto.
    final paces = [20.6, 21.4, 22.2, 23.0, 23.8]..shuffle(random);
    const sides = [-6.4, -3.8, 1.3, 3.9, 6.4];
    const lanes = [-2.8, -1.4, 0.2, 1.5, 2.8];
    var i = 0;
    for (final id in pilotIds) {
      if (id == playerId) continue;
      list.add(Rival(id, paces[i % 5] + random.nextDouble() * 0.5, lanes[i % 5], sides[i % 5]));
      i++;
    }
    reset();
  }

  /// Lugar del jugador en la línea de salida.
  static const playerStart = -1.25;

  final Track track;
  final Course course;
  final String playerId;
  final list = <Rival>[];
  double time = 0;

  void reset() {
    time = 0;
    for (final r in list) {
      r
        ..distance = 0
        ..lateral = r.startSide
        ..speed = 0
        ..air = 0
        ..stun = 0
        ..shield = 0
        ..finishTime = null;
      _locate(r);
    }
  }

  /// Pasa de distancia recorrida y lado a posición en el plano.
  void _locate(Rival r) {
    final count = track.points.length;
    final at = r.distance / Track.length * count;
    final i = at.floor() % count, t = at - at.floor();
    final a = track.points[i], b = track.points[(i + 1) % count];
    var turn = track.headingAt(i + 1) - track.headingAt(i);
    turn = atan2(sin(turn), cos(turn));
    r.heading = track.headingAt(i) + turn * t;
    final normal = r.heading + pi / 2;
    r.x = a.x + (b.x - a.x) * t + cos(normal) * r.lateral;
    r.z = a.z + (b.z - a.z) * t - sin(normal) * r.lateral;
  }

  void update(double dt, Race player) {
    time += dt;
    final ahead = player.progress;
    for (final r in list) {
      r
        ..air = max(0, r.air - dt)
        ..stun = max(0, r.stun - dt)
        ..shield = max(0, r.shield - dt);
      var target = r.finishTime == null ? r.pace : 9.0;
      // Se esperan un poco entre sí para que la carrera siga reñida.
      final gap = r.distance - ahead;
      if (r.finishTime == null && !player.finished) {
        if (gap > 55) target *= 0.91;
        if (gap < -70) target *= 1.08;
      }
      if (r.stun > 0) target = 7;
      r.speed += (target - r.speed).clamp(-30 * dt, 10 * dt);
      r.distance += r.speed * dt;

      // De la salida se van cerrando hacia su carril.
      if (r.distance > 15) {
        final goal = r.lane + sin(r.distance / 45 + r.pace) * 0.8;
        r.lateral += (goal - r.lateral).clamp(-2.5 * dt, 2.5 * dt);
      }
      _locate(r);
      _touchItems(r);
      if (r.finishTime == null && r.distance >= Track.length + Track.finishPast) r.finishTime = time;
    }
    _bumps(player);
  }

  void _touchItems(Rival r) {
    final here = Point2(r.x, r.z);
    for (final item in course.items) {
      if (r.air > 0) return;
      if (item.kind == ItemKind.rampa && here.distanceTo(item.position) < item.kind.radius) {
        r
          ..air = Race.jumpTime
          ..speed += 4;
      } else if (item.kind == ItemKind.bolanieve && r.shield == 0 && here.distanceTo(item.position) < item.kind.radius + 1) {
        r
          ..stun = 0.6
          ..shield = 1.6
          ..speed = 7;
      }
    }
  }

  /// Los choques entre motos empujan hacia los lados, sin frenar en seco.
  void _bumps(Race player) {
    for (final r in list) {
      final dx = player.x - r.x, dz = player.z - r.z;
      final gap = sqrt(dx * dx + dz * dz);
      if (gap >= 2.4 || gap == 0 || player.air > 0 || r.air > 0) continue;
      final push = (2.4 - gap) / 2;
      player
        ..x += dx / gap * push
        ..z += dz / gap * push;
      final side = dx * cos(r.heading + pi / 2) - dz * sin(r.heading + pi / 2);
      r.lateral = (r.lateral - side.sign * push).clamp(-Track.halfWidth + 1, Track.halfWidth - 1);
    }
  }

  /// Clasificación de la carrera en este momento, del primero al último.
  List<Standing> standings(Race player) {
    Standing of(String id, double distance, double speed, double? finish, double clock) => Standing(
          id,
          min(distance, Track.length),
          finish ?? clock + max(0, Track.length - distance) / max(speed, 18),
          finish != null,
        );

    return [
      of(playerId, player.progress, player.speed, player.finished ? player.time : null, player.time),
      for (final r in list) of(r.pilotId, r.distance, r.pace, r.finishTime, time),
    ]..sort((a, b) {
        if (a.finished && b.finished) return a.time.compareTo(b.time);
        if (a.finished != b.finished) return a.finished ? -1 : 1;
        return b.distance.compareTo(a.distance);
      });
  }
}
