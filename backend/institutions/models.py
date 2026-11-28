from django.db import models
import re

class Institution(models.Model):
    name = models.CharField(max_length=255)
    normalized_name = models.CharField(max_length=255, unique=True, editable=False)
    code = models.CharField(max_length=50, unique=True)
    address = models.TextField(blank=True, null=True)
    brand_color = models.CharField(max_length=7, default='#10b981', help_text="Hex code of the school's primary color")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.name = ' '.join(self.name.split())
        self.normalized_name = re.sub(r'\s+', ' ', self.name).casefold()
        super().save(*args, **kwargs)


class AcademicUnit(models.Model):
    """An institution-owned academic structure, intentionally not a fixed taxonomy.

    A school can model a faculty, college, school, department, or programme at
    whatever depth it uses.  `supervision_group` is the cross-cutting academic
    discipline used to match SIWES students to supervisors.
    """

    class Kind(models.TextChoices):
        FACULTY = 'FACULTY', 'Faculty'
        COLLEGE = 'COLLEGE', 'College'
        SCHOOL = 'SCHOOL', 'School'
        DEPARTMENT = 'DEPARTMENT', 'Department'
        PROGRAMME = 'PROGRAMME', 'Programme'

    institution = models.ForeignKey(Institution, on_delete=models.CASCADE, related_name='academic_units')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=64)
    kind = models.CharField(max_length=16, choices=Kind.choices, default=Kind.DEPARTMENT)
    supervision_group = models.CharField(max_length=64, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['institution', 'code'], name='unique_academic_unit_code')]
        ordering = ['institution__name', 'name']

    def __str__(self):
        return f'{self.institution.code}: {self.name}'
