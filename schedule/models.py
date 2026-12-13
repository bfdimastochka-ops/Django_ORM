from django.db import models


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} — {self.description}" if self.description else self.name


class Teacher(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='teachers',
    )

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.subject.name})"


class SchoolClass(models.Model):
    name = models.CharField(max_length=50, unique=True)
    year = models.PositiveIntegerField()

    class Meta:
        ordering = ['year', 'name']

    def __str__(self):
        return f"{self.name} (рік навчання: {self.year})"


class Student(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name='students',
    )

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.school_class.name})"


class Schedule(models.Model):
    DAYS_OF_WEEK = [
        ('Понеділок', 'Понеділок'),
        ('Вівторок', 'Вівторок'),
        ('Середа', 'Середа'),
        ('Четвер', 'Четвер'),
        ("П'ятниця", "П'ятниця"),
        ('Субота', 'Субота'),
        ('Неділя', 'Неділя'),
    ]

    day_of_week = models.CharField(max_length=20, choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='schedules',
    )
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name='schedules',
    )
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name='schedules',
    )

    class Meta:
        ordering = ['day_of_week', 'start_time']

    def __str__(self):
        time_str = (
            self.start_time.strftime('%H:%M')
            if hasattr(self.start_time, 'strftime')
            else str(self.start_time)
        )
        return (
            f"{self.day_of_week} {time_str} | {self.school_class.name} — "
            f"{self.subject.name} ({self.teacher.first_name} {self.teacher.last_name})"
        )


class Grade(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='grades',
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='grades',
    )
    value = models.PositiveSmallIntegerField()
    date = models.DateField()

    class Meta:
        ordering = ['-date', 'id']

    def __str__(self):
        return (
            f"{self.student.first_name} {self.student.last_name} | "
            f"{self.subject.name}: {self.value} ({self.date})"
        )
