from django.urls import path
from rest_framework import routers
from models_app.views import EventViewSet,AuditoriumViewSet,FriendsViewSet,update_user_details,QuestionViewSet,FriendRequestViewSet

events_router = routers.DefaultRouter()
events_router.register(r'event', EventViewSet)
events_router.register(r'auditorium', AuditoriumViewSet)
events_router.register(r'friends', FriendsViewSet)
events_router.register(r'ask_questions', QuestionViewSet)
events_router.register(r'friend_request',FriendRequestViewSet)
# events_router.register(r'users', UserViewSet)



