from django.urls import re_path
from HikingApp.consumers import HikingCopilotConsumer

websocket_urlpatterns = [
    re_path(r"ws/copilot/(?P<trail_id>\d+)/$", HikingCopilotConsumer.as_asgi()),
]


# daphne -p 8000 smart_hiking.asgi:application
