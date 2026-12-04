from datetime import timedelta

from django.contrib.auth import authenticate
from django.db import transaction
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authtoken.models import Token

from .models import LoginNotification
from .serializers import LoginNotificationSerializer
from .tasks import send_login_notification


class LoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(
            username=username,
            password=password
        )

        if user is None:
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        scheduled_time = timezone.now() + timedelta(hours=1)

        notification = LoginNotification.objects.create(
            user=user,
            email=user.email,
            message='You logged in successfully. This is your notification email.',
            scheduled_at=scheduled_time
        )

        # Schedule task only after database transaction commits
        transaction.on_commit(
            lambda: send_login_notification.apply_async(
                args=[notification.id],
                countdown=3600
            )
        )

        token, created = Token.objects.get_or_create(user=user)

        return Response({
            'message': 'Login successful',
            'token': token.key,
            'notification': 'Email scheduled after 1 hour'
        }, status=status.HTTP_200_OK)


class LoginNotificationListView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        notifications = LoginNotification.objects.filter(
            user=request.user
        ).order_by('-created_at')

        serializer = LoginNotificationSerializer(
            notifications,
            many=True
        )

        return Response(serializer.data)