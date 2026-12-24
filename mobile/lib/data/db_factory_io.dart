import 'dart:io';

import 'package:sqflite_common_ffi/sqflite_ffi.dart';

/// Android usa el plugin sqflite; el escritorio usa SQLite por FFI.
void setUpDatabaseFactory() {
  if (Platform.isWindows) {
    sqfliteFfiInit();
    databaseFactory = databaseFactoryFfi;
  }
}
