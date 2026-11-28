import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('institutions', '0004_academicunit'),
        ('users', '0005_supervisor_invitations'),
    ]

    operations = [
        migrations.AddField(
            model_name='customuser', name='academic_unit',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='members', to='institutions.academicunit'),
        ),
        migrations.AddField(model_name='customuser', name='is_provisioned', field=models.BooleanField(default=False)),
        migrations.AddField(model_name='customuser', name='supervision_group', field=models.CharField(blank=True, max_length=64)),
    ]
