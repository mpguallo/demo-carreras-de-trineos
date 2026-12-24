import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import 'audio/audio.dart';
import 'data/db_factory_io.dart' if (dart.library.js_interop) 'data/db_factory_web.dart';
import 'data/local_db.dart';
import 'ui/game_style.dart';
import 'ui/home_screen.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  setUpDatabaseFactory();
  Audio.enabled = true;
  final db = await LocalDb.open();
  // 10.0.2.2 es "el PC" visto desde el emulador de Android.
  final onAndroid = !kIsWeb && defaultTargetPlatform == TargetPlatform.android;
  final server = LocalDb.defaultServer.isNotEmpty
      ? LocalDb.defaultServer
      : (onAndroid ? 'http://10.0.2.2:8088' : 'http://localhost:8088');
  runApp(MaterialApp(
    title: 'Carreras de trineos',
    debugShowCheckedModeBanner: false,
    theme: gameTheme,
    // El primer toque desbloquea el sonido en el navegador.
    builder: (_, child) => Listener(onPointerDown: (_) => Audio.unlock(), child: child),
    home: HomeScreen(db: db, defaultServer: server),
  ));
}
