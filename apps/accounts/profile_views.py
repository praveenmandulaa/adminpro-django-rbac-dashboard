from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.db import transaction, IntegrityError
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST, require_http_methods
from .decorators import role_required
from .models import User
from .profile_models import ProfilePreference, LoginEvent
from .profile_forms import ProfileForm, PictureForm, PreferenceForm

allowed = role_required(User.Role.USER, User.Role.ADMIN, User.Role.SUPERADMIN)

@allowed
@require_http_methods(['GET','POST'])
def profile(request):
    preference, _ = ProfilePreference.objects.get_or_create(user=request.user)
    form = ProfileForm(instance=request.user)
    picture = PictureForm()
    preferences = PreferenceForm(instance=preference)
    password = PasswordChangeForm(request.user)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'details':
            with transaction.atomic():
                user = User.objects.select_for_update().get(pk=request.user.pk)
                form = ProfileForm(request.POST, instance=user)
                if form.is_valid():
                    try:
                        with transaction.atomic():
                            user = form.save(commit=False)
                            user.save(update_fields=['first_name','last_name','email','phone_number','updated_at'])
                    except IntegrityError:
                        form.add_error('email','Email is already in use.')
                    else:
                        messages.success(request,'Profile updated.')
                        return redirect('accounts:profile')
        elif action == 'picture':
            picture = PictureForm(request.POST, request.FILES)
            if picture.is_valid():
                with transaction.atomic():
                    user = User.objects.select_for_update().get(pk=request.user.pk)
                    user.profile_image = picture.cleaned_data['picture']
                    user.save(update_fields=['profile_image','updated_at'])
                messages.success(request,'Picture updated.')
                return redirect('accounts:profile')
        elif action == 'preferences':
            preferences = PreferenceForm(request.POST, instance=preference)
            if preferences.is_valid():
                preferences.save()
                messages.success(request,'Preferences saved.')
                return redirect('accounts:profile')
        elif action == 'password':
            with transaction.atomic():
                user = User.objects.select_for_update().get(pk=request.user.pk)
                password = PasswordChangeForm(user, request.POST)
                if password.is_valid():
                    user = password.save(commit=False)
                    user.save(update_fields=['password','updated_at'])
                    update_session_auth_hash(request,user)
                    messages.success(request,'Password changed.')
                    return redirect('accounts:profile')
        else:
            from django.http import HttpResponseBadRequest
            return HttpResponseBadRequest('Unknown action')
    return render(request,'accounts/profile/index.html',{'page_title':'My Profile','form':form,'picture':picture,'preferences':preferences,'password':password,'events':LoginEvent.objects.filter(user=request.user)[:20]})

@allowed
@require_POST
def remove_picture(request):
    User.objects.filter(pk=request.user.pk).update(profile_image=None)
    messages.success(request,'Picture removed.')
    return redirect('accounts:profile')
