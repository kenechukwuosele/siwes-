from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.crypto import get_random_string

from institutions.models import AcademicUnit, Institution
from logbooks.models import LogEntry
from users.models import CustomUser


INSTITUTIONS = [
    ("ABU", "Ahmadu Bello University"),
    ("BUK", "Bayero University, Kano"),
    ("BABC", "Babcock University"),
    ("CU", "Covenant University"),
    ("FUTA", "Federal University of Technology Akure"),
    ("FUTM", "Federal University of Technology Minna"),
    ("FUTO", "Federal University of Technology Owerri"),
    ("LASU", "Lagos State University"),
    ("NAU", "Nnamdi Azikiwe University"),
    ("OAU", "Obafemi Awolowo University"),
    ("UI", "University of Ibadan"),
    ("UNIBEN", "University of Benin"),
    ("UNICAL", "University of Calabar"),
    ("UNIJOS", "University of Jos"),
    ("UNILAG", "University of Lagos"),
    ("UNILORIN", "University of Ilorin"),
    ("UNIPORT", "University of Port Harcourt"),
    ("UNIUYO", "University of Uyo"),
    ("UNN", "University of Nigeria, Nsukka"),
    ("UNIABUJA", "University of Abuja"),
]


class Command(BaseCommand):
    help = "Seed a repeatable Nigerian SIWES end-to-end demonstration dataset."

    def add_arguments(self, parser):
        parser.add_argument("--password", help="Use this password for demo accounts.")

    def handle(self, *args, **options):
        password = options["password"] or get_random_string(24)
        with transaction.atomic():
            schools = {}
            for code, name in INSTITUTIONS:
                # Older pilot databases may already contain the same school
                # under a different code.  The normalized name is unique, so
                # resolve either identity before deciding to create it.
                institution = (
                    Institution.objects.filter(code=code).first()
                    or Institution.objects.filter(normalized_name=name.casefold()).first()
                )
                if institution is None:
                    institution = Institution(code=code)
                institution.name = name
                institution.brand_color = "#008751"
                institution.save()
                schools[code] = institution

            units = {}
            unit_rows = [
                ('CU-EIE', 'CU', 'Electrical and Information Engineering', 'SCHOOL', 'EIE', None),
                ('CU-EIE-EE', 'CU', 'Electrical and Electronics Engineering', 'PROGRAMME', 'EIE', 'CU-EIE'),
                ('CU-EIE-CE', 'CU', 'Computer Engineering', 'PROGRAMME', 'EIE', 'CU-EIE'),
                ('CU-EIE-ICE', 'CU', 'Information and Communication Engineering', 'PROGRAMME', 'EIE', 'CU-EIE'),
                ('CU-CS', 'CU', 'Computer Science', 'DEPARTMENT', 'SOFTWARE', None),
                ('BABC-CS', 'BABC', 'Computer Science', 'DEPARTMENT', 'SOFTWARE', None),
                ('UNILAG-CS', 'UNILAG', 'Computer Science', 'DEPARTMENT', 'COMPUTING', None),
                ('UNILAG-CPE', 'UNILAG', 'Computer Engineering', 'DEPARTMENT', 'COMPUTING', None),
            ]
            for code, institution_code, name, kind, group, parent_code in unit_rows:
                unit, _ = AcademicUnit.objects.update_or_create(
                    institution=schools[institution_code], code=code,
                    defaults={'name': name, 'kind': kind, 'supervision_group': group},
                )
                units[code] = unit
            for code, institution_code, name, kind, group, parent_code in unit_rows:
                if parent_code:
                    units[code].parent = units[parent_code]
                    units[code].save(update_fields=['parent'])

            accounts = [
                ("ITF-ADMIN", "itf.admin@pilot.siwes.ng", CustomUser.Role.ITF_OFFICER, None, "ITF", "Admin", None, None, None),
                ("CU-ADMIN", "admin@covenant.pilot.siwes.ng", CustomUser.Role.INSTITUTION_ADMIN, schools["CU"], "Adaeze", "Okafor", None, None, None),
                ("CU-SUPERVISOR", "supervisor@covenant.pilot.siwes.ng", CustomUser.Role.SUPERVISOR, schools["CU"], "Chinedu", "Ibe", None, None, "Computer Science"),
                ("BABC-ADMIN", "admin@babcock.pilot.siwes.ng", CustomUser.Role.INSTITUTION_ADMIN, schools["BABC"], "Tolulope", "Akinola", None, None, None),
                ("BABC-SUPERVISOR", "supervisor@babcock.pilot.siwes.ng", CustomUser.Role.SUPERVISOR, schools["BABC"], "Bolanle", "Adebayo", None, None, "Information Technology"),
                ("UNILAG-ADMIN", "admin@unilag.pilot.siwes.ng", CustomUser.Role.INSTITUTION_ADMIN, schools["UNILAG"], "Ifeoma", "Nwosu", None, None, None),
                ("UNILAG-SUPERVISOR", "supervisor@unilag.pilot.siwes.ng", CustomUser.Role.SUPERVISOR, schools["UNILAG"], "Ibrahim", "Lawal", None, None, "Systems Engineering"),
                ("CU-2022-001", "amara.okoye@students.covenant.pilot.siwes.ng", CustomUser.Role.STUDENT, schools["CU"], "Amara", "Okoye", "CU/CSC/2022/001", "Computer Science", None),
                ("CU-2022-002", "david.ade@students.covenant.pilot.siwes.ng", CustomUser.Role.STUDENT, schools["CU"], "David", "Adeyemi", "CU/CSC/2022/002", "Computer Science", None),
                ("BABC-2022-001", "zainab.bello@students.babcock.pilot.siwes.ng", CustomUser.Role.STUDENT, schools["BABC"], "Zainab", "Bello", "BABC/CSC/2022/001", "Computer Science", None),
                ("UNILAG-2022-001", "chukwuemeka.obi@students.unilag.pilot.siwes.ng", CustomUser.Role.STUDENT, schools["UNILAG"], "Chukwuemeka", "Obi", "UNILAG/CMP/2022/001", "Computer Engineering", None),
            ]
            seeded_users = {}
            for username, email, role, institution, first_name, last_name, matric_number, course, department in accounts:
                user = (
                    CustomUser.objects.filter(username=username).first()
                    or CustomUser.objects.filter(email__iexact=email).first()
                    or CustomUser.objects.filter(staff_id=username.upper().replace(".", "-")).first()
                )
                if user is None:
                    user = CustomUser(username=username)
                user.username = username
                user.email = email
                user.role = role
                user.institution = institution
                user.first_name = first_name
                user.last_name = last_name
                user.matric_number = matric_number
                user.course = course
                user.department = department
                user.is_active = True
                user.is_staff = username == "ITF-ADMIN"
                user.is_superuser = username == "ITF-ADMIN"
                user.staff_id = username.upper().replace(".", "-")
                user.academic_unit = {
                    'CU-SUPERVISOR': units['CU-CS'], 'CU-2022-001': units['CU-CS'], 'CU-2022-002': units['CU-CS'],
                    'BABC-SUPERVISOR': units['BABC-CS'], 'BABC-2022-001': units['BABC-CS'],
                    'UNILAG-SUPERVISOR': units['UNILAG-CPE'], 'UNILAG-2022-001': units['UNILAG-CPE'],
                }.get(username)
                user.supervision_group = user.academic_unit.supervision_group if user.academic_unit else ''
                user.set_password(password)
                user.save()
                seeded_users[username] = user

            assignments = {
                "CU-2022-001": "CU-SUPERVISOR",
                "CU-2022-002": "CU-SUPERVISOR",
                "BABC-2022-001": "BABC-SUPERVISOR",
                "UNILAG-2022-001": "UNILAG-SUPERVISOR",
            }
            for student_username, supervisor_username in assignments.items():
                student = seeded_users[student_username]
                student.assigned_supervisor = seeded_users[supervisor_username]
                student.assignment_status = CustomUser.AssignmentStatus.ASSIGNED
                student.placement_org = {
                    "CU-2022-001": "Interswitch Group, Victoria Island",
                    "CU-2022-002": "MainOne (Equinix), Lagos",
                    "BABC-2022-001": "Flutterwave, Lagos",
                    "UNILAG-2022-001": "Nigerian Communications Commission, Abuja",
                }[student_username]
                student.save(update_fields=["assigned_supervisor", "assignment_status", "placement_org"])

            demo_logs = [
                ("CU-2022-001", "2026-08-04", 1, "Completed company onboarding, configured my development workstation, and reviewed the team software delivery process.", LogEntry.Status.APPROVED, "Clear first-week report. Keep documenting your learning outcomes."),
                ("CU-2022-001", "2026-08-11", 2, "Built and tested a responsive dashboard component for the internal merchant operations portal with the product team.", LogEntry.Status.PENDING, ""),
                ("CU-2022-002", "2026-08-05", 1, "Mapped network equipment in the data centre and documented the escalation procedure with the infrastructure team.", LogEntry.Status.REJECTED, "Please add the tools used and what you learned from the exercise."),
                ("BABC-2022-001", "2026-08-06", 1, "Implemented validation tests for payment API requests and participated in the daily engineering stand-up meeting.", LogEntry.Status.APPROVED, "Good evidence of practical software quality assurance work."),
                ("UNILAG-2022-001", "2026-08-07", 1, "Assisted with a spectrum monitoring report and learned how field measurements are recorded for regulatory review.", LogEntry.Status.PENDING, ""),
            ]
            for student_username, date, week_number, description, status, comment in demo_logs:
                LogEntry.objects.update_or_create(
                    student=seeded_users[student_username], date=date,
                    defaults={"week_number": week_number, "activity_description": description, "status": status, "supervisor_comment": comment},
                )

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(schools)} institutions."))
        self.stdout.write(f"Demo password: {password}")
        self.stdout.write("Accounts: ITF-ADMIN, CU-ADMIN, CU-SUPERVISOR, CU-2022-001, CU-2022-002, BABC-ADMIN, BABC-SUPERVISOR, BABC-2022-001, UNILAG-ADMIN, UNILAG-SUPERVISOR, UNILAG-2022-001")
