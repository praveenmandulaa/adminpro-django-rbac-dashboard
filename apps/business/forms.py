from django import forms
from .models import Department, Employee, Project
class DepartmentForm(forms.ModelForm):
    class Meta:
        model=Department
        fields=['name','code','description','is_active']
class EmployeeForm(forms.ModelForm):
    class Meta:
        model=Employee
        fields=['name','email','department','designation','joining_date','is_active']
        widgets={'joining_date':forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d')}
class ProjectForm(forms.ModelForm):
    class Meta:
        model=Project
        fields=['name','description','start_date','end_date','status','progress']
        widgets={k:forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d') for k in ['start_date','end_date']}
class AssignmentForm(forms.Form):
    employees=forms.ModelMultipleChoiceField(queryset=Employee.objects.all().order_by('name'),required=False,widget=forms.CheckboxSelectMultiple)
