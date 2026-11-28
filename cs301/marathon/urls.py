from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.get_marathons, name='marathons'),
    path('create/', views.new_marathon, name='create'),
    path('marathons/<str:guid>', views.edit_marathon, name='edit'),
    path('profile/<str:username>', views.view_profile, name='profile'),
    path('leaderboard/<str:type>', views.get_leaderboard, name='leaderboard'),
    path('auth/signup/', views.SignUpView.as_view(), name='signup'),
    path('auth/', include("django.contrib.auth.urls"))
]