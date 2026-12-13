from django.contrib import admin
from schedule.models import Grade, Schedule, SchoolClass, Student, Subject, Teacher

admin.site.register(Subject)
admin.site.register(Teacher)
admin.site.register(SchoolClass)
admin.site.register(Student)
admin.site.register(Schedule)
admin.site.register(Grade)
