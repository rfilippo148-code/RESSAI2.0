import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ressai/app_controller.dart';
import 'package:ressai/screens/dashboard_screen.dart';
import 'package:ressai/widgets/glass_card.dart';

void main() {
  testWidgets('Glass card renders its child', (tester) async {
    await tester.pumpWidget(
      const MaterialApp(home: Scaffold(body: GlassCard(child: Text('RESSAI test')))),
    );
    expect(find.text('RESSAI test'), findsOneWidget);
  });

  testWidgets('Dashboard navigation opens finance and bot areas', (tester) async {
    final controller = RessaiController()
      ..isLoading = false
      ..user = {"email": "owner@example.test"}
      ..bots = [{"code": "VENDITE", "name": "Vendite", "status": "inactive", "enabled": false}]
      ..budgets = [{"category": "ai_monthly", "limit_eur": "30.00", "spent_eur": "0.00", "reserved_eur": "0.00", "remaining_eur": "30.00"}]
      ..capital = {"initial_capital_eur": "500.00", "available_eur": "500.00"}
      ..systemAlerts = [{"id": "alert-1", "alert_name": "RessaiApiUnavailable", "severity": "critical", "status": "firing", "summary": "API non raggiungibile", "description": "Test alert"}];
    await tester.pumpWidget(MaterialApp(home: DashboardScreen(controller: controller)));
    expect(find.text('Capitale commerciale libero'), findsOneWidget);
    await tester.tap(find.text('Bot'));
    await tester.pumpAndSettle();
    expect(find.text('1 bot configurati su 10'), findsOneWidget);
    expect(find.byType(Switch), findsOneWidget);
    await tester.tap(find.text('Finanza'));
    await tester.pumpAndSettle();
    expect(find.text('Budget mensili'), findsOneWidget);
    await tester.tap(find.text('Attività'));
    await tester.pumpAndSettle();
    expect(find.text('Avvisi del sistema'), findsOneWidget);
    expect(find.text('API non raggiungibile'), findsOneWidget);
    expect(find.text('Prendi in carico'), findsOneWidget);
  });
}
