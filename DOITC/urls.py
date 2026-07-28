"""
URL configuration for DOITC project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include,re_path
from models_app.views import (
    LoginUser,
    RegisterUser,
    FriendsViewSet,
    EventViewSet,
    AuditoriumViewSet,
    QuestionViewSet,
    listpolls,
    listquestions,
    submitpoll,
    update_user_details,
    FriendRequestViewSet,
)
from django.shortcuts import redirect
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from models_app.router import events_router
from rest_framework import routers
from django.conf.urls.static import static
from django.conf import settings

router = routers.DefaultRouter()
router.registry.extend(events_router.registry)

urlpatterns = [
    # path('', lambda request: redirect('admin/')),  # Redirect to admin panel
    path('admin/', admin.site.urls),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('login_user/',LoginUser.as_view()),
    path('register_user/', RegisterUser.as_view({'post':'create'})),
    re_path('api/', include(router.urls)),
    path('user_details/',update_user_details),
    path('api/event/view_event/<int:pk>/', EventViewSet.as_view({'get': 'view_event'}), name='view-event'),
    path('api/event/join_event/<int:pk>/',EventViewSet.as_view({'post':'join_event'}),name='join-event'),
    path('api/auditorium/enter_auditorium/<int:pk>/',AuditoriumViewSet.as_view({'get':'enter_auditorium'}),name='enter auditorium'),
    path('api/auditorium/get_people_in_auditorium/<int:pk>/',AuditoriumViewSet.as_view({'get':'get_people_in_auditorium'}),name='get-people'),
    path('api/auditorium/get_keynote_speaker/<int:pk>/',AuditoriumViewSet.as_view({'get':'get_keynote_speaker'}),name='get-keynote-speaker'),
    path('api/friend_request/accept_friend_request/<int:pk>/',FriendRequestViewSet.as_view({'post':'accept_friend_request'}),name='accept-request'),
    path('api/friend_request/reject/<int:pk>/',FriendsViewSet.as_view({'post':'create'})),
    path('ask_questions/', QuestionViewSet.as_view({'post':'create'})),
    path('list_polls/',listpolls),
    path('list_questions/',listquestions),
    path('submitpoll/',submitpoll),
    path("__debug__/", include("debug_toolbar.urls")),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


