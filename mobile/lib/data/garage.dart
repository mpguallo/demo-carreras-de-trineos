import 'dart:convert';

import 'local_db.dart';

/// Cómo quiere ver el jugador su moto. Es local: no cambia los tiempos ni se
/// envía al servidor.
class Garage {
  Garage({this.body, this.skis, this.metal = 0, this.trail = 'nieve', Set<String>? accessories, this.hour = 'cambiante'})
      : accessories = accessories ?? {};

  /// Colores ARGB; `null` usa el color del piloto.
  int? body;
  int? skis;
  int metal;
  String trail;
  Set<String> accessories;

  /// 'cambiante', 'dia' o 'noche'.
  String hour;

  static const colors = [
    0xFFC81E23, 0xFFF07D19, 0xFFE5AD22, 0xFF4CAF50, 0xFF1EB9C3, 0xFF2463D1, //
    0xFF8246B9, 0xFFE8559A, 0xFFF2F4F8, 0xFF23252B,
  ];

  /// Nombre y color de los tubos; el primero deja el metal original.
  static const metals = [('Cromo', 0xFFE4E8F0), ('Oro', 0xFFE8B83C), ('Cobre', 0xFFC8734A), ('Negro', 0xFF2A2C33), ('Rosa', 0xFFF07AB0)];
  static const trails = {'nieve': 'Nieve', 'fuego': 'Fuego', 'hielo': 'Hielo', 'arcoiris': 'Arcoíris'};
  static const extras = {'luces': 'Luces navideñas', 'renos': 'Cuernos de reno', 'bandera': 'Bandera', 'saco': 'Saco de regalos'};
  static const hours = {'cambiante': 'Día y noche', 'dia': 'Día', 'noche': 'Noche'};

  String encode() => jsonEncode({
        'body': body,
        'skis': skis,
        'metal': metal,
        'trail': trail,
        'accessories': accessories.toList(),
        'hour': hour,
      });

  static Garage decode(String? text) {
    if (text == null) return Garage();
    final j = jsonDecode(text) as Map<String, dynamic>;
    return Garage(
      body: j['body'] as int?,
      skis: j['skis'] as int?,
      metal: j['metal'] as int? ?? 0,
      trail: j['trail'] as String? ?? 'nieve',
      accessories: {...(j['accessories'] as List? ?? const []).cast<String>()},
      hour: j['hour'] as String? ?? 'cambiante',
    );
  }

  static Future<Garage> load(LocalDb db) async => decode(await db.meta('garage'));
  Future<void> save(LocalDb db) => db.setMeta('garage', encode());
}
