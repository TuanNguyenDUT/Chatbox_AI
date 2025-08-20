from django.db import models

class UserAccount(models.Model):
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)  # Có thể mã hóa sau

    def __str__(self):
        return self.username
