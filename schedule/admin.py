from django.contrib import admin
from schedule.models import SchoolClass, Student, Subject, Teacher

admin.site.register(Subject)
admin.site.register(Teacher)
admin.site.register(SchoolClass)
admin.site.register(Student)
