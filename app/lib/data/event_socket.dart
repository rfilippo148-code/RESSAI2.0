import 'package:web_socket_channel/web_socket_channel.dart';
import 'event_socket_stub.dart'
    if (dart.library.html) 'event_socket_web.dart' as platform;

WebSocketChannel connectRessaiSocket(Uri uri, String token) =>
    platform.connectRessaiSocket(uri, token);
