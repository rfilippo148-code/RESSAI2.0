import 'dart:ui';
import 'package:flutter/cupertino.dart';
import 'package:flutter/material.dart';

void main() => runApp(const RessaiApp());

class RessaiApp extends StatelessWidget {
  const RessaiApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'RESSAI', debugShowCheckedModeBanner: false,
    theme: ThemeData(useMaterial3: true, brightness: Brightness.light,
      colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF526B91)),
      scaffoldBackgroundColor: const Color(0xFFF1F4F9)),
    home: const DashboardPage(),
  );
}

class DashboardPage extends StatelessWidget {
  const DashboardPage({super.key});
  static const bots = <(String, IconData)>[
    ('Vendite', CupertinoIcons.chart_bar), ('Magazzino', CupertinoIcons.cube_box),
    ('Contabilità', CupertinoIcons.doc_text), ('Gestore Acquisti', CupertinoIcons.cart),
    ('Cercatore', CupertinoIcons.search), ('Controllore', CupertinoIcons.checkmark_shield),
    ('Analista', CupertinoIcons.chart_line_uptrend_xyaxis), ('Fotografo', CupertinoIcons.camera),
    ('Segreteria', CupertinoIcons.mail), ('Controllo Sistema', CupertinoIcons.waveform_path_ecg),
  ];

  @override
  Widget build(BuildContext context) => Scaffold(
    body: Stack(children: [
      const Positioned.fill(child: DecoratedBox(decoration: BoxDecoration(
        gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight,
          colors: [Color(0xFFE7EEF8), Color(0xFFF8F9FC), Color(0xFFE8EDF5)])))),
      SafeArea(child: ListView(padding: const EdgeInsets.all(22), children: [
        const Text('RESSAI', style: TextStyle(letterSpacing: 3, fontWeight: FontWeight.w700, color: Color(0xFF64748B))),
        const SizedBox(height: 7),
        const Text('Panoramica', style: TextStyle(fontSize: 32, fontWeight: FontWeight.w700, letterSpacing: -1)),
        const SizedBox(height: 24),
        const GlassCard(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text('STATO DEL SISTEMA', style: TextStyle(fontSize: 10, letterSpacing: 1.4, color: Color(0xFF8793A4), fontWeight: FontWeight.w700)),
          SizedBox(height: 12),
          Row(children: [Icon(CupertinoIcons.shield_lefthalf_filled, color: Color(0xFF3B806D)), SizedBox(width: 9), Text('Ambiente di simulazione', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w600))]),
          SizedBox(height: 8),
          Text('Operazioni reali disabilitate. Nessun acquisto o pagamento può essere eseguito.', style: TextStyle(color: Color(0xFF64748B), height: 1.4)),
        ])),
        const SizedBox(height: 22),
        const Text('Controllo finanziario', style: TextStyle(fontSize: 19, fontWeight: FontWeight.w700)),
        const SizedBox(height: 12),
        const Row(children: [
          Expanded(child: GlassCard(child: Metric(label: 'Budget AI', value: '30 €'))),
          SizedBox(width: 12),
          Expanded(child: GlassCard(child: Metric(label: 'Infrastruttura', value: '20 €'))),
        ]),
        const SizedBox(height: 12),
        const GlassCard(child: Metric(label: 'Capitale commerciale iniziale · separato dai costi tecnici', value: '500 €')),
        const SizedBox(height: 24),
        const Text('I tuoi bot', style: TextStyle(fontSize: 19, fontWeight: FontWeight.w700)),
        const SizedBox(height: 5),
        const Text('10 ruoli predisposti · tutti inattivi', style: TextStyle(color: Color(0xFF64748B), fontSize: 12)),
        const SizedBox(height: 12),
        GlassCard(padding: EdgeInsets.zero, child: Column(children: [
          for (var i = 0; i < bots.length; i++) ...[
            ListTile(leading: Icon(bots[i].$2, color: const Color(0xFF526B91)),
              title: Text(bots[i].$1, style: const TextStyle(fontWeight: FontWeight.w600)),
              trailing: const Text('Inattivo', style: TextStyle(color: Color(0xFF64748B), fontSize: 12))),
            if (i < bots.length - 1) const Divider(height: 1, indent: 58),
          ],
        ])),
      ])),
    ]),
  );
}

class Metric extends StatelessWidget {
  const Metric({required this.label, required this.value});
  final String label;
  final String value;
  @override
  Widget build(BuildContext context) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
    Text(label, style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
    const SizedBox(height: 8),
    Text(value, style: const TextStyle(fontSize: 27, fontWeight: FontWeight.w700)),
  ]);
}

class GlassCard extends StatelessWidget {
  const GlassCard({required this.child, this.padding = const EdgeInsets.all(18)});
  final Widget child;
  final EdgeInsetsGeometry padding;
  @override
  Widget build(BuildContext context) => ClipRRect(
    borderRadius: BorderRadius.circular(23),
    child: BackdropFilter(filter: ImageFilter.blur(sigmaX: 16, sigmaY: 16),
      child: Container(padding: padding,
        decoration: BoxDecoration(color: Colors.white.withValues(alpha: .68),
          border: Border.all(color: Colors.white.withValues(alpha: .9)),
          borderRadius: BorderRadius.circular(23),
          boxShadow: [BoxShadow(color: const Color(0xFF64748B).withValues(alpha: .07), blurRadius: 26, offset: const Offset(0, 8))]),
        child: child)),
  );
}
