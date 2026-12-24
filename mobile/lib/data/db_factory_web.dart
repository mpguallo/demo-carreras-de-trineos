import 'package:sqflite/sqflite.dart';
import 'package:sqflite_common_ffi_web/sqflite_ffi_web.dart';

/// En el navegador, sqflite guarda SQLite en el almacenamiento de la página.
void setUpDatabaseFactory() => databaseFactory = databaseFactoryFfiWeb;
