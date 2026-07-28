from models_app.models import User,Question,Answer,Poll,PollAnswer,Analytics,Event,EventUserBridge,Friends,Auditorium,KeynoteSpeaker,FriendRequest
from rest_framework.decorators import api_view,action
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from models_app.serializers import AuditoriumSerializer,KeynoteSpeakerSerializer,FriendProfileSerializer,LoginSerializer,RegistrationSerializer,QuestionSerializer,PollSerializer,PollAnswerSerializer,EventSerializer,FriendsSerializer,PeopleFriendsSerializer,FriendRequestSerializer,PeopleSerializer,OwnProfileSerializer
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
import pdb
from rest_framework.decorators import permission_classes,authentication_classes,throttle_classes
import pyrebase
# from DOITC.settings import password
from DOITC.settings import apiKey,authDomain,projectId,storageBucket,messagingSenderId,appId,measurementId,databaseURL
from django.views.decorators.csrf import csrf_exempt
from django.db.models import BooleanField, Case, When, Value,IntegerField
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.throttling import UserRateThrottle
import json




# Create your views here.
#TODO ANONYMOUS USER IN ANALYTICS, EMAIL DURING LOGIN

config = {
    'apiKey':str(apiKey),
    'authDomain': str(authDomain),
    'projectId': str(projectId),
    'storageBucket': str(storageBucket),
    'messagingSenderId':str(messagingSenderId),
    'appId': str(appId),
    'measurementId': str(measurementId),
    "databaseURL":str(databaseURL)
}

def responsegenerator(status, results=None, message=None, errors=None):
    response_data = {"statusCode": status}
    
    if results is not None:
        response_data["results"] = results

    if message is not None:
        response_data["message"] = message

    if errors is not None:
        response_data["errors"] = errors

    return response_data

firebase=pyrebase.initialize_app(config)

authe = firebase.auth()
database=firebase.database()

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

def normalize_email(email):
    """
    Normalize the email address by lowercasing the domain part of it.
    """
    email = email or ""
    try:
        email_name, domain_part = email.strip().rsplit("@", 1)
    except ValueError:
        pass
    else:
        email = email_name + "@" + domain_part.lower()
    return email

class LoginUser(APIView):
    throttle_classes = [UserRateThrottle]
    @csrf_exempt
    def post(self,request):
        data = request.data
        email = data.get('email')
        password = data.get('password')
        try:
            email = normalize_email(email)
            user = User.objects.get(email=email)
            username = user.username
            auth = authenticate(username=username,password=password)
            print(auth)
            if auth is None:
                actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message="Please Check Email or Password.")
                return Response(actual_response)
            response = get_tokens_for_user(user)
            serializer = LoginSerializer(user)
            response_data = serializer.data
            response_data['email'] = user.email
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=response_data,)
            actual_response['tokens'] = response
            Analytics.objects.create(user=str(user),api='/login_user/')
            return Response(actual_response)
        
        except User.DoesNotExist:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message="Email is not registered or wrong. Please register or check your Email")
            return Response(actual_response)

class RegisterUser(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = RegistrationSerializer
    throttle_classes = [UserRateThrottle]

    @csrf_exempt
    def create(self, request, *args, **kwargs):
        data = request.data
        serializer = RegistrationSerializer(data=data)
        if serializer.is_valid():
            test = serializer.save()
            user = User.objects.get(id=int(test.id))
            location = data.get('location')
            if location is not None:
                saving_location = {}
                location = location.split(',')
                saving_location['latitude'] = location[0]
                saving_location['longitude'] = location[1]
                saving_location = json.dumps(saving_location)
                user.location = saving_location
                user.save()
            response = get_tokens_for_user(user)
            actual_response = responsegenerator(status=status.HTTP_201_CREATED,results=serializer.data,message="User Registered Successfully")
            actual_response['tokens'] = response
            Analytics.objects.create(user=str(user),api='/register_user/')
            return Response(actual_response)
        actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,errors=serializer.errors)
        return Response(actual_response)

class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    http_method_names = ['get','post']
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [UserRateThrottle]
    
    def get_queryset(self):
        user_id = self.request.user.id
        event_user_queryset = EventUserBridge.objects.select_related('event_id').filter(user_id=int(user_id))
        registered_event_ids = [i.event_id.id for i in event_user_queryset]
        queryset = Event.objects.all()
        return queryset

    def list(self, request, *args, **kwargs):
        user_id = self.request.user.id
        queryset = self.get_queryset()
        registered_event_ids = EventUserBridge.objects.filter(user_id=user_id).values_list('event_id', flat=True)
        queryset = sorted(queryset, key=lambda event: event.id in registered_event_ids, reverse=True)
        serializer = self.get_serializer(queryset, many=True,context={'event_ids': registered_event_ids})
        actual_response = responsegenerator(status=status.HTTP_200_OK, results=serializer.data)
        return Response(actual_response)

    @action(detail=False, methods=['POST'], name='Join Event')
    def join_event(self, request, *args, **kwargs):
        user_id = self.request.user.id
        event_id = self.kwargs['pk'] 

        if user_id is not None:
            # This is to check if the user is already registered for the event
            if not EventUserBridge.objects.filter(user_id=user_id, event_id=event_id).exists():
                # Create a new EventUserBridge record if not exists
                event_fetch = Event.objects.get(id=event_id)
                user_fetch = User.objects.get(id=user_id)
                EventUserBridge.objects.create(user_id=user_fetch, event_id=event_fetch)
                serializer = EventSerializer(event_fetch,many=False)
                actual_response = responsegenerator(status=status.HTTP_201_CREATED, message='You have successfully joined the event.',results=serializer.data)
                return Response(actual_response)
            else:
                actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST, message='You are already registered for this event.')
                return Response(actual_response)
        else:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST, message='event_id is required.')
            return Response(actual_response)
    @action(detail=False, methods=['GET'], name='View Event')
    def view_event(self, request, *args, **kwargs):
        event_id = self.kwargs['pk']
        try:
            event = Event.objects.get(id=int(event_id))
            serializer = EventSerializer(event,many=False)
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)
        except Event.DoesNotExist:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='No event found with this id')
            return Response(actual_response)

class FriendsViewSet(viewsets.ModelViewSet):
    queryset = Friends.objects.all()
    serializer_class = FriendsSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [UserRateThrottle]
    
    def list(self, request, *args, **kwargs):
        user_id = self.request.user.id
        queryset = Friends.objects.filter(user_id=user_id)
        serializer = FriendsSerializer(queryset, many=True)
        actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
        return Response(actual_response)

    def destroy(self, request, *args, **kwargs):
        user_id = self.request.user.id
        friend_id = self.request.query_params.get('friend_id')
        try:
            queryset = Friends.objects.delete(user_id=user_id,friend_id=friend_id)
            actual_response = responsegenerator(status=status.HTTP_200_OK,message='Unfriend Successfully')
            return Response(actual_response)
        except Friends.DoesNotExist:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='No such Friend Found')
            return Response(actual_response)
    
    @action(detail=False,methods=['GET'],name='Friend Details')
    def friend_detail(self,request,*args,**kwargs):
        user_id = self.request.user.id
        friend_id = self.request.query_params.get('friend_id')
        try:
            try:
                verify_if_friend = Friends.objects.get(user_id=user_id,friend_id=friend_id)
            except:
                actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='No such Friend Found')
                return Response(actual_response)
            queryset = User.objects.get(id=int(friend_id))
            serializer = FriendProfileSerializer(queryset,many=False)
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)

        except User.DoesNotExist:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='No such Friend Found')
            return Response(actual_response)

@api_view(['POST','PUT','GET','PATCH'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
@throttle_classes([UserRateThrottle])
def update_user_details(request):
    user = request.user
    user_id = request.query_params.get('user_id')
    
    if user.id != int(user_id):
        actual_response = responsegenerator(status=status.HTTP_403_FORBIDDEN,message='Something Went Wrong')
        return Response(actual_response)
    try:
        if request.method == 'GET':
            fetch_user = User.objects.get(id=user_id)
            serializer = OwnProfileSerializer(fetch_user,many=False)
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)
        serializer = OwnProfileSerializer(user,data=request.data,partial=True)
        if serializer.is_valid():
            serializer.save()
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)
        actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,errors=serializer.errors)
        return Response(actual_response)
    except Exception as e:
        print(e)
        actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='Something Went Wrong')
        return Response(actual_response)
        

    

class AuditoriumViewSet(viewsets.ModelViewSet):
    queryset = Auditorium.objects.all()
    serializer_class = AuditoriumSerializer
    http_method_names = ['get']
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [UserRateThrottle]
    

# vo audi jo us event id ke aur, user bhi us event ke andar registered hona chaiye
    def get_queryset(self):
        queryset = super().get_queryset()
        event_id = self.request.query_params.get('event_id')
        user_id = self.request.user.id
        try:
            user_check_in_event = EventUserBridge.objects.get(event_id=event_id,user_id=user_id)
            queryset = queryset.filter(event_id=event_id)
            # event_ids = EventUserBridge.objects.filter(user_id=user_id).values_list('event_id')
            # queryset = queryset.filter(event_id__in=event_ids)
            return queryset
        except Exception as e:
            ids = [-999]
            queryset = queryset.filter(id__in=ids)
            return queryset
    
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
        return Response(actual_response)
    
    @action(detail=False, methods=['GET'], name='Enter Event')
    def enter_auditorium(self, request, *args, **kwargs):
        audi_id = self.kwargs['pk']
        try:
            auditorium_fetch = Auditorium.objects.get(id=int(audi_id))
            serializer = AuditoriumSerializer(auditorium_fetch,many=False)
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)
        except Auditorium.DoesNotExist:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='Invalid Auditorium id')
            return Response(actual_response)
        
    @action(detail=False,methods=['GET'],name='Get People')
    def get_people_in_auditorium(self, request, *args, **kwargs):
        try:
            user_id = request.user.id
            audi_id = self.kwargs['pk']
            event_id = Auditorium.objects.get(id=int(audi_id)).event_id.id
            people_bridge = EventUserBridge.objects.filter(event_id=event_id).values_list('user_id')
            people = User.objects.filter(id__in=people_bridge)
            serializer = PeopleSerializer(people,many=True,context={'user_id': user_id})
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)
        except Exception as e:
            print(e)
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message="Invalid Auditorium id")
            return Response(actual_response)

    @action(detail=False,methods=['GET'],name='Get Keynote Speaker')
    def get_keynote_speaker(self, request, *args, **kwargs):
        try:
            event_id = self.kwargs['pk']
            keynotespeaker = KeynoteSpeaker.objects.filter(event_id=event_id)
            serializer = KeynoteSpeakerSerializer(keynotespeaker,many=True)
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)
        except Exception as e:
            print(e)
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message="Something Went Wrong")
            return Response(actual_response)

class FriendRequestViewSet(viewsets.ModelViewSet):
    queryset = FriendRequest.objects.all()
    serializer_class = FriendRequestSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [UserRateThrottle]

    def create(self, request, *args, **kwargs):
        sender = self.request.user.id
        receiver_id = request.data.get('receiver')
        try:
            receiver = User.objects.get(id=receiver_id)
        except Exception as e:
            print(e)
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,results='Invalid User')
            return Response(actual_response)
        if FriendRequest.objects.filter(sender=sender, receiver=receiver_id, status='pending').exists():
            actual_response = responsegenerator(message='Friend request already sent.', status=status.HTTP_400_BAD_REQUEST)
            return Response(actual_response)
        if sender == receiver_id:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message = 'You cannot send a friend request to yourself.')
            return Response(actual_response)

        request.data['status'] = 'pending'
        request.data['sender'] = sender
        serializer = FriendRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            actual_response = responsegenerator(status=status.HTTP_201_CREATED,results=serializer.data)
            return Response(actual_response)
        actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,errors=serializer.errors)
        return Response(actual_response)
    
    @action(detail=False,methods=['POST'],name='Accept Friend Request')
    def accept_friend_request(self, request, *args, **kwargs):
        instance_id = self.kwargs['pk']
        try:
            friend_request = FriendRequest.objects.get(id=instance_id)
        except Exception as e:
            print(e)
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='Invalid Id')
            return Response(actual_response)
        
        if friend_request.receiver.id == self.request.user.id and friend_request.status == 'pending':
            friend_request.status = 'accepted'
            friend_request.save()
            friend_creation = Friends.objects.create(user_id=friend_request.sender.id,friend_id=friend_request.receiver.id)
            actual_response = responsegenerator(message='Friend request accepted.', status=status.HTTP_200_OK)
            return Response(actual_response)
        actual_response = responsegenerator(message='Invalid request or friend request already accepted.', status=status.HTTP_400_BAD_REQUEST)
        return Response(actual_response)

    @action(detail=False,methods=['POST'],name='Reject Friend Request')
    def reject_friend_request(self, request, *args, **kwargs):
        instance_id = self.kwargs['pk']
        try:
            friend_request = FriendRequest.objects.get(id=instance_id)
        except Exception as e:
            print(e)
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='Invalid Id')
            return Response(actual_response)
        if friend_request.receiver.id == self.request.user.id and friend_request.status == 'pending':
            friend_request.status = 'rejected'
            friend_request.save()
            actual_response = responsegenerator(message='Friend request rejected.', status=status.HTTP_200_OK)
            return Response(actual_response)
        actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='Invalid request or friend request already accepted/rejected.')
        return Response(actual_response)


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [UserRateThrottle]
    
    @csrf_exempt
    def create(self, request, *args, **kwargs):
        try:
            data = request.data
            serializer = QuestionSerializer(data=data)
            if serializer.is_valid():
                saved_serializer = serializer.save()
                question_with_related_objects = Question.objects.get(id=saved_serializer.id)
                data = {
                    'id': question_with_related_objects.id,
                    'user': question_with_related_objects.user.id,
                    'email':question_with_related_objects.user.email,
                    'text': question_with_related_objects.text,
                    'auditorium_id':question_with_related_objects.auditorium_id.id,
                }
                test = database.child('question').child(str(saved_serializer.id)).set(data)
                actual_response = responsegenerator(status=status.HTTP_201_CREATED,results=serializer.data,message="Question Submitted Successfully")
                user = User.objects.get(id=saved_serializer.user.id)
                Analytics.objects.create(user=str(user),api='/ask_questions/')
                return Response(actual_response)
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,errors=serializer.errors)
            return Response(actual_response)
        except Exception as e:
            print(e)
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='Something Went Wrong')
            return Response(actual_response)
            

@csrf_exempt
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
@throttle_classes([UserRateThrottle])
def listpolls(request):
    data = request.data
    poll_id = data.get('poll_id')

    if poll_id:
        try:
            poll = Poll.objects.prefetch_related('polloptions_set').get(id=poll_id)
            serializer = PollSerializer(poll)
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)
        except Poll.DoesNotExist:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='Poll not found')
            return Response(actual_response)
    else:
        auditorium_id = data.get('auditorium_id')
        polls = Poll.objects.filter(auditorium_id=auditorium_id).prefetch_related('polloptions_set')
        serializer = PollSerializer(polls, many=True)
        actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
        return Response(actual_response)
    
@csrf_exempt
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
@throttle_classes([UserRateThrottle])
def listquestions(request):
    data = request.data
    question_id = data.get('question_id')

    if question_id:
        try:
            question = Question.objects.get(id=int(question_id))
            serializer = QuestionSerializer(question,many=False)
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)
        except Question.DoesNotExist:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='Question not found')
            return Response(actual_response)

    auditorium_id = data.get('auditorium_id')
    # questions_audi = Question.objects.filter(auditorium=auditorium).select_related('user')
    questions_audi = Question.objects.filter(auditorium_id=auditorium_id)
    serializer = QuestionSerializer(questions_audi,many=True)
    actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
    return Response(actual_response)

@csrf_exempt
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
@throttle_classes([UserRateThrottle])
def submitpoll(request):
    data = request.data
    serializer = PollAnswerSerializer(data=data)

    if serializer.is_valid():
        user = serializer.validated_data['user']
        poll = serializer.validated_data['poll']

        if PollAnswer.objects.filter(user=user, poll=poll).exists():
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message="You have already submitted this poll")
            return Response(actual_response)
        saved_serializer = serializer.save()
        actual_response = responsegenerator(status=status.HTTP_201_CREATED,results=serializer.data,message="Poll Submitted Successfully")
        user = User.objects.get(id=saved_serializer.user.id)
        Analytics.objects.create(user=str(user),api='/submitpoll/')
        return Response(actual_response)
    actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,errors=serializer.errors)
    return Response(actual_response)
