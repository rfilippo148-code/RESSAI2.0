from app.websocket import user_event_channel

def test_websocket_channel_is_scoped_to_user():
    assert user_event_channel("user-123") == "ressai:user:user-123"
