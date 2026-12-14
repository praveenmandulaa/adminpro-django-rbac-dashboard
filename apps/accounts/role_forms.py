from django import forms
from django.contrib.auth.models import Group
from .role_services import PREFIX, SYSTEM, allowed_permissions, custom_roles

class RoleForm(forms.Form):
    name = forms.CharField(max_length=100)
    permissions = forms.ModelMultipleChoiceField(queryset=Group.objects.none(), required=False, widget=forms.CheckboxSelectMultiple)
    def __init__(self, *args, group=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.group = group
        self.fields['permissions'].queryset = allowed_permissions()
        self.fields['permissions'].label_from_instance = lambda p: f'{p.content_type.app_label} / {p.content_type.model} — {p.name}'
        self.fields['name'].widget.attrs['class'] = 'ui-input'
        if group:
            self.initial.update(name=group.name[len(PREFIX):], permissions=group.permissions.all())
    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if not name or name.upper() in SYSTEM or ':' in name:
            raise forms.ValidationError('Choose a non-system role name without colons.')
        name = PREFIX + name
        qs = Group.objects.filter(name__iexact=name)
        if self.group:
            qs = qs.exclude(pk=self.group.pk)
        if qs.exists():
            raise forms.ValidationError('Role already exists.')
        return name

class AssignmentForm(forms.Form):
    roles = forms.ModelMultipleChoiceField(queryset=Group.objects.none(), required=False, widget=forms.CheckboxSelectMultiple)
    def __init__(self, *args, account, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['roles'].queryset = custom_roles().order_by('name')
        self.fields['roles'].label_from_instance = lambda g: g.name[len(PREFIX):]
        self.initial['roles'] = account.groups.filter(name__startswith=PREFIX)
