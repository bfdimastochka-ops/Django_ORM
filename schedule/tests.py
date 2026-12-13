import datetime
from io import StringIO
from unittest.mock import patch
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from schedule import services
from schedule.cli import run_cli
from schedule.models import Grade, Schedule, SchoolClass, Student, Subject, Teacher


class SubjectAndSchoolClassTests(TestCase):
    def test_subject_crud(self):
        subject = services.create_subject('Математика', 'Алгебра та геометрія')
        self.assertEqual(subject.name, 'Математика')
        self.assertEqual(subject.description, 'Алгебра та геометрія')
        self.assertIn('Математика', str(subject))

        updated = services.update_subject(subject.id, name='Вища математика', description='Поглиблений курс')
        self.assertEqual(updated.name, 'Вища математика')
        self.assertEqual(updated.description, 'Поглиблений курс')

        self.assertEqual(len(services.list_subjects()), 1)
        services.delete_subject(subject.id)
        self.assertEqual(Subject.objects.count(), 0)

    def test_school_class_crud(self):
        school_class = services.create_school_class('10-А', 10)
        self.assertEqual(school_class.name, '10-А')
        self.assertEqual(school_class.year, 10)
        self.assertIn('10-А', str(school_class))

        updated = services.update_school_class(school_class.id, name='11-А', year=11)
        self.assertEqual(updated.name, '11-А')
        self.assertEqual(updated.year, 11)

        self.assertEqual(len(services.list_school_classes()), 1)
        services.delete_school_class(school_class.id)
        self.assertEqual(SchoolClass.objects.count(), 0)

    def test_unique_constraints_prevent_duplicates(self):
        services.create_subject('Фізика', 'Механіка')
        with self.assertRaises(ValidationError):
            services.create_subject('Фізика', 'Оптика')
        with self.assertRaises(ValidationError):
            services.create_subject('фізика', 'Термодинаміка')
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Subject.objects.create(name='Фізика', description='Дублікат ORM')

        chem = services.create_subject('Хімія', 'Органічна')
        with self.assertRaises(ValidationError):
            services.update_subject(chem.id, name='Фізика')

        services.create_school_class('9-Б', 9)
        with self.assertRaises(ValidationError):
            services.create_school_class('9-Б', 9)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                SchoolClass.objects.create(name='9-Б', year=9)

        other_class = services.create_school_class('9-В', 9)
        with self.assertRaises(ValidationError):
            services.update_school_class(other_class.id, name='9-Б')

    def test_update_and_delete_nonexistent_records_raise_validation_error(self):
        with self.assertRaises(ValidationError):
            services.update_subject(9999, name='Біологія')
        with self.assertRaises(ValidationError):
            services.delete_subject(9999)
        with self.assertRaises(ValidationError):
            services.update_school_class(9999, name='8-А')
        with self.assertRaises(ValidationError):
            services.delete_school_class(9999)


class RelationsAndValidationTests(TestCase):
    def setUp(self):
        self.subject = services.create_subject('Історія', 'Історія України')
        self.school_class = services.create_school_class('8-А', 8)
        self.teacher = services.create_teacher('Олена', 'Ковальчук', self.subject.id)
        self.student = services.create_student('Тарас', 'Шевченко', self.school_class.id)

    def test_teacher_creation_and_fk_validation(self):
        self.assertEqual(Teacher.objects.count(), 1)
        self.assertEqual(self.teacher.subject, self.subject)
        self.assertIn('Олена Ковальчук', str(self.teacher))

        with self.assertRaises(ValidationError):
            services.create_teacher('Іван', 'Франко', subject_id=9999)

    def test_student_creation_and_fk_validation(self):
        self.assertEqual(Student.objects.count(), 1)
        self.assertEqual(self.student.school_class, self.school_class)
        self.assertIn('Тарас Шевченко', str(self.student))

        with self.assertRaises(ValidationError):
            services.create_student('Леся', 'Українка', school_class_id=9999)

    def test_schedule_creation_and_fk_validation(self):
        lesson = services.create_schedule(
            day_of_week='Понеділок',
            start_time='08:30',
            subject_id=self.subject.id,
            school_class_id=self.school_class.id,
            teacher_id=self.teacher.id,
        )
        self.assertEqual(Schedule.objects.count(), 1)
        self.assertEqual(lesson.day_of_week, 'Понеділок')
        self.assertEqual(lesson.start_time, datetime.time(8, 30))
        self.assertIn('08:30', str(lesson))

        with self.assertRaises(ValidationError):
            services.create_schedule('Вівторок', '09:25', 9999, self.school_class.id, self.teacher.id)
        with self.assertRaises(ValidationError):
            services.create_schedule('Вівторок', '09:25', self.subject.id, 9999, self.teacher.id)
        with self.assertRaises(ValidationError):
            services.create_schedule('Вівторок', '09:25', self.subject.id, self.school_class.id, 9999)
        with self.assertRaises(ValidationError):
            services.create_schedule('НевідомийДень', '09:25', self.subject.id, self.school_class.id, self.teacher.id)
        with self.assertRaises(ValidationError):
            services.create_schedule('Середа', '25:99', self.subject.id, self.school_class.id, self.teacher.id)
        with self.assertRaises(ValidationError):
            services.create_schedule('Понеділок', '08:30', self.subject.id, self.school_class.id, self.teacher.id)

    def test_grade_creation_and_fk_validation(self):
        grade = services.create_grade(
            student_id=self.student.id,
            subject_id=self.subject.id,
            value=11,
            grade_date='2026-09-15',
        )
        self.assertEqual(Grade.objects.count(), 1)
        self.assertEqual(grade.value, 11)
        self.assertEqual(grade.date, datetime.date(2026, 9, 15))
        self.assertIn('11', str(grade))

        with self.assertRaises(ValidationError):
            services.create_grade(9999, self.subject.id, 10, '2026-09-15')
        with self.assertRaises(ValidationError):
            services.create_grade(self.student.id, 9999, 10, '2026-09-15')
        with self.assertRaises(ValidationError):
            services.create_grade(self.student.id, self.subject.id, 15, '2026-09-15')
        with self.assertRaises(ValidationError):
            services.create_grade(self.student.id, self.subject.id, 10, '15-09-2026')


class CliSmokeTests(TestCase):
    def test_cli_handles_invalid_inputs_and_creates_records(self):
        user_inputs = [
            '1', '2', 'Інформатика', 'Програмування Python',
            '2', 'Інформатика', 'Дублікат',
            '4', 'abc',
            '4', '999',
            '0',
            '0',
        ]
        with patch('builtins.input', side_effect=user_inputs), patch('sys.stdout', new_callable=StringIO) as out:
            run_cli()

        output = out.getvalue()
        self.assertEqual(Subject.objects.count(), 1)
        self.assertIn('Додано предмет', output)
        self.assertIn('Помилка:', output)
        self.assertIn('До побачення!', output)
