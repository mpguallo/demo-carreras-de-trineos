import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';
import 'package:trineos/data/catalog.dart';
import 'package:trineos/data/local_db.dart';
import 'package:trineos/data/models.dart';
import 'package:trineos/ui/home_screen.dart';
import 'package:trineos/ui/sled_preview.dart';

void main() {
  sqfliteFfiInit();
  SledPreview.enabled = false;

  testWidgets('selección y clasificación muestran la vuelta guardada sin red', (tester) async {
    tester.view.physicalSize = const Size(412, 915); // teléfono en vertical
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);

    Future<void> settle() async {
      for (var i = 0; i < 5; i++) {
        await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 100)));
        await tester.pump(const Duration(milliseconds: 300));
      }
    }

    final db = (await tester.runAsync(() async {
      final db = await LocalDb.open(factory: databaseFactoryFfiNoIsolate, path: inMemoryDatabasePath);
      await db.insertLap(Lap(id: 'a', pilotId: 'luna', trackId: tracks.first.id, lapMs: 52345, recordedAt: DateTime.utc(2026)));
      return db;
    }))!;

    await tester.pumpWidget(MaterialApp(home: HomeScreen(db: db, defaultServer: 'http://localhost:8088')));
    await settle();
    await tester.tap(find.text('Cómo jugar'));
    await settle();
    expect(find.text('Regalos'), findsOneWidget);
    expect(find.text('Turbo'), findsOneWidget);
    await tester.pageBack();
    await settle();

    await tester.tap(find.text('JUGAR'));
    await settle();
    for (final pilot in pilots) {
      expect(find.text(pilot.name), findsOneWidget);
    }
    expect(find.text('CORRER'), findsOneWidget);
    await tester.pageBack();
    await settle();

    await tester.tap(find.text('Clasificación'));
    await settle();
    expect(find.text('25 pts'), findsOneWidget);
    await tester.scrollUntilVisible(find.text('pendiente'), 200, scrollable: find.byType(Scrollable).first);
    expect(find.text('pendiente'), findsOneWidget);
    await tester.runAsync(db.close);
  });
}
