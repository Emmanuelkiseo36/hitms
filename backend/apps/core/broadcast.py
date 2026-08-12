from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


def broadcast_dashboard_update(data: dict):
    """Push real-time update to connected dashboard clients."""
    try:
        channel_layer = get_channel_layer()
        if not channel_layer:
            return
        async_to_sync(channel_layer.group_send)(
            'hitms_dashboard',
            {'type': 'dashboard_update', 'data': data},
        )
    except Exception:
        pass  # Non-critical when Redis/channels unavailable
