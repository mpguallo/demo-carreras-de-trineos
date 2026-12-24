import 'package:flutter/material.dart' show Color;

/// Colores de la hora del día. [night] va de 0 (día) a 1 (noche) y pasa por el
/// atardecer a la mitad.
class Daylight {
  const Daylight(this.night);
  final double night;

  static Color _mix(int day, int dusk, int dark, double n) =>
      n < 0.5 ? Color.lerp(Color(day), Color(dusk), n * 2)! : Color.lerp(Color(dusk), Color(dark), n * 2 - 1)!;

  Color get zenith => _mix(0xFF5E9BDD, 0xFF4C4A8C, 0xFF040920, night);
  Color get horizon => _mix(0xFFE4F1FF, 0xFFFFAE7A, 0xFF27386E, night);
  Color get sun => _mix(0xFFFFF8EC, 0xFFFF9A55, 0xFF7C9BE0, night);
  double get sunIntensity => night < 0.5 ? 1.5 - night : 1.0 - (night - 0.5) * 1.3;
  double get ambient => night < 0.5 ? 0.85 - night * 0.5 : 0.6 - (night - 0.5) * 0.52;

  /// Cuánto se han encendido las luces.
  double get lamps => ((night - 0.35) / 0.5).clamp(0.0, 1.0);

  /// Con "Día y noche" oscurece mientras se corre: a los 40 s ya es de noche.
  static Daylight at(String hour, double seconds) => Daylight(switch (hour) {
        'dia' => 0,
        'noche' => 1,
        _ => ((seconds - 8) / 32).clamp(0.0, 1.0),
      });
}
