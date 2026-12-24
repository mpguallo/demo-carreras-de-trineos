import 'dart:ui';

/// Pilotos y circuitos. Los `id` deben coincidir con los del backend
/// (backend/src/business/catalog.rs), que es quien los valida.
class Pilot {
  const Pilot(this.id, this.name, this.color);
  final String id;
  final String name;

  /// Color de la carrocería de su moto.
  final Color color;

  String get portrait => 'assets/images/$id.png';
  String get model => 'assets/models/$id.glb';
}

class TrackInfo {
  const TrackInfo(this.id, this.name, this.lobes, this.depth, this.wobbles, this.wobble, this.stretch, this.ground);
  final String id;
  final String name;

  // Forma del recorrido: r(a) = 1 + depth·sin(lobes·a) + wobble·cos(wobbles·a).
  final int lobes;
  final double depth;
  final int wobbles;
  final double wobble;
  final double stretch;

  final Color ground;
}

const pilots = [
  Pilot('nico', 'Nico Escarcha', Color(0xFF1EB9C3)),
  Pilot('luna', 'Luna Boreal', Color(0xFFF07D19)),
  Pilot('teo', 'Teo Jengibre', Color(0xFFC81E23)),
  Pilot('mila', 'Mila Canela', Color(0xFF8246B9)),
  Pilot('bruno', 'Bruno Ventisca', Color(0xFF6B7F3A)),
  Pilot('sofi', 'Sofi Estrella', Color(0xFFE5AD22)),
];

const tracks = [
  TrackInfo('aldea', 'Aldea Nevada', 2, 0.14, 3, 0.04, 1.0, Color(0xFFE8F1F8)),
  TrackInfo('bosque', 'Bosque de Pinos', 3, 0.17, 5, 0.03, 1.0, Color(0xFFDCEBE3)),
  TrackInfo('lago', 'Lago Congelado', 2, 0.07, 4, 0.03, 1.55, Color(0xFFBFE3F5)),
  TrackInfo('fabrica', 'Fábrica de Juguetes', 4, 0.13, 2, 0.08, 1.0, Color(0xFFF3E9E4)),
  TrackInfo('aurora', 'Montaña Aurora', 5, 0.11, 2, 0.11, 1.2, Color(0xFFD9DDF5)),
];

Pilot pilotById(String id) => pilots.firstWhere((p) => p.id == id);
TrackInfo trackById(String id) => tracks.firstWhere((t) => t.id == id);
