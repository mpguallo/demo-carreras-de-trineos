import 'package:flutter/material.dart';

import '../audio/audio.dart';
import '../data/catalog.dart';
import '../data/garage.dart';
import '../data/local_db.dart';
import 'garage_screen.dart';
import 'how_to_play_screen.dart';
import 'leaderboard_screen.dart';
import 'selection_screen.dart';
import 'snowfall.dart';
import 'sound_button.dart';

/// Portada del juego.
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key, required this.db, required this.defaultServer});
  final LocalDb db;
  final String defaultServer;

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> with SingleTickerProviderStateMixin {
  late final pulse = AnimationController(vsync: this, duration: const Duration(milliseconds: 900))..repeat(reverse: true);

  @override
  void initState() {
    super.initState();
    Audio.music('musica_menu');
  }

  @override
  void dispose() {
    pulse.dispose();
    super.dispose();
  }

  void _open(Widget screen) {
    Audio.play('clic');
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => screen));
  }

  /// El garaje abre con el último piloto elegido.
  Future<void> _garage() async {
    final last = await widget.db.meta('pilot');
    final garage = await Garage.load(widget.db);
    if (mounted) _open(GarageScreen(db: widget.db, pilot: pilotById(last ?? pilots.first.id), garage: garage));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF10234A),
      body: LayoutBuilder(builder: (context, size) {
        final playButton = ScaleTransition(
          scale: Tween(begin: 0.96, end: 1.05).animate(CurvedAnimation(parent: pulse, curve: Curves.easeInOut)),
          child: _GameButton(
            label: 'JUGAR',
            icon: Icons.play_arrow_rounded,
            color: const Color(0xFFE8352B),
            big: true,
            onTap: () => _open(SelectionScreen(db: widget.db, defaultServer: widget.defaultServer)),
          ),
        );
        final garageButton = _GameButton(label: 'Garaje', icon: Icons.palette, color: const Color(0xFF1E9FB8), onTap: _garage);
        final helpButton = _GameButton(label: 'Cómo jugar', icon: Icons.help, color: const Color(0xFF7C4DDB), onTap: () => _open(const HowToPlayScreen()));
        final rankingButton = _GameButton(
          label: 'Clasificación',
          icon: Icons.emoji_events,
          color: const Color(0xFFE49B12),
          onTap: () => _open(LeaderboardScreen(db: widget.db, initialTrack: tracks.first, defaultServer: widget.defaultServer)),
        );
        final title = (size.maxWidth / 11).clamp(30.0, 84.0).clamp(30.0, size.maxHeight / 7);
        return Stack(fit: StackFit.expand, children: [
          Image.asset('assets/images/portada.png', fit: BoxFit.cover, alignment: Alignment.center),
          const DecoratedBox(
            decoration: BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
                stops: [0, 0.22, 0.8, 1],
                colors: [Color(0x800A1538), Color(0x00000000), Color(0x00000000), Color(0x990A1538)],
              ),
            ),
          ),
          const Snowfall(),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(children: [
                _Title(size: title),
                const Spacer(),
                // En pantalla ancha todo va en una fila para no tapar las motos.
                if (size.maxWidth > size.maxHeight)
                  // Si la ventana es angosta, la fila se encoge entera.
                  FittedBox(
                    fit: BoxFit.scaleDown,
                    child: Row(children: [
                      helpButton,
                      const SizedBox(width: 14),
                      garageButton,
                      const SizedBox(width: 22),
                      playButton,
                      const SizedBox(width: 22),
                      rankingButton,
                    ]),
                  )
                else ...[
                  playButton,
                  const SizedBox(height: 14),
                  Wrap(spacing: 12, runSpacing: 10, alignment: WrapAlignment.center, children: [helpButton, garageButton, rankingButton]),
                ],
              ]),
            ),
          ),
          const Positioned(top: 10, right: 10, child: SafeArea(child: SoundButton())),
        ]);
      }),
    );
  }
}

/// Título con borde grueso y sombra, como el de un videojuego.
class _Title extends StatelessWidget {
  const _Title({required this.size});
  final double size;

  Widget _line(String text, double fontSize, List<Color> colors) {
    final style = TextStyle(fontSize: fontSize, fontWeight: FontWeight.w900, fontStyle: FontStyle.italic, height: 1.05);
    return Stack(children: [
      Text(
        text,
        style: style.copyWith(
          foreground: Paint()
            ..style = PaintingStyle.stroke
            ..strokeWidth = fontSize * 0.2
            ..strokeJoin = StrokeJoin.round
            ..color = const Color(0xFF10234A),
          shadows: const [Shadow(offset: Offset(0, 6), blurRadius: 10, color: Color(0x99000000))],
        ),
      ),
      ShaderMask(
        shaderCallback: (rect) => LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: colors).createShader(rect),
        child: Text(text, style: style.copyWith(color: Colors.white)),
      ),
    ]);
  }

  @override
  Widget build(BuildContext context) => FittedBox(
        fit: BoxFit.scaleDown,
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          _line('CARRERAS DE', size * 0.62, const [Colors.white, Color(0xFFBFE4FF)]),
          _line('TRINEOS', size * 1.2, const [Color(0xFFFFF3A0), Color(0xFFFFA514), Color(0xFFE8352B)]),
        ]),
      );
}

class _GameButton extends StatelessWidget {
  const _GameButton({required this.label, required this.icon, required this.color, required this.onTap, this.big = false});
  final String label;
  final IconData icon;
  final Color color;
  final VoidCallback onTap;
  final bool big;

  @override
  Widget build(BuildContext context) => FilledButton.icon(
        style: FilledButton.styleFrom(
          backgroundColor: color,
          foregroundColor: Colors.white,
          side: const BorderSide(color: Colors.white, width: 3),
          elevation: 8,
          padding: EdgeInsets.symmetric(horizontal: big ? 46 : 22, vertical: big ? 18 : 13),
          textStyle: TextStyle(fontSize: big ? 30 : 17, fontWeight: FontWeight.w900),
        ),
        onPressed: onTap,
        icon: Icon(icon, size: big ? 38 : 22),
        label: Text(label),
      );
}
