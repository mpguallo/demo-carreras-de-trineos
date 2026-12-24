import 'package:flutter/material.dart';

/// Joystick virtual. Entrega (dirección, acelerador), cada uno de -1 a 1.
class Joystick extends StatefulWidget {
  const Joystick({super.key, required this.onChanged, this.size = 150});
  final void Function(double steer, double throttle) onChanged;
  final double size;

  @override
  State<Joystick> createState() => _JoystickState();
}

class _JoystickState extends State<Joystick> {
  Offset _knob = Offset.zero;

  void _move(Offset local) {
    final radius = widget.size / 2;
    var v = (local - Offset(radius, radius)) / radius;
    if (v.distance > 1) v = v / v.distance;
    setState(() => _knob = v);
    widget.onChanged(v.dx, -v.dy); // hacia arriba = acelerar
  }

  void _release() {
    setState(() => _knob = Offset.zero);
    widget.onChanged(0, 0);
  }

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onPanStart: (d) => _move(d.localPosition),
      onPanUpdate: (d) => _move(d.localPosition),
      onPanEnd: (_) => _release(),
      onPanCancel: _release,
      child: Container(
        width: widget.size,
        height: widget.size,
        decoration: const BoxDecoration(shape: BoxShape.circle, color: Color(0x66000000)),
        alignment: Alignment(_knob.dx * 0.7, _knob.dy * 0.7),
        child: Container(
          width: widget.size * 0.38,
          height: widget.size * 0.38,
          decoration: const BoxDecoration(shape: BoxShape.circle, color: Colors.white),
        ),
      ),
    );
  }
}
