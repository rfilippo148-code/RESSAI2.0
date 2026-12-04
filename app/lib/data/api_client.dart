import 'dart:convert';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:http/http.dart' as http;

class ApiException implements Exception {
  const ApiException(this.message);
  final String message;
  @override
  String toString() => message;
}

class ApiClient {
  ApiClient({required String baseUrl, required this.storage, http.Client? client})
      : baseUrl = baseUrl.replaceFirst(RegExp(r'/+$'), ''),
        _client = client ?? http.Client();

  final String baseUrl;
  final FlutterSecureStorage storage;
  final http.Client _client;

  Uri _uri(String path) => Uri.parse('$baseUrl/api/v1$path');

  Future<Map<String, dynamic>> login({
    required String email,
    required String password,
  }) async {
    final response = await _client.post(
      _uri('/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email, 'password': password}),
    );
    final body = _decode(response);
    if (body is! Map<String, dynamic>) {
      throw const ApiException('Risposta di accesso non valida.');
    }
    final token = body['access_token'];
    if (token is! String || token.isEmpty) {
      throw const ApiException('Il server non ha restituito un token valido.');
    }
    await storage.write(key: 'ressai_access_token', value: token);
    return body;
  }

  Future<Map<String, dynamic>> me() => _getMap('/auth/me');
  Future<List<dynamic>> getBots() => _getList('/bots');
  Future<List<dynamic>> getBudgets() => _getList('/budgets');
  Future<Map<String, dynamic>> getCapital() => _getMap('/finance/capital');
  Future<List<dynamic>> getPurchaseRequests() => _getList('/purchase-requests');
  Future<List<dynamic>> getSystemAlerts() => _getList('/system/alerts');

  Future<void> setBotEnabled(String botCode, bool enabled) async {
    final response = await _client.put(
      _uri('/bots/$botCode/enabled'),
      headers: {
        ...await _authHeaders(),
        'Content-Type': 'application/json',
      },
      body: jsonEncode({'enabled': enabled}),
    );
    _decode(response);
  }

  Future<void> acknowledgeSystemAlert(String alertId) async {
    final response = await _client.post(
      _uri('/system/alerts/$alertId/acknowledge'),
      headers: await _authHeaders(),
    );
    _decode(response);
  }

  Future<void> approvePurchaseRequest(
    String requestId, {
    required String approvalHash,
  }) async {
    if (!RegExp(r'^[a-fA-F0-9]{64}
    _decode(response);
  }

  Future<void> rejectPurchaseRequest(String requestId) async {
    final response = await _client.post(
      _uri('/purchase-requests/$requestId/reject'),
      headers: await _authHeaders(),
    );
    _decode(response);
  }

  Future<void> logout() async {
    final token = await storage.read(key: 'ressai_access_token');
    if (token == null) return;
    await _client.post(_uri('/auth/logout'), headers: _headers(token));
  }

  Future<Map<String, dynamic>> _getMap(String path) async {
    final value = _decode(await _client.get(_uri(path), headers: await _authHeaders()));
    if (value is! Map<String, dynamic>) {
      throw const ApiException('Formato dati ricevuto dal server non valido.');
    }
    return value;
  }

  Future<List<dynamic>> _getList(String path) async {
    final value = _decode(await _client.get(_uri(path), headers: await _authHeaders()));
    if (value is! List<dynamic>) {
      throw const ApiException('Formato elenco ricevuto dal server non valido.');
    }
    return value;
  }

  Future<Map<String, String>> _authHeaders() async {
    final token = await storage.read(key: 'ressai_access_token');
    if (token == null || token.isEmpty) {
      throw const ApiException('Sessione scaduta. Accedi nuovamente.');
    }
    return _headers(token);
  }

  Map<String, String> _headers(String token) => {
        'Authorization': 'Bearer $token',
        'Accept': 'application/json',
      };

  dynamic _decode(http.Response response) {
    dynamic decoded;
    try {
      decoded = response.body.isEmpty ? <String, dynamic>{} : jsonDecode(response.body);
    } on FormatException {
      throw const ApiException('Risposta non valida dal server.');
    }
    if (response.statusCode < 200 || response.statusCode >= 300) {
      final detail = decoded is Map<String, dynamic> ? decoded['detail'] : null;
      throw ApiException(detail is String ? detail : 'Errore server (${response.statusCode}).');
    }
    return decoded;
  }

  void dispose() => _client.close();
}
).hasMatch(approvalHash)) {
      throw const ApiException('Impronta della richiesta non valida. Aggiorna i dati.');
    }
    final response = await _client.post(
      _uri('/purchase-requests/$requestId/approve'),
      headers: {
        ...await _authHeaders(),
        'X-Approval-Hash': approvalHash,
      },
    );
    _decode(response);
  }

  Future<void> rejectPurchaseRequest(String requestId) async {
    final response = await _client.post(
      _uri('/purchase-requests/$requestId/reject'),
      headers: await _authHeaders(),
    );
    _decode(response);
  }

  Future<void> logout() async {
    final token = await storage.read(key: 'ressai_access_token');
    if (token == null) return;
    await _client.post(_uri('/auth/logout'), headers: _headers(token));
  }

  Future<Map<String, dynamic>> _getMap(String path) async {
    final value = _decode(await _client.get(_uri(path), headers: await _authHeaders()));
    if (value is! Map<String, dynamic>) {
      throw const ApiException('Formato dati ricevuto dal server non valido.');
    }
    return value;
  }

  Future<List<dynamic>> _getList(String path) async {
    final value = _decode(await _client.get(_uri(path), headers: await _authHeaders()));
    if (value is! List<dynamic>) {
      throw const ApiException('Formato elenco ricevuto dal server non valido.');
    }
    return value;
  }

  Future<Map<String, String>> _authHeaders() async {
    final token = await storage.read(key: 'ressai_access_token');
    if (token == null || token.isEmpty) {
      throw const ApiException('Sessione scaduta. Accedi nuovamente.');
    }
    return _headers(token);
  }

  Map<String, String> _headers(String token) => {
        'Authorization': 'Bearer $token',
        'Accept': 'application/json',
      };

  dynamic _decode(http.Response response) {
    dynamic decoded;
    try {
      decoded = response.body.isEmpty ? <String, dynamic>{} : jsonDecode(response.body);
    } on FormatException {
      throw const ApiException('Risposta non valida dal server.');
    }
    if (response.statusCode < 200 || response.statusCode >= 300) {
      final detail = decoded is Map<String, dynamic> ? decoded['detail'] : null;
      throw ApiException(detail is String ? detail : 'Errore server (${response.statusCode}).');
    }
    return decoded;
  }

  void dispose() => _client.close();
}
