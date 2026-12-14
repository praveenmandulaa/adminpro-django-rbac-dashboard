from django.contrib import messages
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.db import transaction, IntegrityError
from django.db.models import Q
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST, require_safe
from .models import User
from .forms import ManagedUserCreateForm, ManagedUserUpdateForm
from .decorators import admin_required, superadmin_required, permission_required


def manageable(actor):
    qs = User.objects.filter(is_superuser=False, is_staff=False)
    if actor.is_super_admin:
        return qs.filter(role__in=[User.Role.USER, User.Role.ADMIN])
    return qs.filter(role=User.Role.USER)


def visible(actor):
    return User.objects.all() if actor.is_super_admin else manageable(actor)


def sync_role(account):
    account.groups.remove(*account.groups.exclude(name__startswith="CUSTOM:"))
    account.groups.add(Group.objects.get(name=account.role))
    account.user_permissions.clear()


@admin_required
@permission_required("accounts.view_user")
@require_safe
def user_list(request):
    qs = visible(request.user)
    q = request.GET.get("q", "").strip()[:200]
    role = request.GET.get("role", "")
    status = request.GET.get("status", "")
    if q:
        qs = qs.filter(Q(username__icontains=q) | Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(phone_number__icontains=q))
    if role in User.Role.values:
        qs = qs.filter(role=role)
    if status in ("active", "inactive"):
        qs = qs.filter(is_active=status == "active")
    page = Paginator(qs.order_by("-created_at", "-pk"), 10).get_page(request.GET.get("page"))
    return render(request, "accounts/users/list.html", {"page_title": "Manage Users", "page_obj": page, "q": q, "role": role, "status": status, "editable_ids": set(manageable(request.user).filter(pk__in=[u.pk for u in page]).values_list("pk", flat=True))})


@admin_required
@permission_required("accounts.view_user")
@require_safe
def user_detail(request, pk):
    account = get_object_or_404(visible(request.user), pk=pk)
    return render(request, "accounts/users/detail.html", {"page_title": "User Details", "account": account, "editable": manageable(request.user).filter(pk=pk).exists()})


def save_form(form):
    account = form.save(commit=False)
    account.is_staff = False
    account.is_superuser = False
    account.save()
    sync_role(account)
    return account


@admin_required
@permission_required("accounts.add_user")
@require_http_methods(["GET", "POST"])
def user_create(request):
    form = ManagedUserCreateForm(request.POST if request.method == "POST" else None, actor=request.user)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                save_form(form)
        except IntegrityError:
            form.add_error(None, "Username or email already exists.")
        else:
            messages.success(request, "User created successfully.")
            return redirect("accounts:user_list")
    return render(request, "accounts/users/form.html", {"page_title": "Create User", "form": form})


@admin_required
@permission_required("accounts.change_user")
@require_http_methods(["GET", "POST"])
@transaction.atomic
def user_update(request, pk):
    account = get_object_or_404(manageable(request.user).select_for_update(), pk=pk)
    form = ManagedUserUpdateForm(request.POST if request.method == "POST" else None, instance=account, actor=request.user)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                save_form(form)
        except IntegrityError:
            form.add_error(None, "Username or email already exists.")
        else:
            messages.success(request, "User updated successfully.")
            return redirect("accounts:user_list")
    return render(request, "accounts/users/form.html", {"page_title": "Edit User", "form": form})


@superadmin_required
@require_POST
@transaction.atomic
def user_delete(request, pk):
    account = get_object_or_404(manageable(request.user).select_for_update(), pk=pk)
    account.delete()
    messages.success(request, "User deleted successfully.")
    return redirect("accounts:user_list")


@admin_required
@permission_required("accounts.change_user")
@require_POST
@transaction.atomic
def user_status(request, pk):
    account = get_object_or_404(manageable(request.user).select_for_update(), pk=pk)
    status = request.POST.get("status")
    if status not in ("active", "inactive"):
        raise PermissionDenied
    account.is_active = status == "active"
    account.save(update_fields=["is_active", "updated_at"])
    messages.success(request, "Account status updated.")
    return redirect("accounts:user_list")
