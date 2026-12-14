from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator

class Department(models.Model):
    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Employee(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    designation = models.CharField(max_length=120)
    joining_date = models.DateField()
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Project(models.Model):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[('planned','Planned'),('active','Active'),('completed','Completed')], default='planned')
    progress = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(100)])
    employees = models.ManyToManyField(Employee, through='ProjectAssignment', blank=True)
    def clean(self):
        if self.end_date and self.start_date and self.end_date < self.start_date: raise ValidationError({'end_date':'End date must follow start date.'})
    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(progress__lte=100), name='business_progress_max'), models.CheckConstraint(condition=models.Q(end_date__isnull=True)|models.Q(end_date__gte=models.F('start_date')), name='business_project_dates')]
    def __str__(self): return self.name

class ProjectAssignment(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['project','employee'], name='business_unique_assignment')]
