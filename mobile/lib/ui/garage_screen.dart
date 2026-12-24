import 'package:flutter/material.dart';

import '../audio/audio.dart';
import '../data/catalog.dart';
import '../data/garage.dart';
import '../data/local_db.dart';
import 'game_style.dart';
import 'sled_preview.dart';
import 'sound_button.dart';

/// Garaje: la moto gira mientras se le cambian colores, estela y accesorios.
class GarageScreen extends StatefulWidget {
  const GarageScreen({super.key, required this.db, required this.pilot, required this.garage});
  final LocalDb db;
  final Pilot pilot;
  final Garage garage;

  @override
  State<GarageScreen> createState() => _GarageScreenState();
}

class _GarageScreenState extends State<GarageScreen> {
  Garage get garage => widget.garage;

  void _change(VoidCallback edit) {
    Audio.play('clic');
    setState(edit);
    garage.save(widget.db);
  }

  Widget _title(String text) => Padding(
        padding: const EdgeInsets.only(top: 12, bottom: 4),
        child: Text(text, style: Theme.of(context).textTheme.titleMedium),
      );

  /// Círculos de color; el primero vuelve al color original.
  Widget _swatches<T>(Iterable<(T, int)> options, T selected, void Function(T) pick) => Wrap(spacing: 8, runSpacing: 8, children: [
        for (final (value, color) in options)
          InkWell(
            onTap: () => _change(() => pick(value)),
            customBorder: const CircleBorder(),
            child: Container(
              width: 40,
              height: 40,
              decoration: BoxDecoration(
                color: Color(color),
                shape: BoxShape.circle,
                border: Border.all(color: value == selected ? accent : Colors.white24, width: value == selected ? 4 : 1),
              ),
              child: value == null ? const Icon(Icons.person, color: Colors.white, size: 18) : null,
            ),
          ),
      ]);

  @override
  Widget build(BuildContext context) {
    final own = widget.pilot.color.toARGB32();
    final colors = <(int?, int)>[(null, own), for (final c in Garage.colors) (c, c)];
    return Scaffold(
      appBar: AppBar(title: Text('Garaje de ${widget.pilot.name}'), actions: const [SoundButton(), SizedBox(width: 8)]),
      body: GameBackground(child: LayoutBuilder(builder: (context, size) {
        final preview = SledPreview(pilot: widget.pilot, garage: garage);
        final options = ListView(padding: const EdgeInsets.all(16), children: [
          _title('Color de la moto'),
          _swatches<int?>(colors, garage.body, (v) => garage.body = v),
          _title('Color de los esquís'),
          _swatches<int?>(colors, garage.skis, (v) => garage.skis = v),
          _title('Tubos y barras'),
          _swatches<int>([for (final (i, m) in Garage.metals.indexed) (i, m.$2)], garage.metal, (v) => garage.metal = v),
          _title('Estela'),
          Wrap(spacing: 8, children: [
            for (final e in Garage.trails.entries)
              ChoiceChip(label: Text(e.value), selected: garage.trail == e.key, onSelected: (_) => _change(() => garage.trail = e.key)),
          ]),
          _title('Accesorios'),
          Wrap(spacing: 8, runSpacing: 4, children: [
            for (final e in Garage.extras.entries)
              FilterChip(
                label: Text(e.value),
                selected: garage.accessories.contains(e.key),
                onSelected: (on) => _change(() => on ? garage.accessories.add(e.key) : garage.accessories.remove(e.key)),
              ),
          ]),
        ]);
        return size.maxWidth > size.maxHeight
            ? Row(children: [Expanded(child: preview), Expanded(child: options)])
            : Column(children: [SizedBox(height: size.maxHeight * 0.42, width: double.infinity, child: preview), Expanded(child: options)]);
      })),
    );
  }
}
