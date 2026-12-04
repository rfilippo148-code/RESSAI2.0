import 'dart:async';
import 'dart:convert';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:web_socket_channel/io.dart';
import 'package:web_socket_channel/web_socket_channel.dart';

class RessaiEventStream {
  RessaiEventStream({
    required this.baseUrl,
    required this.storage,
    required this.onEvent,
  });

  final String baseUrl;
  final FlutterSecureStorage storage;
  final void Function(dynamic event) onEvent;

  WebSocketChannel? _channel;
  StreamSubscription<dynamic>? _subscription;
  Timer? _heartbeat;
  Timer? _reconnect;
  bool _disposed = false;
  int _attempt = 0;

  void start() {
    _disposed = false;
    unawaited(_connect());
  }

  Future<void> _connect() async {
    if (_disposed) return;
    try {
      final token = await storage.read(key: 'ressai_access_token');
      if (token == null || token.isEmpty) return;
      final base = Uri.parse(baseUrl);
      final uri = base.replace(
        scheme: base.scheme == 'https' ? 'wss' : 'ws',
        path: '/api/v1/ws',
        query: null,
        fragment: null,
      );
      final channel = IOWebSocketChannel.connect(
        uri,
        headers: {'Authorization': 'Bearer $token'},
      );
      _channel = channel;
      await channel.ready.timeout(const Duration(seconds: 8));
      if (_disposed) {
        await channel.sink.close();
        return;
      }
      _attempt = 0;
      _heartbeat?.cancel();
      _heartbeat = Timer.periodic(const Duration(seconds: 25), (_) {
        try {
          channel.sink.add('ping');
        } catch (_) {
          _scheduleReconnect();
        }
      });
      _subscription = channel.stream.listen(
        (event) {
          if (event is String && event.isNotEmpty) {
            try {
              final decoded = jsonDecode(event);
              if (decoded is Map<String, dynamic> && decoded['type'] == 'pong') {
                return;
              }
              onEvent(decoded);
            } on FormatException {
              onEvent(event);
            }
          }
        },
        onError: (Object error) => _scheduleReconnect(),
        onDone: _scheduleReconnect,
        cancelOnError: true,
      );
    } catch (_) {
      _scheduleReconnect();
    }
  }

  void _scheduleReconnect() {
    if (_disposed || (_reconnect?.isActive ?? false)) return;
    _heartbeat?.cancel();
    _heartbeat = null;
    _attempt = (_attempt + 1).clamp(1, 6).toInt();
    final seconds = (1 << _attempt).clamp(2, 60).toInt();
    _reconnect = Timer(Duration(seconds: seconds), () {
      unawaited(_connect());
    });
  }

  Future<void> dispose() async {
    _disposed = true;
    _reconnect?.cancel();
    _heartbeat?.cancel();
    await _subscription?.cancel();
    await _channel?.sink.close();
    _subscription = null;
    _channel = null;
  }
}
