import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'data/api_client.dart';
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

class RessaiController extends ChangeNotifier {
  static const _storage = FlutterSecureStorage();
  static const _configuredUrl = String.fromEnvironment('RESSAI_API_URL');

  ApiClient? _api;
  Map<String, dynamic>? user;
  List<dynamic> bots = [];
  List<dynamic> budgets = [];
  Map<String, dynamic> capital = {};
  bool isLoading = true;
  bool isRefreshing = false;
  String? error;

  bool get isAuthenticated => _api != null && user != null;

  Future<void> initialize() async {
    try {
      final savedUrl = await _storage.read(key: 'ressai_api_url');
      final url = (savedUrl?.isNotEmpty ?? false) ? savedUrl! : _configuredUrl;
      final token = await _storage.read(key: 'ressai_access_token');
      if (url.isNotEmpty && token != null && token.isNotEmpty) {
        _api = ApiClient(baseUrl: url, storage: _storage);
        user = await _api!.me();
        await refreshDashboard();
      }
    } catch (exception) {
      error = _friendlyError(exception);
      await _storage.delete(key: 'ressai_access_token');
      _api?.dispose();
      _api = null;
      user = null;
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<void> signIn({
    required String serverUrl,
    required String email,
    required String password,
  }) async {
    isLoading = true;
    error = null;
    notifyListeners();
    ApiClient? candidate;
    try {
      final normalizedUrl = serverUrl.trim().replaceFirst(RegExp(r'/+$'), '');
      final parsed = Uri.tryParse(normalizedUrl);
      if (parsed == null ||
          !parsed.hasAuthority ||
          !['https', 'http'].contains(parsed.scheme)) {
        throw const ApiException('Inserisci un indirizzo server valido.');
      }
      if (parsed.scheme != 'https' && parsed.host != 'localhost' &&
          parsed.host != '127.0.0.1' && parsed.host != '10.0.2.2') {
        throw const ApiException('Per connessioni esterne è obbligatorio HTTPS.');
      }
      candidate = ApiClient(baseUrl: normalizedUrl, storage: _storage);
      await candidate.login(email: email.trim(), password: password);
      await _storage.write(key: 'ressai_api_url', value: normalizedUrl);
      final profile = await candidate.me();
      _api?.dispose();
      _api = candidate;
      user = profile;
      await refreshDashboard();
    } catch (exception) {
      candidate?.dispose();
      error = _friendlyError(exception);
      user = null;
      _api = null;
      await _storage.delete(key: 'ressai_access_token');
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<void> refreshDashboard() async {
    final api = _api;
    if (api == null) return;
    isRefreshing = true;
    notifyListeners();
    try {
      final results = await Future.wait([
        api.getBots(),
        api.getBudgets(),
        api.getCapital(),
      ]);
      bots = results[0] as List<dynamic>;
      budgets = results[1] as List<dynamic>;
      capital = results[2] as Map<String, dynamic>;
      error = null;
    } catch (exception) {
      error = _friendlyError(exception);
    } finally {
      isRefreshing = false;
      notifyListeners();
    }
  }

  Future<void> signOut() async {
    try {
      await _api?.logout();
    } catch (_) {
      // Clear local credentials even if the server is unreachable.
    }
    await _storage.delete(key: 'ressai_access_token');
    _api?.dispose();
    _api = null;
    user = null;
    bots = [];
    budgets = [];
    capital = {};
    error = null;
    notifyListeners();
  }

  String _friendlyError(Object exception) =>
      exception is ApiException ? exception.message : 'Connessione non disponibile. Riprova.';

  @override
  void dispose() {
    _api?.dispose();
    super.dispose();
  }
}
