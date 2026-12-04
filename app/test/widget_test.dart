import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ressai/widgets/glass_card.dart';

void main() {
  testWidgets('Glass card renders its child', (tester) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(body: GlassCard(child: Text('RESSAI test'))),
      ),
    );
    expect(find.text('RESSAI test'), findsOneWidget);
  });
}
