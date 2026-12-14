from django.db import migrations, models
class Migration(migrations.Migration):
    initial=True
    dependencies=[]
    operations=[migrations.CreateModel(name='AuditLog',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('created_at',models.DateTimeField(auto_now_add=True,db_index=True)),('actor',models.CharField(blank=True,max_length=150)),('action',models.CharField(db_index=True,max_length=32)),('target',models.CharField(blank=True,max_length=100)),('object_id',models.CharField(blank=True,max_length=64)),('before',models.JSONField(default=dict)),('after',models.JSONField(default=dict)),('request_id',models.CharField(blank=True,db_index=True,max_length=32)),('channel',models.CharField(blank=True,max_length=12)),('status',models.PositiveSmallIntegerField(null=True))],options={'ordering':['-created_at','-pk']})]
