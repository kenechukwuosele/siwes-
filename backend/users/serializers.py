from rest_framework import serializers
from django.contrib.auth import get_user_model
from institutions.serializers import InstitutionSerializer
from institutions.models import Institution
from .services import automatically_assign_student
from .models import InstitutionNotification, SupervisorInvitation

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    institution_details = InstitutionSerializer(source='institution', read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'first_name', 'last_name', 
                  'matric_number', 'course', 'placement_org', 'institution', 'institution_details', 'assigned_supervisor', 'assignment_status', 'is_active',
                  'academic_unit', 'supervision_group', 'is_provisioned', 'acceptance_letter', 'date_joined']
        read_only_fields = ['id', 'username', 'role', 'institution', 'academic_unit', 'supervision_group', 'is_provisioned', 'assigned_supervisor', 'assignment_status', 'is_active', 'date_joined']

    def validate_acceptance_letter(self, value):
        if value and value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("Acceptance letters must be 5 MB or smaller.")
        return value


class InstitutionNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = InstitutionNotification
        fields = ['id', 'student', 'message', 'is_read', 'created_at']
        read_only_fields = fields


class SupervisorInvitationSerializer(serializers.ModelSerializer):
    supervisor_name = serializers.SerializerMethodField()
    class Meta:
        model = SupervisorInvitation
        fields = ['id', 'supervisor_name', 'status', 'expires_at', 'activated_at', 'created_at']

    def get_supervisor_name(self, obj):
        return obj.supervisor.get_full_name() or obj.supervisor.username

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    institution = serializers.PrimaryKeyRelatedField(queryset=Institution.objects.all(), required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'role', 'first_name', 'last_name',
                  'matric_number', 'institution', 'course']
        # The matching inactive record already owns these unique identifiers.
        extra_kwargs = {'username': {'validators': []}, 'matric_number': {'validators': []}}

    def validate_role(self, value):
        # Staff accounts are provisioned by platform administrators, never self-registered.
        if value != User.Role.STUDENT:
            raise serializers.ValidationError("Only student self-registration is available.")
        return value
    
    def validate(self, data):
        role = data.get('role', User.Role.STUDENT)
        if role == 'STUDENT' and not data.get('matric_number'):
            raise serializers.ValidationError({"matric_number": "Matric number is required for students."})
                 
        return data

    def create(self, validated_data):
        """Activate a school-provisioned record; never create an unverified matric number."""
        institution = validated_data.pop('institution')
        username = validated_data['username'].strip()
        matric_number = validated_data.get('matric_number', '').strip()
        user = User.objects.filter(
            role=User.Role.STUDENT,
            is_provisioned=True,
            is_active=False,
            institution=institution,
            username__iexact=username,
            matric_number__iexact=matric_number,
        ).first()
        if user is None:
            raise serializers.ValidationError({
                'matric_number': 'This matric number has not been provisioned by your school SIWES administrator.'
            })
        provisioned_email = (user.email or '').casefold()
        submitted_email = validated_data.get('email', '').casefold()
        if provisioned_email and provisioned_email != submitted_email:
            raise serializers.ValidationError({'email': 'This email does not match the school-provisioned SIWES record.'})

        user.email = validated_data.get('email', user.email)
        user.first_name = validated_data.get('first_name', user.first_name)
        user.last_name = validated_data.get('last_name', user.last_name)
        user.course = validated_data.get('course', user.course)
        user.set_password(validated_data['password'])
        user.is_active = True
        user.save(update_fields=['email', 'first_name', 'last_name', 'course', 'password', 'is_active'])
        automatically_assign_student(user)
        return user
