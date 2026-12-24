import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/foundation.dart';

/// Música, efectos y motor. Un fallo de audio nunca debe romper el juego.
class Audio {
  Audio._();

  /// Se activa en `main`; las pruebas corren en silencio.
  static bool enabled = false;
  static final muted = ValueNotifier(false);

  static final Map<String, AudioPlayer> _effects = {};
  static AudioPlayer? _music, _engine;
  static String? _track;
  static var _unlocked = false;
  static double _engineRate = 0;

  static Future<void> _quietly(Future<void> Function() action) async {
    if (!enabled) return;
    try {
      await action();
    } catch (e) {
      debugPrint('audio: $e');
    }
  }

  /// El navegador no deja sonar nada hasta el primer toque.
  static void unlock() {
    if (_unlocked || !enabled) return;
    _unlocked = true;
    final track = _track;
    _track = null;
    if (track != null) music(track);
  }

  static Future<void> music(String name) => _quietly(() async {
        if (_track == name) return;
        _track = name;
        if (muted.value) return;
        final player = _music ??= AudioPlayer();
        await player.stop();
        await player.setReleaseMode(ReleaseMode.loop);
        await player.play(AssetSource('audio/$name.wav'), volume: 0.45);
      });

  static Future<void> play(String name, {double volume = 0.8}) => _quietly(() async {
        if (muted.value) return;
        final player = _effects[name] ??= AudioPlayer();
        await player.stop();
        await player.play(AssetSource('audio/$name.wav'), volume: volume);
      });

  /// [power] va de 0 (parado) a 1 (a fondo): cambia el tono del motor.
  static void engine(double power) {
    final rate = (0.8 + power.clamp(0.0, 1.4) * 0.9);
    if (!enabled || muted.value || (rate - _engineRate).abs() < 0.08) return;
    final starting = _engineRate == 0;
    _engineRate = rate;
    _quietly(() async {
      final player = _engine ??= AudioPlayer();
      if (starting) {
        await player.setReleaseMode(ReleaseMode.loop);
        await player.play(AssetSource('audio/motor.wav'), volume: 0.22);
      }
      await player.setPlaybackRate(rate);
    });
  }

  static Future<void> stopEngine() {
    _engineRate = 0;
    return _quietly(() async => _engine?.stop());
  }

  static Future<void> toggleMute() async {
    muted.value = !muted.value;
    if (muted.value) {
      _engineRate = 0;
      await _quietly(() async {
        await _music?.stop();
        await _engine?.stop();
        for (final player in _effects.values) {
          await player.stop();
        }
      });
    } else {
      final track = _track;
      _track = null;
      if (track != null) await music(track);
    }
  }
}
