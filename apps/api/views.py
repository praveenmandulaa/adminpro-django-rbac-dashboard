from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import serializers, viewsets, generics, filters, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView, exception_handler
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from drf_spectacular.utils import extend_schema
from django_filters.rest_framework import DjangoFilterBackend
from apps.accounts.user_views import manageable, visible, sync_role
from apps.accounts.forms import ManagedUserCreateForm, ManagedUserUpdateForm
from apps.accounts.profile_forms import ProfileForm
from apps.business.models import Department, Employee, Project
from apps.business.views import allowed
User = get_user_model()

def errors(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        response.data = {'status': response.status_code, 'errors': response.data}
    return response

def valid_actor(user):
    return user.is_authenticated and user.is_active and (not user.is_superuser or user.is_super_admin)

class LoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        if not valid_actor(self.user):
            raise PermissionDenied()
        from apps.audit.service import record
        record('LOGIN','authentication',actor=self.user)
        return data

class Login(TokenObtainPairView):
    serializer_class = LoginSerializer
    throttle_scope = 'api_auth'

class Refresh(TokenRefreshView):
    throttle_scope = 'api_auth'

class LogoutInput(serializers.Serializer):
    refresh = serializers.CharField()

class Logout(APIView):
    @extend_schema(request=LogoutInput, responses={204: None})
    def post(self, request):
        form = LogoutInput(data=request.data); form.is_valid(raise_exception=True)
        try:
            token = RefreshToken(form.validated_data['refresh'])
            if str(token['user_id']) != str(request.user.pk): raise PermissionDenied()
            token.blacklist()
            from apps.audit.service import record
            record('LOGOUT','authentication',actor=request.user)
        except TokenError as exc: raise ValidationError('Invalid refresh token.') from exc
        return Response(status=204)

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id','username','email','first_name','last_name','phone_number','role')
        read_only_fields = ('id','username','role')
    def update(self, instance, validated_data):
        form = ProfileForm({**{k:getattr(instance,k) for k in ProfileForm.Meta.fields}, **validated_data}, instance=instance)
        if not form.is_valid(): raise ValidationError(form.errors.get_json_data())
        return form.save()

class Profile(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    def get_object(self): return self.request.user

class PasswordInput(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password1 = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password2 = serializers.CharField(write_only=True, trim_whitespace=False)

class Password(APIView):
    @extend_schema(request=PasswordInput, responses={204:None})
    def post(self, request):
        data = PasswordInput(data=request.data); data.is_valid(raise_exception=True)
        form = PasswordChangeForm(request.user, data.validated_data)
        if not form.is_valid(): raise ValidationError(form.errors.get_json_data())
        with transaction.atomic():
            form.save()
            from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
            for token in OutstandingToken.objects.filter(user=request.user): BlacklistedToken.objects.get_or_create(token=token)
        return Response(status=204)

class UserSerializer(serializers.ModelSerializer):
    password1 = serializers.CharField(write_only=True, required=False, trim_whitespace=False)
    password2 = serializers.CharField(write_only=True, required=False, trim_whitespace=False)
    class Meta:
        model = User
        fields = ('id','username','email','first_name','last_name','phone_number','role','is_active','password1','password2')
        read_only_fields = ('id',)
    def validate(self, attrs):
        actor = self.context['request'].user
        cls = ManagedUserUpdateForm if self.instance else ManagedUserCreateForm
        data = {k:getattr(self.instance,k) for k in ManagedUserUpdateForm.Meta.fields} if self.instance else {'role':'USER','is_active':True}
        data.update(attrs)
        if self.instance and ('password1' in attrs or 'password2' in attrs): raise ValidationError('Use the password endpoint.')
        self.form = cls(data, actor=actor, **({'instance':self.instance} if self.instance else {}))
        if not self.form.is_valid(): raise ValidationError(self.form.errors.get_json_data())
        return attrs
    def persist(self):
        old_role = User.objects.filter(pk=self.instance.pk).values_list('role',flat=True).first() if self.instance else None
        account = self.form.save(commit=False)
        account.is_staff = account.is_superuser = False
        account.save()
        if old_role != account.role: sync_role(account)
        return account
    def create(self, validated_data): return self.persist()
    def update(self, instance, validated_data): return self.persist()

class SafeWrites:
    def perform_create(self, serializer):
        try:
            with transaction.atomic(): serializer.save()
        except IntegrityError as exc: raise ValidationError('Conflicting record or constraint violation.') from exc
    perform_update = perform_create
    def perform_destroy(self, instance):
        try:
            with transaction.atomic(): instance.delete()
        except IntegrityError as exc: raise ValidationError('Record is referenced by another record.') from exc

class Users(SafeWrites, viewsets.ModelViewSet):
    serializer_class = UserSerializer
    queryset = User.objects.none()
    filterset_fields = ('role','is_active')
    search_fields = ('username','email','first_name','last_name')
    ordering_fields = ('id','username','created_at')
    ordering = ('-id',)
    def get_queryset(self):
        actor = self.request.user
        if not valid_actor(actor) or not (actor.is_admin or actor.is_super_admin): return User.objects.none()
        return visible(actor) if self.action in ('list','retrieve') else manageable(actor)
    def initial(self, request, *args, **kwargs):
        super().initial(request,*args,**kwargs)
        actor=request.user
        perm={'list':'view','retrieve':'view','create':'add','update':'change','partial_update':'change','destroy':'delete'}.get(self.action)
        if not valid_actor(actor) or not (actor.is_admin or actor.is_super_admin) or (perm and not actor.has_perm('accounts.'+perm+'_user')) or (perm=='delete' and not actor.is_super_admin): raise PermissionDenied()
    @transaction.atomic
    def update(self, request,*args,**kwargs): return super().update(request,*args,**kwargs)
    @transaction.atomic
    def destroy(self, request,*args,**kwargs): return super().destroy(request,*args,**kwargs)
    def get_object(self):
        if self.action in ('update','partial_update','destroy'):
            return get_object_or_404(self.get_queryset().select_for_update(),pk=self.kwargs['pk'])
        return super().get_object()

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model=Department
        fields=('id','name','code','description','is_active')
class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model=Employee
        fields=('id','name','email','department','designation','joining_date','is_active')
class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model=Project
        fields=('id','name','description','start_date','end_date','status','progress')
    def validate(self, attrs):
        start=attrs.get('start_date',getattr(self.instance,'start_date',None)); end=attrs.get('end_date',getattr(self.instance,'end_date',None))
        if start and end and end<start: raise ValidationError({'end_date':'End date must follow start date.'})
        return attrs
class AssignmentSerializer(serializers.Serializer):
    employees=serializers.PrimaryKeyRelatedField(many=True,queryset=Employee.objects.all())

class Business(SafeWrites, viewsets.ModelViewSet):
    ordering_fields=('id','name')
    ordering=('name','id')
    def initial(self, request,*args,**kwargs):
        super().initial(request,*args,**kwargs)
        model=self.queryset.model; actor=request.user
        perm={'create':'add','update':'change','partial_update':'change','destroy':'delete','assignments':'change'}.get(self.action,'view')
        if not allowed(actor,model,'view') or not allowed(actor,model,perm): raise PermissionDenied()
        if model is Employee and perm in ('add','change') and not allowed(actor,Department,'view'): raise PermissionDenied()
        if self.action=='assignments' and not allowed(actor,Employee,'view'): raise PermissionDenied()
class Departments(Business):
    queryset=Department.objects.all(); serializer_class=DepartmentSerializer
    filterset_fields=('is_active',); search_fields=('name','code')
class Employees(Business):
    queryset=Employee.objects.select_related('department'); serializer_class=EmployeeSerializer
    filterset_fields=('is_active','department'); search_fields=('name','email','designation')
class Projects(Business):
    queryset=Project.objects.all(); serializer_class=ProjectSerializer
    filterset_fields=('status',); search_fields=('name','description')
    @extend_schema(request=AssignmentSerializer,responses=AssignmentSerializer)
    @action(detail=True,methods=['put'])
    @transaction.atomic
    def assignments(self,request,pk=None):
        project=get_object_or_404(Project.objects.select_for_update(),pk=pk)
        data=AssignmentSerializer(data=request.data); data.is_valid(raise_exception=True)
        project.employees.set(data.validated_data['employees'])
        return Response(AssignmentSerializer({'employees':project.employees.all()}).data)

# Phase 11 JWT audit
