import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('institutions', '0003_normalize_institution_names')]

    operations = [
        migrations.CreateModel(
            name='AcademicUnit',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=255)),
                ('code', models.CharField(max_length=64)),
                ('kind', models.CharField(choices=[('FACULTY', 'Faculty'), ('COLLEGE', 'College'), ('SCHOOL', 'School'), ('DEPARTMENT', 'Department'), ('PROGRAMME', 'Programme')], default='DEPARTMENT', max_length=16)),
                ('supervision_group', models.CharField(blank=True, max_length=64)),
                ('institution', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='academic_units', to='institutions.institution')),
                ('parent', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='children', to='institutions.academicunit')),
            ],
            options={'ordering': ['institution__name', 'name']},
        ),
        migrations.AddConstraint(
            model_name='academicunit',
            constraint=models.UniqueConstraint(fields=('institution', 'code'), name='unique_academic_unit_code'),
        ),
    ]
