import 'package:web_socket_channel/web_socket_channel.dart';

WebSocketChannel connectRessaiSocket(Uri uri, String token) =>
    WebSocketChannel.connect(
      uri,
      protocols: ['ressai-auth', token],
    );
