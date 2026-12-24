import 'dart:math';

import 'course.dart';
import 'rivals.dart';
import 'track.dart';

/// Movimiento de la moto, premios, golpes y control de vuelta. Sin Flutter,
/// para poder probarlo.
class Race {
  Race(this.track) : course = Course(track) {
    reset();
  }

  static const maxSpeed = 22.0;
  static const offRoadSpeed = 8.0;
  static const boostSpeed = 29.0;
  static const jumpTime = 0.9;
  static const turboTime = 1.8;

  /// Lo máximo que la moto se cruza respecto a la pista: así no puede dar
  /// trompos ni quedar mirando hacia atrás.
  static const maxAngle = 1.15;

  /// Distancia al centro donde la nieve ya no deja pasar.
  static const edge = Track.halfWidth + 3;
  static const _sledRadius = 1.0;

  final Track track;
  final Course course;
  double x = 0, z = 0, heading = 0, speed = 0;

  /// Giro suavizado: el mando no salta de golpe.
  double steering = 0;

  /// Siguiente punto de control; 0 es la meta.
  int next = 1;
  bool finished = false;

  /// Segundos de carrera y lo que queda de turbo, salto, aturdimiento y escudo.
  double time = 0, boost = 0, air = 0, stun = 0, shield = 0;

  /// Barra de turbo de 0 a 1; la llenan los regalos.
  double energy = 0;
  int gifts = 0, hits = 0;

  /// Sonidos pendientes de reproducir; la pantalla los va vaciando.
  final sounds = <String>[];
  String message = '';
  double messageTime = 0;

  int get passed => finished ? Track.checkpointCount : (next - 1) % Track.checkpointCount;
  bool get offRoad => track.distanceToCenter(x, z) > Track.halfWidth;
  double get height => air > 0 ? sin(pi * (1 - air / jumpTime)) * 3.4 : 0;

  /// Metros avanzados en la vuelta, para saber quién va adelante.
  double get progress {
    if (finished) return Track.length;
    final count = track.points.length;
    final step = count ~/ Track.checkpointCount;
    final base = passed * step;
    var ahead = (_nearest() - base) % count;
    if (ahead > count ~/ 2) ahead = 0;
    return (base + min(ahead, step)) * Track.length / count;
  }

  void reset() {
    // Sale a un lado del centro, en la fila con los demás.
    heading = track.headingAt(0);
    x = track.points.first.x + cos(heading + pi / 2) * Rivals.playerStart;
    z = track.points.first.z - sin(heading + pi / 2) * Rivals.playerStart;
    speed = 0;
    steering = 0;
    next = 1;
    finished = false;
    time = boost = air = stun = shield = energy = messageTime = 0;
    gifts = hits = 0;
    message = '';
    sounds.clear();
    course.reset();
  }

  void useTurbo() {
    if (energy < 1 || finished) return;
    energy = 0;
    boost = turboTime;
    _say('¡TURBO!', 'turbo');
  }

  /// [steer] y [throttle] van de -1 a 1 (joystick).
  void update(double dt, double steer, double throttle) {
    time += dt;
    boost = max(0, boost - dt);
    air = max(0, air - dt);
    stun = max(0, stun - dt);
    shield = max(0, shield - dt);
    messageTime = max(0, messageTime - dt);

    final fast = boost > 0 || air > 0;
    final limit = fast ? boostSpeed : (offRoad ? offRoadSpeed : maxSpeed);
    if (boost > 0 && stun == 0) speed += 30 * dt;
    if (throttle > 0.05) {
      speed += 12 * throttle * (stun > 0 ? 0.3 : 1) * dt;
    } else if (throttle < -0.05) {
      speed += 24 * throttle * dt;
    } else {
      speed -= speed.sign * min(speed.abs(), 6 * dt);
    }
    if (speed > limit) speed = max(limit, speed - 30 * dt);
    speed = max(speed, -6);
    // Girar a la derecha reduce el rumbo; casi parado apenas gira.
    steering += (steer - steering) * min(1.0, 9 * dt);
    heading -= steering * 1.6 * dt * (speed / 9).clamp(-1.0, 1.0);
    x += cos(heading) * speed * dt;
    z -= sin(heading) * speed * dt;

    course.roll(time);
    _keepOnCourse(dt, steer);
    _walls();
    _touchItems();
    _checkProgress();
  }

  int _nearest() {
    final here = Point2(x, z);
    var nearest = 0;
    var best = double.infinity;
    for (var i = 0; i < track.points.length; i++) {
      final d = here.distanceTo(track.points[i]);
      if (d < best) {
        best = d;
        nearest = i;
      }
    }
    return nearest;
  }

  /// Endereza la moto y no la deja perderse en el bosque.
  void _keepOnCourse(double dt, double steer) {
    final i = _nearest();
    final road = track.headingAt(i);
    var angle = atan2(sin(heading - road), cos(heading - road));
    if (steer.abs() < 0.1) angle -= angle * min(1.0, 1.2 * dt);
    heading = road + angle.clamp(-maxAngle, maxAngle);

    final p = track.points[i];
    final away = Point2(x, z).distanceTo(p);
    // Al soltar el giro fuera de pista, la moto vuelve sola.
    if (steer.abs() < 0.1 && away > Track.halfWidth - 1 && speed > 1) {
      final back = min(1.0, 3.5 * dt / away);
      x += (p.x - x) * back;
      z += (p.z - z) * back;
    }
    if (away <= edge) return;
    x = p.x + (x - p.x) * edge / away;
    z = p.z + (z - p.z) * edge / away;
    speed = min(speed, offRoadSpeed + 4);
  }

  void _say(String text, [String? sound]) {
    if (sound != null) sounds.add(sound);
    message = text;
    messageTime = 1.4;
  }

  /// Las paredes de las construcciones no se pueden atravesar.
  void _walls() {
    for (final portal in course.portals) {
      final p = track.points[portal.sample];
      final h = track.headingAt(portal.sample);
      final along = (x - p.x) * cos(h) - (z - p.z) * sin(h);
      final side = (x - p.x) * cos(h + pi / 2) - (z - p.z) * sin(h + pi / 2);
      if (along.abs() < 1.5 && side.abs() < 3 && messageTime == 0) _say(portal.label, 'santa');
      if (along.abs() > 6.5 || side.abs() <= 8.6 || side.abs() > 17) continue;
      final push = side.sign * 8.6 - side;
      x += cos(h + pi / 2) * push;
      z -= sin(h + pi / 2) * push;
      speed *= 0.97;
    }
  }

  void _touchItems() {
    final here = Point2(x, z);
    for (final item in course.items) {
      if (item.gone) continue;
      final reach = item.kind.radius + _sledRadius;
      if (here.distanceTo(item.position) > reach) continue;
      switch (item.kind) {
        case ItemKind.regalo:
          item.gone = true;
          gifts++;
          final full = energy >= 1;
          energy = min(1, energy + 0.25);
          final ready = energy >= 1 && !full;
          _say(ready ? '¡Turbo listo!' : '+1 regalo', ready ? 'turbo_listo' : 'regalo');
        case ItemKind.rampa:
          if (air == 0 && speed > 8) {
            air = jumpTime;
            boost = max(boost, 1.1);
            _say('¡Salto!', 'salto');
          }
        default:
          // En el aire se salta por encima; tras un golpe hay un instante de gracia.
          if (air > 0 || shield > 0) continue;
          final cone = item.kind == ItemKind.cono;
          item.gone = cone;
          speed = cone ? speed * 0.6 : min(speed, 4);
          boost = 0;
          stun = cone ? 0.2 : 0.6;
          shield = 1.6;
          hits++;
          final ball = item.kind == ItemKind.bolanieve;
          _say(ball ? '¡Bola de nieve!' : '¡Choque!', ball ? 'bola' : 'choque');
      }
    }
  }

  /// Los puntos de control deben cruzarse en orden: así no se acorta la vuelta.
  void _checkProgress() {
    if (finished) return;
    final goal = track.checkpoints[next];
    final away = Point2(x, z).distanceTo(goal);
    if (next == 0) {
      // La meta es una línea: no basta con acercarse, hay que pasarla.
      final h = track.headingAt(0);
      final past = (x - goal.x) * cos(h) - (z - goal.z) * sin(h);
      if (past >= Track.finishPast && away <= edge + 3) finished = true;
    } else if (away <= Track.halfWidth + 3) {
      next = (next + 1) % Track.checkpointCount;
    }
  }

  /// Tras la meta la moto sigue sola y va frenando; el tiempo ya no corre.
  void coast(double dt) {
    speed = max(0, speed - 7 * dt);
    boost = air = stun = 0;
    _keepOnCourse(dt, 0);
    x += cos(heading) * speed * dt;
    z -= sin(heading) * speed * dt;
  }
}
