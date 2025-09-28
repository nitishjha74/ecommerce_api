from django.shortcuts import render, redirect
from rest_framework.views import APIView
from django.contrib.auth import authenticate
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.contrib.auth.hashers import make_password
from django.contrib import messages
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.utils import timezone
from datetime import timedelta
from rest_framework.permissions import AllowAny
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
import secrets
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator


from . import models as common_model
from . import serilaizer as common_serializer
from utils import serilalizer_error_list
from . import swagger_doc

class Login(APIView):

    model= common_model.User
    serializer_class = common_serializer.LoginSerializer
    swagger_doc_item = swagger_doc.login_post
    permission_classes = [AllowAny]

    def set_token_expiration(self, token):
        expiration_time = timezone.now() + timedelta(minutes=60)  # Set 60 minutes expiration
        token.created = expiration_time
        token.save()
        return token

    @swagger_auto_schema(
        tags=swagger_doc_item['tag'],
        operation_id=swagger_doc_item['url_name'],
        operation_description=swagger_doc_item['description'],
        request_body=openapi.Schema(
            required=swagger_doc_item['required_fields'],
            type=openapi.TYPE_OBJECT,
            properties = swagger_doc_item['fields'],
        ),
        responses=swagger_doc_item['responses'],
        
    )

    def post(self, request):
        resp ={}
        user = None
        serilizer = self.serializer_class(data =request.data)
        if serilizer.is_valid():
            email = serilizer.validated_data.get('email', None)
            password = serilizer.validated_data.get('password')

            seach_dict = {
                'email': email,
            }
            if not "@" in email:
                seach_dict = {
                    'contact1': email,
                }
            
            try:
                user = self.model.objects.get(**seach_dict)
            except common_model.User.DoesNotExist:

                user = None
                return Response({"status":400,"error":["Login Failed..",]})

        else:
            return Response({"status":400,"error":serilizer.errors})

        if user.check_password(password):
            pass  # Credentials are valid
        else:
            user = None  # Incorrect password
    
        if user:
            token, _ = Token.objects.get_or_create(user=user)
            self.set_token_expiration(token)
            resp['access_token']= str(token.key)
            resp['status']= 200
            resp['user']= common_serializer.UserSerializer(user).data
        else:
            resp['status']= 400
            resp['message']= "Login Failed or Account Not Found"
        
        return Response(resp)
    


class LogOut(APIView):

    swagger_doc_item = swagger_doc.logout_get

    @swagger_auto_schema(
        tags=swagger_doc_item['tag'],
        operation_id=swagger_doc_item['url_name'],
        operation_description=swagger_doc_item['description'],
        responses=swagger_doc_item['responses'],
        
    )

    def get(self, request):
        token, created = Token.objects.get_or_create(user=request.user)
        token.delete()
        return Response({
            "status":200,
            "message":"Logout Successful",
        })


class ForgotPassword(APIView):
    permission_classes = [AllowAny]
    serializer_class = common_serializer.ForgotPasswordSerializer
    swagger_doc_item = swagger_doc.forgot_password_post

    @swagger_auto_schema(
        tags=swagger_doc_item['tag'],
        operation_id=swagger_doc_item['url_name'],
        operation_description=swagger_doc_item['description'],
        request_body=openapi.Schema(
            required=swagger_doc_item['required_fields'],
            type=openapi.TYPE_OBJECT,
            properties=swagger_doc_item['fields'],
        ),
        responses=swagger_doc_item['responses'],
    )
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        
        if not serializer.is_valid():
            return Response({
                "status": 400,
                "error": serializer.errors
            })
        
        email = serializer.validated_data.get('email')
        
        try:
            user = common_model.User.objects.get(email=email)
        except common_model.User.DoesNotExist:
            # Don't reveal if email exists or not for security
            return Response({
                "status": 200,
                "message": "If your email is registered, you will receive a password reset link."
            })
        
        # Generate secure token
        token = secrets.token_urlsafe(32)
        expiry_time = timezone.now() + timedelta(hours=24)
        
        # Delete any existing tokens for this user
        common_model.PasswordResetToken.objects.filter(user=user).delete()
        
        # Create new reset token
        reset_token = common_model.PasswordResetToken.objects.create(
            user=user,
            token=token,
            expires_at=expiry_time
        )
        
        # Generate reset URL
        reset_url = f"{request.build_absolute_uri('/auth/reset-password/')}?token={token}"
        
        # Prepare email context
        context = {
            'user': user,
            'reset_url': reset_url,
            'expiry_time': '24 hours',
            'current_year': timezone.now().year,
            'site_name': 'Bhumiputra'
        }
        
        try:
            # Render email template
            html_message = render_to_string('auth_module/email_forgot_password.html', context)
            plain_message = strip_tags(html_message)
            
            # Send email
            send_mail(
                subject='Reset Your Password - Bhumiputra',
                message=plain_message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@bhumiputra.com'),
                recipient_list=[email],
                html_message=html_message,
                fail_silently=False,
            )
            
            return Response({
                "status": 200,
                "message": "Password reset email sent successfully."
            })
            
        except Exception as e:
            # Log the error but don't expose it to the user
            print(f"Email sending failed: {str(e)}")
            return Response({
                "status": 500,
                "message": "Failed to send email. Please try again later."
            })


class ResetPassword(APIView):
    permission_classes = [AllowAny]
    serializer_class = common_serializer.NewPasswordSerializer
    swagger_doc_item = swagger_doc.reset_password_post

    @swagger_auto_schema(
        tags=swagger_doc_item['tag'],
        operation_id=swagger_doc_item['url_name'],
        operation_description=swagger_doc_item['description'],
        request_body=openapi.Schema(
            required=swagger_doc_item['required_fields'],
            type=openapi.TYPE_OBJECT,
            properties=swagger_doc_item['fields'],
        ),
        responses=swagger_doc_item['responses'],
        manual_parameters=[
            openapi.Parameter(
                'token',
                openapi.IN_QUERY,
                description="Password reset token",
                type=openapi.TYPE_STRING,
                required=True
            )
        ]
    )
    def post(self, request):
        token = request.query_params.get('token')
        
        if not token:
            return Response({
                "status": 400,
                "error": "Token is required"
            })
        
        try:
            reset_token = common_model.PasswordResetToken.objects.get(
                token=token,
                is_used=False
            )
        except common_model.PasswordResetToken.DoesNotExist:
            return Response({
                "status": 400,
                "error": "Invalid or expired token"
            })
        
        if reset_token.is_expired():
            return Response({
                "status": 400,
                "error": "Token has expired"
            })
        
        serializer = self.serializer_class(data=request.data)
        
        if not serializer.is_valid():
            return Response({
                "status": 400,
                "error": serializer.errors
            })
        
        # Update user password
        user = reset_token.user
        new_password = serializer.validated_data['password1']
        user.set_password(new_password)
        user.save()
        
        # Mark token as used
        reset_token.is_used = True
        reset_token.save()
        
        # Invalidate all existing auth tokens for security
        Token.objects.filter(user=user).delete()
        
        return Response({
            "status": 200,
            "message": "Password reset successfully. Please login with your new password."
        })


class ResetPasswordPage(APIView):
    """
    GET view to display the password reset form page
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        token = request.query_params.get('token')
        
        if not token:
            return render(request, 'auth_module/reset_password_error.html', {
                'error': 'Invalid reset link'
            })
        
        try:
            reset_token = common_model.PasswordResetToken.objects.get(
                token=token,
                is_used=False
            )
        except common_model.PasswordResetToken.DoesNotExist:
            return render(request, 'auth_module/reset_password_error.html', {
                'error': 'Invalid or expired reset link'
            })
        
        if reset_token.is_expired():
            return render(request, 'auth_module/reset_password_error.html', {
                'error': 'Reset link has expired'
            })
        
        return render(request, 'auth_module/reset_password_form.html', {
            'token': token,
            'user': reset_token.user
        })
    