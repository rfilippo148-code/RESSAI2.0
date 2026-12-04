import 'package:flutter/material.dart';
import 'app_controller.dart';
import 'screens/dashboard_screen.dart';
import 'screens/login_screen.dart';

void main() => runApp(const RessaiApp());

class RessaiApp extends StatefulWidget {
  const RessaiApp({super.key});
  @override
  State<RessaiApp> createState() => _RessaiAppState();
}

class _RessaiAppState extends State<RessaiApp> {
  late final RessaiController controller;

  @override
  void initState() {
    super.initState();
    controller = RessaiController();
    controller.initialize();
  }

  @override
  void dispose() {
    controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'RESSAI',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(
          useMaterial3: true,
          brightness: Brightness.light,
          scaffoldBackgroundColor: const Color(0xFFF1F4F9),
          colorScheme: ColorScheme.fromSeed(
            seedColor: const Color(0xFF526B91),
            surface: const Color(0xFFF8FAFD),
          ),
          inputDecorationTheme: InputDecorationTheme(
            filled: true,
            fillColor: Colors.white.withValues(alpha: .72),
            border: OutlineInputBorder(
              borderRadius: BorderRadius.circular(16),
              borderSide: BorderSide.none,
            ),
            enabledBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(16),
              borderSide: BorderSide(color: Colors.white.withValues(alpha: .9)),
            ),
            focusedBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(16),
              borderSide: const BorderSide(color: Color(0xFF8299BA)),
            ),
          ),
        ),
        home: AnimatedBuilder(
          animation: controller,
          builder: (context, _) {
            if (controller.isLoading) {
              return const Scaffold(body: Center(child: CircularProgressIndicator()));
            }
            if (!controller.isAuthenticated) {
              return LoginScreen(controller: controller);
            }
            return DashboardScreen(controller: controller);
          },
        ),
      );
}

