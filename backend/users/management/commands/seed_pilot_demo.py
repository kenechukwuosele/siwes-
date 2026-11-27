from django.core.management.base import BaseCommand
from django.utils.crypto import get_random_string

from institutions.models import Institution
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
    help = "Seed the pilot with Nigerian institutions and demo staff accounts."

    def add_arguments(self, parser):
        parser.add_argument("--password", help="Use this password for demo accounts.")

    def handle(self, *args, **options):
        password = options["password"] or get_random_string(24)
        schools = {}
        for code, name in INSTITUTIONS:
            institution, _ = Institution.objects.update_or_create(
                code=code,
                defaults={"name": name, "brand_color": "#008751"},
            )
            schools[code] = institution

        accounts = [
            ("ITF-ADMIN", "itf.admin@pilot.siwes.ng", CustomUser.Role.ITF_OFFICER, None, "ITF", "Admin"),
            ("CU-ADMIN", "admin@covenant.pilot.siwes.ng", CustomUser.Role.INSTITUTION_ADMIN, schools["CU"], "Covenant", "Admin"),
            ("CU-SUPERVISOR", "supervisor@covenant.pilot.siwes.ng", CustomUser.Role.SUPERVISOR, schools["CU"], "Covenant", "Supervisor"),
            ("BABC-SUPERVISOR", "supervisor@babcock.pilot.siwes.ng", CustomUser.Role.SUPERVISOR, schools["BABC"], "Babcock", "Supervisor"),
        ]
        for username, email, role, institution, first_name, last_name in accounts:
            user = CustomUser.objects.filter(username=username).first() or CustomUser.objects.filter(email__iexact=email).first()
            if user is None:
                user = CustomUser(username=username)
            user.username = username
            user.email = email
            user.role = role
            user.institution = institution
            user.first_name = first_name
            user.last_name = last_name
            user.is_active = True
            user.is_staff = username == "ITF-ADMIN"
            user.is_superuser = username == "ITF-ADMIN"
            user.staff_id = username.upper().replace(".", "-")
            user.set_password(password)
            user.save()

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(schools)} institutions."))
        self.stdout.write(f"Demo password: {password}")
        self.stdout.write("Accounts: itf.admin, cu.admin, cu.supervisor, babcock.supervisor")
