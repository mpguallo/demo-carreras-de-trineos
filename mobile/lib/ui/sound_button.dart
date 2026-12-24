import 'package:flutter/material.dart';

import '../audio/audio.dart';

class SoundButton extends StatelessWidget {
  const SoundButton({super.key});

  @override
  Widget build(BuildContext context) => ValueListenableBuilder(
        valueListenable: Audio.muted,
        builder: (_, muted, _) => IconButton.filledTonal(
          tooltip: muted ? 'Activar sonido' : 'Silenciar',
          onPressed: Audio.toggleMute,
          icon: Icon(muted ? Icons.volume_off : Icons.volume_up),
        ),
      );
}
