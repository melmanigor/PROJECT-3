from django.urls import path
from .views import (
    CsrfView, LoginView, LogoutView,
    VacationsStatsView, UsersTotalView, LikesTotalView, LikesDistributionView,
)

urlpatterns = [
    path("csrf/", CsrfView.as_view()),
    path("login/", LoginView.as_view()),
    path("logout/", LogoutView.as_view()),
    path("vacations/stats/", VacationsStatsView.as_view()),
    path("users/total/", UsersTotalView.as_view()),
    path("likes/total/", LikesTotalView.as_view()),
    path("likes/distribution/", LikesDistributionView.as_view()),
]
