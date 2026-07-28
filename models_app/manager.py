from django.contrib.auth.base_user import BaseUserManager

# class UserManager(BaseUserManager):
#     use_in_migrations = True

#     def create_user(self, username,password=None, **extra_fields):
#         if username is None:
#             raise ValueError('username is Required')
        
#         extra_fields['email'] = self.normalize_email(extra_fields['email'])
#         user = self.model(username=username,**extra_fields)
#         user.set_password(password)
#         user.save(using=self.db)
#         return user

#     def create_superuser(self, username,password=None, **extra_fields):
#         extra_fields.setdefault('is_staff', True)
#         extra_fields.setdefault('is_active', True)
#         extra_fields.setdefault('is_superuser', True)

#         return self.create_user(username,password, **extra_fields)


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if email is None:
            raise ValueError('The Email field must be set')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_superuser', True)

        return self.create_user(email, password, **extra_fields)
