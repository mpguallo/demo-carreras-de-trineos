import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:trineos/data/catalog.dart';
import 'package:trineos/data/garage.dart';
import 'package:trineos/game/course.dart';
import 'package:trineos/game/race.dart';
import 'package:trineos/game/rivals.dart';
import 'package:trineos/game/track.dart';

/// Conduce siguiendo el centro de la pista y devuelve los segundos de la vuelta.
double drive(Race race, {void Function()? onStep}) {
  const dt = 1 / 60;
  var seconds = 0.0;
  var nearest = 0;
  final points = race.track.points;
  while (!race.finished && seconds < 200) {
    final here = Point2(race.x, race.z);
    for (var k = 0; k < 20; k++) {
      final i = (nearest + 1) % points.length;
      if (here.distanceTo(points[i]) <= here.distanceTo(points[nearest])) nearest = i;
    }
    final aim = points[(nearest + 6) % points.length];
    var turn = atan2(-(aim.z - race.z), aim.x - race.x) - race.heading;
    turn = atan2(sin(turn), cos(turn));
    race
      ..useTurbo()
      ..update(dt, (-turn * 3).clamp(-1.0, 1.0), 1);
    seconds += dt;
    onStep?.call();
  }
  return seconds;
}

void main() {
  for (final info in tracks) {
    test('${info.name}: se puede completar y dura más de 40 s', () {
      final race = Race(Track(info));
      final seconds = drive(race);
      expect(race.finished, isTrue);
      expect(seconds, greaterThan(40));
      expect(seconds, lessThan(90));
    });

    test('${info.name}: la pista no se toca consigo misma', () {
      final points = Track(info).points;
      final apart = points.length ~/ 10;
      for (var i = 0; i < points.length; i += 3) {
        for (var j = i + apart; j < points.length && j < i + points.length - apart; j += 3) {
          expect(points[i].distanceTo(points[j]), greaterThan(Track.halfWidth * 2));
        }
      }
    });
  }

  for (final info in tracks) {
    // El servidor rechaza vueltas de menos de 40 s: ni el mejor turbo debe bajar de ahí.
    test('${info.name}: con regalos, rampas y turbo la vuelta sigue siendo válida', () {
      final race = Race(Track(info));
      // Sin golpes y recogiendo todos los regalos: el caso más rápido posible.
      race.course.items.removeWhere((i) => i.kind.isObstacle);
      for (final item in race.course.items.where((i) => i.kind == ItemKind.regalo)) {
        item.position = Race(Track(info)).track.points[item.sample];
      }
      expect(drive(race), greaterThan(41));
      expect(race.gifts, greaterThan(10));
    });

    test('${info.name}: los obstáculos fijos dejan libre el centro', () {
      final race = Race(Track(info));
      for (final item in race.course.items.where((i) => i.kind.isObstacle && i.kind != ItemKind.bolanieve)) {
        expect(race.track.distanceToCenter(item.position.x, item.position.z), greaterThan(item.kind.radius + 1));
      }
    });
  }

  Item place(Race race, ItemKind kind) {
    final item = Item(kind, 30, 0, race.track.points[30], 0);
    race.course.items
      ..clear()
      ..add(item);
    race
      ..x = item.position.x
      ..z = item.position.z
      ..speed = 20;
    return item;
  }

  test('chocar frena y por el aire se salta el obstáculo', () {
    final race = Race(Track(tracks.first));
    place(race, ItemKind.valla);
    race.update(0.001, 0, 0);
    expect(race.hits, 1);
    expect(race.speed, lessThanOrEqualTo(4));

    race.reset();
    place(race, ItemKind.valla);
    race
      ..air = 0.5
      ..update(0.001, 0, 0);
    expect(race.hits, 0);
  });

  test('cuatro regalos llenan el turbo y reiniciar lo vacía', () {
    final race = Race(Track(tracks.first));
    for (var i = 0; i < 4; i++) {
      final gift = place(race, ItemKind.regalo);
      race.update(0.001, 0, 0);
      expect(gift.gone, isTrue);
    }
    expect(race.energy, 1);
    race.useTurbo();
    expect(race.boost, Race.turboTime);
    race.reset();
    expect([race.energy, race.boost, race.gifts], [0, 0, 0]);
  });

  test('el garaje se guarda y se vuelve a leer', () {
    final garage = Garage(body: 0xFF123456, metal: 1, trail: 'fuego', accessories: {'renos'}, hour: 'noche');
    final back = Garage.decode(garage.encode());
    expect([back.body, back.skis, back.metal, back.trail, back.hour], [0xFF123456, null, 1, 'fuego', 'noche']);
    expect(back.accessories, {'renos'});
  });

  List<String> ids() => [for (final p in pilots) p.id];

  for (final info in tracks) {
    test('${info.name}: los cinco rivales terminan la vuelta en un tiempo creíble', () {
      final race = Race(Track(info));
      final rivals = Rivals(race.track, race.course, 'nico', ids());
      expect(rivals.list.map((r) => r.pilotId), isNot(contains('nico')));
      expect(rivals.list, hasLength(5));
      // El jugador va a la par: sigue la pista mientras los demás corren.
      const dt = 1 / 60;
      for (var i = 0; i < 60 * 100; i++) {
        race.time += dt;
        rivals.update(dt, race);
      }
      for (final r in rivals.list) {
        expect(r.finishTime, isNotNull);
        expect(r.finishTime, greaterThan(40));
        expect(r.finishTime, lessThan(80));
      }
      // Quien no se movió de la salida queda de último.
      expect(rivals.standings(race).last.pilotId, 'nico');
    });
  }

  test('el avance del jugador crece a lo largo de la vuelta', () {
    final race = Race(Track(tracks.first));
    race.course.items.clear();
    expect(race.progress, lessThan(5));
    var last = 0.0;
    var best = 0.0;
    drive(race, onStep: () {
      expect(race.progress, greaterThan(last - 8));
      last = race.progress;
      if (last > best) best = last;
    });
    expect(best, greaterThan(Track.length * 0.95));
    expect(race.progress, Track.length);
  });

  test('girando sin parar no hay trompos ni se sale del recorrido', () {
    final race = Race(Track(tracks.first));
    race.course.items.clear();
    for (var i = 0; i < 60 * 30; i++) {
      race.update(1 / 60, 1, 1);
      expect(race.track.distanceToCenter(race.x, race.z), lessThan(Race.edge + 0.5));
      final nearest = race.track.points.indexed.reduce((a, b) =>
          a.$2.distanceTo(Point2(race.x, race.z)) < b.$2.distanceTo(Point2(race.x, race.z)) ? a : b);
      final angle = race.heading - race.track.headingAt(nearest.$1);
      expect(atan2(sin(angle), cos(angle)).abs(), lessThan(Race.maxAngle + 0.2));
    }
  });

  test('al soltar el giro fuera de pista la moto vuelve sola', () {
    final race = Race(Track(tracks.first));
    race.course.items.clear();
    for (var i = 0; i < 60 * 4; i++) {
      race.update(1 / 60, 1, 1);
    }
    expect(race.offRoad, isTrue);
    for (var i = 0; i < 60 * 3; i++) {
      race.update(1 / 60, 0, 1);
    }
    expect(race.offRoad, isFalse);
  });

  test('la vuelta solo cuenta al cruzar la línea, y luego la moto sigue', () {
    final race = Race(Track(tracks.first));
    race.course.items.clear();
    final line = race.track.points.first;
    final h = race.track.headingAt(0);
    void at(double metres) => race
      ..next = 0
      ..x = line.x + cos(h) * metres
      ..z = line.z - sin(h) * metres
      ..heading = h
      ..speed = 0
      ..update(0.001, 0, 0);
    at(-6);
    expect(race.finished, isFalse);
    at(0);
    expect(race.finished, isFalse);
    at(Track.finishPast + 0.5);
    expect(race.finished, isTrue);

    final time = race.time;
    race.speed = 20;
    final x = race.x, z = race.z;
    for (var i = 0; i < 120; i++) {
      race.coast(1 / 60);
    }
    expect(Point2(x, z).distanceTo(Point2(race.x, race.z)), greaterThan(15));
    expect(race.time, time);
  });

  test('saltarse los puntos de control no termina la vuelta', () {
    final race = Race(Track(tracks.first));
    final finish = race.track.checkpoints.first;
    race
      ..x = finish.x
      ..z = finish.z
      ..update(0.01, 0, 0);
    expect(race.finished, isFalse);
  });
}
