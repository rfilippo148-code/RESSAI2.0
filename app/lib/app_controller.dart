import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'data/api_client.dart';
import 'data/event_stream.dart';

class RessaiController extends ChangeNotifier {
  static const _storage = FlutterSecureStorage();
  static const _configuredUrl = String.fromEnvironment('RESSAI_API_URL');

  ApiClient? _api;
  RessaiEventStream? _events;
  Map<String, dynamic>? user;
  List<dynamic> bots = [];
  List<dynamic> budgets = [];
  List<dynamic> purchaseRequests = [];
  List<dynamic> systemAlerts = [];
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
        await _connectEvents(url);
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
      await _connectEvents(normalizedUrl);
    } catch (exception) {
      candidate?.dispose();
      await _events?.dispose();
      _events = null;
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
        api.getPurchaseRequests(),
        api.getSystemAlerts(),
      ]);
      bots = results[0] as List<dynamic>;
      budgets = results[1] as List<dynamic>;
      capital = results[2] as Map<String, dynamic>;
      purchaseRequests = results[3] as List<dynamic>;
      systemAlerts = results[4] as List<dynamic>;
      error = null;
    } catch (exception) {
      error = _friendlyError(exception);
    } finally {
      isRefreshing = false;
      notifyListeners();
    }
  }

  Future<void> approvePurchase(String requestId, String approvalHash) async {
    try {
      await _api?.approvePurchaseRequest(requestId, approvalHash: approvalHash);
      await refreshDashboard();
    } catch (exception) {
      error = _friendlyError(exception);
      notifyListeners();
    }
  }

  Future<void> setBotEnabled(String botCode, bool enabled) async {
    try {
      await _api?.setBotEnabled(botCode, enabled);
      await refreshDashboard();
    } catch (exception) {
      error = _friendlyError(exception);
      notifyListeners();
    }
  }

  Future<void> acknowledgeAlert(String alertId) async {
    try {
      await _api?.acknowledgeSystemAlert(alertId);
      await refreshDashboard();
    } catch (exception) {
      error = _friendlyError(exception);
      notifyListeners();
    }
  }

  Future<void> cancelApprovedPurchase(String requestId) async {
    try {
      await _api?.cancelApprovedPurchaseRequest(requestId);
      await refreshDashboard();
    } catch (exception) {
      error = _friendlyError(exception);
      notifyListeners();
    }
  }

  Future<void> rejectPurchase(String requestId) async {
    try {
      await _api?.rejectPurchaseRequest(requestId);
      await refreshDashboard();
    } catch (exception) {
      error = _friendlyError(exception);
      notifyListeners();
    }
  }

  Future<void> _connectEvents(String url) async {
    await _events?.dispose();
    _events = RessaiEventStream(
      baseUrl: url,
      storage: _storage,
      onEvent: (_) => refreshDashboard(),
    )..start();
  }

  Future<void> signOut() async {
    await _events?.dispose();
    _events = null;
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
    purchaseRequests = [];
    systemAlerts = [];
    capital = {};
    error = null;
    notifyListeners();
  }

  String _friendlyError(Object exception) =>
      exception is ApiException ? exception.message : 'Connessione non disponibile. Riprova.';

  @override
  void dispose() {
    unawaited(_events?.dispose() ?? Future<void>.value());
    _api?.dispose();
    super.dispose();
  }
}
