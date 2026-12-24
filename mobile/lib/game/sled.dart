import 'package:flutter/material.dart' show Color;
import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_scene/scene.dart';

import '../data/catalog.dart';
import '../data/garage.dart';

Future<Node> loadGlb(String asset) async {
  final data = await rootBundle.load(asset);
  return Node.fromGlbBytes(data.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes));
}

/// Moto + piloto + lo elegido en el garaje.
Future<Node> buildSled(Pilot pilot, Garage garage) async {
  // Copia: el jugador puede cambiar accesorios mientras esto carga.
  final extras = [...garage.accessories];
  final moto = await loadGlb('assets/models/moto.glb');
  final body = garage.body == null ? pilot.color : Color(garage.body!);
  _paint(moto, 'Carroceria', body, 0.1, 0.3);
  _paint(moto, 'Esquis', garage.skis == null ? body : Color(garage.skis!), 0.1, 0.3);
  if (garage.metal > 0) {
    final color = Color(Garage.metals[garage.metal].$2);
    _paint(moto, 'dt_cromo', color, 0.8, 0.25);
    _paint(moto, 'dt_aluminio', color, 0.7, 0.35);
  }
  final sled = Node(name: 'trineo')
    ..add(moto)
    ..add(await loadGlb(pilot.model));
  for (final extra in extras) {
    sled.add(await loadGlb('assets/models/acc_$extra.glb'));
  }
  return sled;
}

/// Moto de un competidor: versión ligera, porque hay cinco a la vez.
Future<Node> buildRival(Pilot pilot) async {
  final moto = await loadGlb('assets/models/moto_lite.glb');
  _paint(moto, 'Carroceria', pilot.color, 0.1, 0.3);
  _paint(moto, 'Esquis', pilot.color, 0.1, 0.3);
  return Node(name: 'rival')
    ..add(moto)
    ..add(await loadGlb('assets/models/${pilot.id}_lite.glb'));
}

/// Cambia el material de un nodo de la moto exportada desde Blender.
void _paint(Node moto, String name, Color color, double metallic, double roughness) {
  final node = moto.name == name ? moto : moto.getChildByName(name);
  final geometry = node?.mesh?.primitives.first.geometry;
  if (geometry == null) return;
  node!.mesh = Mesh(
    geometry,
    PhysicallyBasedMaterial()
      ..baseColorFactor = color.toLinearRgba()
      ..metallicFactor = metallic
      ..roughnessFactor = roughness,
  );
}
