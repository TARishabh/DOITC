from django.shortcuts import render
from django.contrib.auth.models import User
from rest_framework.decorators import api_view,action
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import login, authenticate
from rest_framework_simplejwt.tokens import RefreshToken
# from .serializers import LoginSerializer
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
import pdb
# Create your views here.

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


#         response = get_tokens_for_user(user)
#         serializer = LoginSerializer(user)
#         # login(request=request,user=user)
#         # print(request.user)
#         response['username'] = user_fetch.username
#         response['email'] = user_fetch.email
#         print(response)
#         return Response({"results":response})
    

@api_view(['POST'])
def loginuser(request):
    data = request.data
    user_id = data.get('user_id')
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')
    try:
        user_fetch = User.objects.get(id=int(user_id),email=email,username=username)
        auth = authenticate(email=email,password=password,username=username)
        print(auth)
        if auth is None:
            return Response(
                {"results":"Please Check Email, Username or Password."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({"results":200})
    except User.DoesNotExist:
        return Response(
            {"results":"User Does Not Exists."},
            status= status.HTTP_400_BAD_REQUEST
        )


# @api_view(['POST'])
# def registeruser(request):
#     data = request.data
