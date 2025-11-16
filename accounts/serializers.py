import re
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User


# Email regex pattern
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')

# Mobile regex pattern (supports international formats, 10-15 digits)
MOBILE_REGEX = re.compile(r'^\+?[1-9]\d{9,14}$')


class SignUpSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False, allow_blank=True)
    mobile = serializers.CharField(required=False, allow_blank=True, max_length=20)
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(required=False, allow_blank=True, max_length=150)
    last_name = serializers.CharField(required=False, allow_blank=True, max_length=150)

    def validate(self, attrs):
        email = attrs.get('email', '').strip()
        mobile = attrs.get('mobile', '').strip()
        
        if not email and not mobile:
            raise serializers.ValidationError({
                'error': 'Either email or mobile must be provided'
            })
        
        if email:
            if not EMAIL_REGEX.match(email):
                raise serializers.ValidationError({
                    'email': 'Invalid email format'
                })
            if User.objects.filter(email=email).exists():
                raise serializers.ValidationError({
                    'email': 'User with this email already exists'
                })
        
        if mobile:
            # Remove spaces and dashes for validation
            mobile_clean = re.sub(r'[\s-]', '', mobile)
            if not MOBILE_REGEX.match(mobile_clean):
                raise serializers.ValidationError({
                    'mobile': 'Invalid mobile number format. Use international format (e.g., +1234567890) or 10-15 digits'
                })
            if User.objects.filter(mobile=mobile_clean).exists():
                raise serializers.ValidationError({
                    'mobile': 'User with this mobile number already exists'
                })
            attrs['mobile'] = mobile_clean
        
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.CharField(required=False, allow_blank=True)
    mobile = serializers.CharField(required=False, allow_blank=True, max_length=20)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get('email', '').strip()
        mobile = attrs.get('mobile', '').strip()
        password = attrs.get('password')
        
        if not email and not mobile:
            raise serializers.ValidationError({
                'error': 'Either email or mobile must be provided'
            })
        
        if email and mobile:
            raise serializers.ValidationError({
                'error': 'Provide either email or mobile, not both'
            })
        
        # Find user by email or mobile
        user = None
        if email:
            if not EMAIL_REGEX.match(email):
                raise serializers.ValidationError({
                    'email': 'Invalid email format'
                })
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                raise serializers.ValidationError({
                    'error': 'Invalid credentials'
                })
        else:
            # Clean mobile number
            mobile_clean = re.sub(r'[\s-]', '', mobile)
            if not MOBILE_REGEX.match(mobile_clean):
                raise serializers.ValidationError({
                    'mobile': 'Invalid mobile number format'
                })
            try:
                user = User.objects.get(mobile=mobile_clean)
            except User.DoesNotExist:
                raise serializers.ValidationError({
                    'error': 'Invalid credentials'
                })
        
        # Authenticate user - check password
        if user:
            # Check password manually since USERNAME_FIELD is email
            # For email users, try authenticate first, then fallback to manual check
            if user.email:
                authenticated_user = authenticate(username=user.email, password=password)
                if not authenticated_user:
                    if not user.check_password(password):
                        raise serializers.ValidationError({
                            'error': 'Invalid credentials'
                        })
                    authenticated_user = user
            else:
                # For mobile-only users, check password manually
                if not user.check_password(password):
                    raise serializers.ValidationError({
                        'error': 'Invalid credentials'
                    })
                authenticated_user = user
            
            if not authenticated_user.is_active:
                raise serializers.ValidationError({
                    'error': 'User account is disabled'
                })
            
            user = authenticated_user
        
        attrs['user'] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'mobile', 'first_name', 'last_name', 'date_joined']
        read_only_fields = ['id', 'date_joined']
