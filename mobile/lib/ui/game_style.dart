import 'package:flutter/material.dart';

/// Colores y piezas comunes de los menús.
const navy = Color(0xFF0A1538);
const panel = Color(0xCC14265C);
const accent = Color(0xFFFFC928);

final gameTheme = ThemeData(
  colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF3B82F6), brightness: Brightness.dark),
  scaffoldBackgroundColor: const Color(0xFF122450),
  appBarTheme: const AppBarTheme(backgroundColor: navy, foregroundColor: Colors.white),
);

/// Ilustración de la portada desenfocada y oscurecida.
class GameBackground extends StatelessWidget {
  const GameBackground({super.key, required this.child});
  final Widget child;

  @override
  Widget build(BuildContext context) => Stack(fit: StackFit.expand, children: [
        Image.asset('assets/images/portada.png', fit: BoxFit.cover),
        const DecoratedBox(
          decoration: BoxDecoration(
            gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Color(0xF20A1538), Color(0xD91B2F6E)]),
          ),
        ),
        child,
      ]);
}

/// Texto grueso inclinado con borde, como en los rótulos de un juego.
class OutlinedTitle extends StatelessWidget {
  const OutlinedTitle(this.text, {super.key, required this.size, this.color = Colors.white});
  final String text;
  final double size;
  final Color color;

  @override
  Widget build(BuildContext context) {
    final style = TextStyle(fontSize: size, fontWeight: FontWeight.w900, fontStyle: FontStyle.italic, height: 1.1);
    return FittedBox(
      fit: BoxFit.scaleDown,
      child: Stack(children: [
        Text(
          text,
          style: style.copyWith(
            foreground: Paint()
              ..style = PaintingStyle.stroke
              ..strokeWidth = size * 0.18
              ..strokeJoin = StrokeJoin.round
              ..color = navy,
          ),
        ),
        ExcludeSemantics(child: Text.rich(TextSpan(text: text), style: style.copyWith(color: color))),
      ]),
    );
  }
}
