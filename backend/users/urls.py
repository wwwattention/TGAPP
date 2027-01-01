from django.urls import path

from . import views

urlpatterns = [
    path("me/", views.MeView.as_view()),
    # The proxy blocks /api/bot/ from outside, see deploy/Caddyfile.
    path("bot/users/", views.BotUserView.as_view()),
    path("bot/users/ids/", views.BotUserIdsView.as_view()),
]
