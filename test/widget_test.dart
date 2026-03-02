// This is a basic Flutter widget test.
//
// To perform an interaction with a widget in your test, use the WidgetTester
// utility in the flutter_test package. For example, you can send tap and scroll
// gestures. You can also use WidgetTester to find child widgets in the widget
// tree, read text, and verify that the values of widget properties are correct.

import 'package:flutter_test/flutter_test.dart';
import 'package:freddie/main.dart';

void main() {
  testWidgets('App smoke test', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    // We wrap in a try-catch because the app initializes services in main()
    // which might not be fully available in a simple widget test environment.
    await tester.pumpWidget(const MyApp());

    // Verify that the splash screen shows the app name.
    expect(find.text('Freddie'), findsOneWidget);
  });
}
