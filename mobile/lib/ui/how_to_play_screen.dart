import 'package:flutter/material.dart';

import 'game_style.dart';

/// Controles y reglas de la carrera. Las cifras salen de `game/race.dart`.
class HowToPlayScreen extends StatelessWidget {
  const HowToPlayScreen({super.key});

  static const _cards = [
    (Icons.gamepad, Color(0xFF3B82F6), 'Controles', [
      'Joystick: arriba acelera, abajo frena y los lados giran.',
      'Teclado: flechas para manejar y barra espaciadora para el turbo.',
      'Arriba a la derecha puedes silenciar el sonido.',
    ]),
    (Icons.card_giftcard, Color(0xFFE8352B), 'Regalos', [
      'Pasa por encima de los regalos para recogerlos.',
      'Cada uno llena una cuarta parte de la barra de turbo.',
    ]),
    (Icons.bolt, Color(0xFFF08C12), 'Turbo', [
      'Con 4 regalos el botón del rayo se enciende.',
      'Púlsalo (o la barra espaciadora) para salir disparado unos segundos.',
      'Guárdalo para las rectas. Un choque lo corta.',
    ]),
    (Icons.trending_up, Color(0xFF8B5CF6), 'Rampas y obstáculos', [
      'Las rampas te hacen saltar con impulso.',
      'En el aire pasas por encima de los obstáculos.',
      'Chocar con vallas, hielo, troncos, llantas o bolas de nieve te frena. Los conos frenan menos.',
    ]),
    (Icons.emoji_events, Color(0xFF16A36A), 'Cómo ganar', [
      'Corres contra los otros cinco pilotos.',
      'Pasa por los 12 controles en orden y cruza la línea de meta.',
      'Al final pulsa «Registrar vuelta» para aparecer en la clasificación.',
    ]),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: GameBackground(
        child: SafeArea(
          child: Column(children: [
            const Padding(
              padding: EdgeInsets.fromLTRB(8, 4, 8, 4),
              child: Row(children: [
                BackButton(),
                Expanded(child: Center(child: OutlinedTitle('CÓMO JUGAR', size: 34, color: accent))),
                SizedBox(width: 48),
              ]),
            ),
            Expanded(
              child: LayoutBuilder(builder: (context, size) {
                final columns = size.maxWidth > 900 ? 3 : (size.maxWidth > 600 ? 2 : 1);
                final width = (size.maxWidth.clamp(0, 1100) - 24 - 12 * (columns - 1)) / columns;
                return SingleChildScrollView(
                  padding: const EdgeInsets.all(12),
                  child: Center(
                    child: Wrap(spacing: 12, runSpacing: 12, alignment: WrapAlignment.center, children: [
                      for (final (icon, color, title, lines) in _cards) SizedBox(width: width, child: _card(icon, color, title, lines)),
                    ]),
                  ),
                );
              }),
            ),
          ]),
        ),
      ),
    );
  }

  Widget _card(IconData icon, Color color, String title, List<String> lines) => Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(color: panel, borderRadius: BorderRadius.circular(20), border: Border.all(color: color, width: 3)),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            CircleAvatar(radius: 24, backgroundColor: color, child: Icon(icon, size: 30, color: Colors.white)),
            const SizedBox(width: 12),
            Expanded(child: Text(title, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w900, color: accent))),
          ]),
          const SizedBox(height: 10),
          for (final line in lines)
            Padding(
              padding: const EdgeInsets.only(bottom: 6),
              child: Text('• $line', style: const TextStyle(fontSize: 15, height: 1.3, color: Colors.white)),
            ),
        ]),
      );
}
