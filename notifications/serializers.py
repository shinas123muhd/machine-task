from rest_framework import serializers
from .models import LoginNotification


class LoginNotificationSerializer(serializers.ModelSerializer):

    class Meta:
        model = LoginNotification
        fields = [
            'id',
            'email',
            'message',
            'scheduled_at',
            'is_sent',
            'created_at'
        ]