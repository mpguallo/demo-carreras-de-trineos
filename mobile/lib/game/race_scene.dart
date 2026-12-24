import 'dart:math';

import 'package:flutter/material.dart' show Color, Colors;
import 'package:flutter_scene/scene.dart';
import 'package:vector_math/vector_math.dart' as vm;

import '../data/catalog.dart';
import '../data/garage.dart';
import 'course.dart';
import 'daylight.dart';
import 'race.dart';
import 'rivals.dart';
import 'sled.dart';
import 'track.dart';

/// Construye la pista nevada con su recorrido y coloca la moto con su piloto.
class RaceScene {
  RaceScene(this.garage);

  final Garage garage;
  final scene = Scene();
  final car = Node(name: 'carro');

  final _items = <Item, Node>{};
  final _rivals = <String, Node>{};
  final _sun = DirectionalLight(direction: vm.Vector3(-0.4, -1.0, -0.35));
  final _headlight = PointLight(color: vm.Vector3(1.0, 0.86, 0.62), intensity: 0, range: 26);
  final _lamps = <PointLight>[];
  final _puffs = <({Node node, double born})>[];
  var _puff = 0;
  double _clock = 0, _lastPuff = 0, _wide = 0;
  double? _view;

  static Future<RaceScene> load(Race race, Rivals rivals, Pilot pilot, Garage garage) async {
    await Scene.initializeStaticResources();
    final s = RaceScene(garage);
    s.car.add(await buildSled(pilot, garage));
    s.car.add(Node()
      ..position = vm.Vector3(5, 2.5, 0)
      ..addComponent(PointLightComponent(s._headlight)));
    s.scene.add(s.car);
    s.scene.directionalLight = s._sun;
    s.scene.fog
      ..mode = FogMode.linear
      ..start = 110
      ..end = 520
      ..enabled = true;
    s._buildTrack(race.track);
    await s._decorate(race.track, race.course);
    await s._buildCourse(race.track, race.course);
    s._buildTrail();
    for (final rival in rivals.list) {
      final node = await buildRival(pilotById(rival.pilotId));
      s._rivals[rival.pilotId] = node;
      s.scene.add(node);
    }
    return s;
  }

  static PhysicallyBasedMaterial _matte(Color color) => PhysicallyBasedMaterial()
    ..baseColorFactor = color.toLinearRgba()
    ..metallicFactor = 0
    ..roughnessFactor = 0.95;

  void _put(Mesh mesh, double x, double y, double z) {
    scene.add(Node(mesh: mesh)..position = vm.Vector3(x, y, z));
  }

  void _buildTrack(Track track) {
    _put(Mesh(CuboidGeometry(vm.Vector3(900, 1, 900)), _matte(track.info.ground)), 0, -0.6, 0);

    final path = PolylinePath([for (final p in track.points) vm.Vector3(p.x, 0.02, p.z)], closed: true);
    final road = _matte(const Color(0xFFB2C6D9))..doubleSided = true;
    scene.add(Node(mesh: Mesh(RibbonGeometry(path, width: Track.halfWidth * 2, stations: 480), road)));

    // Huellas de esquí marcadas en la nieve.
    final trackPaint = _matte(const Color(0xFF93ADC6))..doubleSided = true;
    for (final offset in [-3.2, -2.2, 2.2, 3.2]) {
      final line = PolylinePath([
        for (var i = 0; i < track.points.length; i++)
          vm.Vector3(track.points[i].x + cos(track.headingAt(i) + pi / 2) * offset, 0.05,
              track.points[i].z - sin(track.headingAt(i) + pi / 2) * offset),
      ], closed: true);
      scene.add(Node(mesh: Mesh(RibbonGeometry(line, width: 0.35, stations: 480), trackPaint)));
    }

    _buildFinish(track);

    // Montículos de nieve que marcan los bordes de la pista.
    final bank = Mesh(SphereGeometry(radius: 1.0), _matte(const Color(0xFFF6FAFF)));
    final random = Random(track.info.id.hashCode);
    for (var i = 0; i < track.points.length; i += 3) {
      final p = track.points[i];
      final side = track.headingAt(i) + pi / 2;
      for (final s in [-1.0, 1.0]) {
        final off = s * (Track.halfWidth + 1.4);
        final x = p.x + cos(side) * off, z = p.z - sin(side) * off;
        final size = 0.9 + random.nextDouble() * 0.8;
        scene.add(Node(mesh: bank)
          ..position = vm.Vector3(x, 0, z)
          ..scale = vm.Vector3(size * 1.4, size * 0.55, size * 1.4));
      }
    }
  }

  /// Línea de meta a cuadros; el arco es un modelo aparte.
  void _buildFinish(Track track) {
    final heading = track.headingAt(0);
    final start = track.points.first;
    // Nodo orientado con la pista: +X avanza y Z cruza de un borde al otro.
    final arch = Node()
      ..position = vm.Vector3(start.x, 0, start.z)
      ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), heading);
    void part(Mesh mesh, double x, double y, double z) => arch.add(Node(mesh: mesh)..position = vm.Vector3(x, y, z));

    final squares = [
      Mesh(CuboidGeometry(vm.Vector3(1, 0.06, 1)), _matte(Colors.white)),
      Mesh(CuboidGeometry(vm.Vector3(1, 0.06, 1)), _matte(const Color(0xFF15151A))),
    ];
    for (var i = 0; i < 16; i++) {
      final z = -Track.halfWidth + 0.5 + i;
      for (var row = 0; row < 2; row++) {
        part(squares[(i + row) % 2], row.toDouble(), 0.05, z);
      }
    }
    scene.add(arch);
  }

  Node _place(Node model, double x, double z, double turn, [double size = 1, double y = 0]) {
    final node = Node()
      ..position = vm.Vector3(x, y, z)
      ..rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), turn)
      ..scale = vm.Vector3.all(size)
      ..add(model.clone());
    scene.add(node);
    return node;
  }

  /// Pinos, cabañas, muñecos, faroles, cascada de hielo y montañas.
  Future<void> _decorate(Track track, Course course) async {
    final pine = await loadGlb('assets/models/pino.glb');
    final cabin = await loadGlb('assets/models/esc_cabana.glb');
    final snowman = await loadGlb('assets/models/muneco.glb');
    final rock = await loadGlb('assets/models/roca.glb');
    final mountain = await loadGlb('assets/models/monte.glb');
    final tree = await loadGlb('assets/models/esc_arbol.glb');
    final lamp = await loadGlb('assets/models/esc_farol.glb');
    final sign = await loadGlb('assets/models/esc_letrero.glb');
    final falls = await loadGlb('assets/models/esc_cascada_hielo.glb');
    final finish = await loadGlb('assets/models/esc_meta.glb');
    _place(finish, track.points.first.x, track.points.first.z, track.headingAt(0));
    final random = Random(track.info.id.hashCode + 1);

    /// Lugares reservados para construcciones grandes.
    bool taken(double x, double z, double radius) =>
        Point2(x, z).distanceTo(track.points.first) < radius + 2 ||
        course.portals.any((p) => Point2(x, z).distanceTo(track.points[p.sample]) < radius);

    /// Coloca un modelo al lado de la muestra [i], solo si no invade la pista.
    /// Con [face] su frente mira hacia la pista.
    void beside(Node model, int i, double distance, double side, double size, {double clearance = 5, bool face = false}) {
      final p = track.points[i % track.points.length];
      final normal = track.headingAt(i) + pi / 2;
      final x = p.x + cos(normal) * side * distance, z = p.z - sin(normal) * side * distance;
      if (track.distanceToCenter(x, z) < Track.halfWidth + clearance || taken(x, z, 24)) return;
      final turn = face ? atan2(p.x - x, p.z - z) : random.nextDouble() * 2 * pi;
      _place(model, x, z, turn, size);
    }

    for (var i = 0; i < track.points.length; i += 5) {
      beside(pine, i, Track.halfWidth + 8 + random.nextDouble() * 9, random.nextBool() ? 1 : -1, 0.8 + random.nextDouble() * 0.7);
      if (i % 10 == 0) {
        beside(pine, i + 2, Track.halfWidth + 24 + random.nextDouble() * 24, random.nextBool() ? 1 : -1, 1.1 + random.nextDouble() * 0.8);
      }
    }
    for (var i = 20; i < track.points.length; i += 80) {
      final side = i % 160 == 20 ? 1.0 : -1.0;
      beside(cabin, i, Track.halfWidth + 15, side, 1.15, clearance: 8, face: true);
      beside(tree, i + 25, Track.halfWidth + 7, side, 1.0, clearance: 4);
      beside(snowman, i + 40, Track.halfWidth + 5, -side, 1.0, clearance: 3, face: true);
      beside(rock, i + 55, Track.halfWidth + 6, side, 1.2, clearance: 3);
    }
    for (var i = 10; i < track.points.length; i += 32) {
      beside(lamp, i, Track.halfWidth + 2.6, i % 64 == 10 ? 1 : -1, 1.0, clearance: 2, face: true);
    }
    // La cascada de hielo, junto a la pista.
    beside(falls, 200 + track.info.wobbles * 6, Track.halfWidth + 15, track.info.lobes.isEven ? 1 : -1, 1.3, clearance: 8, face: true);
    // Letreros que se leen al llegar.
    for (final i in const [18, 137, 258, 378]) {
      final p = track.points[i];
      final side = track.headingAt(i) + pi / 2;
      _place(sign, p.x - cos(side) * (Track.halfWidth + 3), p.z + sin(side) * (Track.halfWidth + 3), track.headingAt(i) - pi / 2);
    }
    for (var i = 0; i < 10; i++) {
      final a = 2 * pi * i / 10;
      _place(mountain, cos(a) * 340, sin(a) * 340, random.nextDouble() * 2 * pi, 0.9 + random.nextDouble() * 0.6);
    }
  }

  /// Construcciones que se cruzan, arcos de control, obstáculos y premios.
  Future<void> _buildCourse(Track track, Course course) async {
    void across(Node model, int sample) {
      final p = track.points[sample];
      _place(model, p.x, p.z, track.headingAt(sample));
    }

    for (final portal in course.portals) {
      across(await loadGlb('assets/models/esc_${portal.name}.glb'), portal.sample);
      final p = track.points[portal.sample];
      final light = PointLight(color: vm.Vector3(1.0, 0.7, 0.35), intensity: 0, range: 34);
      _lamps.add(light);
      scene.add(Node()
        ..position = vm.Vector3(p.x, 8, p.z)
        ..addComponent(PointLightComponent(light)));
    }
    final arch = await loadGlb('assets/models/esc_arco.glb');
    for (final sample in Course.arches) {
      across(arch, sample);
    }

    final models = <ItemKind, Node>{
      for (final kind in {for (final item in course.items) item.kind}) kind: await loadGlb(kind.model),
    };
    for (final item in course.items) {
      _items[item] = _place(models[item.kind]!, item.position.x, item.position.z, item.heading);
    }
  }

  /// Bolitas que salen de la oruga; se reutilizan para no crear nodos al correr.
  void _buildTrail() {
    const colors = {
      'nieve': [Color(0xFFFFFFFF)],
      'fuego': [Color(0xFFFFD43B), Color(0xFFFF8A1E), Color(0xFFE8361C)],
      'hielo': [Color(0xFF9FF1FF), Color(0xFF45B8FF)],
      'arcoiris': [Color(0xFFFF4B4B), Color(0xFFFFB02E), Color(0xFFFFEF3D), Color(0xFF4CD964), Color(0xFF35A7FF), Color(0xFFA463F2)],
    };
    final palette = colors[garage.trail] ?? colors['nieve']!;
    final shape = SphereGeometry(radius: 0.32, segments: 8, rings: 6);
    final meshes = [
      for (final c in palette) Mesh(shape, UnlitMaterial()..baseColorFactor = c.toLinearRgba()),
    ];
    for (var i = 0; i < 42; i++) {
      final node = Node(mesh: meshes[i % meshes.length])..visible = false;
      scene.add(node);
      _puffs.add((node: node, born: -10));
    }
  }

  void _trail(Race race) {
    final forward = vm.Vector3(cos(race.heading), 0, -sin(race.heading));
    final across = vm.Vector3(sin(race.heading), 0, cos(race.heading));
    if (race.speed > 6 && _clock - _lastPuff > (race.boost > 0 ? 0.015 : 0.04)) {
      _lastPuff = _clock;
      final spread = ((_puff * 7) % 5 - 2) * 0.28;
      final at = vm.Vector3(race.x, 0.5 + race.height, race.z) - forward * 2.4 + across * spread;
      _puffs[_puff].node.position = at;
      _puffs[_puff] = (node: _puffs[_puff].node, born: _clock);
      _puff = (_puff + 1) % _puffs.length;
    }
    for (final puff in _puffs) {
      final age = (_clock - puff.born) / 0.7;
      puff.node.visible = age < 1;
      if (age < 1) puff.node.scale = vm.Vector3.all((1 - age) * (race.boost > 0 ? 1.8 : 1.0));
    }
  }

  /// Actualiza moto, premios, bolas, estela y luces. Devuelve la hora del día.
  Daylight place(Race race, Rivals rivals, double dt) {
    _clock += dt;
    for (final r in rivals.list) {
      final node = _rivals[r.pilotId]!;
      node.position = vm.Vector3(r.x, r.height, r.z);
      node.rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), r.heading);
    }
    // Sacudida corta tras un golpe.
    final shake = race.stun > 0 ? sin(_clock * 45) * 0.22 * race.stun : 0.0;
    car.position = vm.Vector3(race.x, race.height, race.z);
    car.rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), race.heading + shake) *
        vm.Quaternion.axisAngle(vm.Vector3(0, 0, 1), race.air > 0 ? (race.air / Race.jumpTime - 0.5) * 0.45 : 0);

    for (final MapEntry(key: item, value: node) in _items.entries) {
      node.visible = !item.gone;
      if (item.gone) continue;
      if (item.kind == ItemKind.regalo) {
        node.position = vm.Vector3(item.position.x, 1.5 + sin(_clock * 3 + item.sample) * 0.3, item.position.z);
        node.rotation = vm.Quaternion.axisAngle(vm.Vector3(0, 1, 0), _clock * 2);
      } else if (item.kind == ItemKind.bolanieve) {
        node.position = vm.Vector3(item.position.x, 1.35, item.position.z);
        node.rotation = vm.Quaternion.axisAngle(vm.Vector3(cos(item.heading), 0, -sin(item.heading)), _clock * 4);
      }
    }
    _trail(race);

    final light = Daylight.at(garage.hour, race.time);
    final sun = light.sun;
    _sun
      ..color = vm.Vector3(sun.r, sun.g, sun.b)
      ..intensity = light.sunIntensity;
    scene.environmentIntensity = light.ambient;
    final haze = light.horizon.toLinearRgba();
    scene.fog.color = vm.Vector3(haze.x, haze.y, haze.z);
    _headlight.intensity = light.lamps * 45;
    for (final lamp in _lamps) {
      lamp.intensity = light.lamps * 120;
    }
    return light;
  }

  /// Cámara que sigue a la moto desde atrás; con turbo se abre el ángulo.
  PerspectiveCamera camera(Race race) {
    _wide += ((race.boost > 0 ? 1.0 : 0.0) - _wide) * 0.08;
    // La cámara alcanza a la moto poco a poco, para que el mundo no dé tirones.
    var view = _view ?? race.heading;
    view += atan2(sin(race.heading - view), cos(race.heading - view)) * (race.time == 0 ? 1 : 0.1);
    _view = view;
    final forward = vm.Vector3(cos(view), 0, -sin(view));
    final at = vm.Vector3(race.x, race.height * 0.6, race.z);
    return PerspectiveCamera(
      fovRadiansY: (45 + _wide * 14) * pi / 180,
      position: at - forward * 13 + vm.Vector3(0, 6.6, 0),
      target: at + forward * 6 + vm.Vector3(0, 2.2, 0),
    );
  }
}
