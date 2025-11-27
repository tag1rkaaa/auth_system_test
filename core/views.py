from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta
from .models import User, UserSession, Role
from .serializers import UserRegistrationSerializer, UserLoginSerializer
from .utils import hash_password, verify_password, generate_session_token

class RegistrationView(APIView):
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = User.objects.create(
                email=serializer.validated_data['email'],
                first_name=serializer.validated_data['first_name'],
                last_name=serializer.validated_data['last_name'],
                password_hash=hash_password(serializer.validated_data['password']),
                role=Role.objects.get(name='user') 
            )
            return Response({"message": "User registered successfully"}, status=201)
        return Response(serializer.errors, status=400)

class LoginView(APIView):
    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            
            try:
                user = User.objects.get(email=email, is_active=True)
                if verify_password(password, user.password_hash):
                    session = UserSession.objects.create(
                        user=user,
                        session_token=generate_session_token(),
                        expires_at=timezone.now() + timedelta(days=30)
                    )
                    
                    response = Response({"message": "Login successful"})
                    response.set_cookie(
                        'sessionid',
                        session.session_token,
                        httponly=True,
                        max_age=30*24*60*60,
                        samesite='Lax'
                    )
                    return response
            except User.DoesNotExist:
                pass
            
            return Response({"error": "Invalid credentials"}, status=401)
        return Response(serializer.errors, status=400)

class LogoutView(APIView):
    def post(self, request):
        session_token = request.COOKIES.get('sessionid')
        if session_token:
            UserSession.objects.filter(session_token=session_token).delete()
        
        response = Response({"message": "Logged out successfully"})
        response.delete_cookie('sessionid')
        return response

class ProfileView(APIView):
    def get(self, request):
        if not request.user:
            return Response({"error": "Unauthorized"}, status=401)
        
        return Response({
            "email": request.user.email,
            "first_name": request.user.first_name,
            "last_name": request.user.last_name,
            "role": request.user.role.name if request.user.role else None
        })
    
    def put(self, request):
        if not request.user:
            return Response({"error": "Unauthorized"}, status=401)

        user = request.user
        if 'first_name' in request.data:
            user.first_name = request.data['first_name']
        if 'last_name' in request.data:
            user.last_name = request.data['last_name']
        user.save()
        
        return Response({"message": "Profile updated"})
    
    def delete(self, request):
        if not request.user:
            return Response({"error": "Unauthorized"}, status=401)
        

        user = request.user
        user.is_active = False
        user.save()
        
        session_token = request.COOKIES.get('sessionid')
        if session_token:
            UserSession.objects.filter(session_token=session_token).delete()
        
        response = Response({"message": "Account deleted"})
        response.delete_cookie('sessionid')
        return response