from django.db import models
from django.contrib.auth.models import AbstractUser

class StaffUser(AbstractUser):
    """
    Custom authentication model for school staff

    Permissions and staff roles will initially use Django's build in Groups and Permissions
    """
    pass

