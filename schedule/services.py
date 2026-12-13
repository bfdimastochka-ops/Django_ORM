from django.core.exceptions import ValidationError
from django.db import IntegrityError
from schedule.models import SchoolClass, Student, Subject, Teacher


def list_subjects():
    return list(Subject.objects.all())


def create_subject(name: str, description: str = '') -> Subject:
    clean_name = name.strip()
    clean_description = description.strip()
    if not clean_name:
        raise ValidationError('Назва предмета не може бути порожньою.')
    if Subject.objects.filter(name__iexact=clean_name).exists():
        raise ValidationError(f'Предмет "{clean_name}" вже існує.')
    try:
        return Subject.objects.create(name=clean_name, description=clean_description)
    except IntegrityError as exc:
        raise ValidationError(f'Предмет "{clean_name}" вже існує.') from exc


def update_subject(subject_id: int, name: str | None = None, description: str | None = None) -> Subject:
    subject = Subject.objects.filter(pk=subject_id).first()
    if not subject:
        raise ValidationError(f'Предмет з ID {subject_id} не знайдено.')

    if name is not None:
        clean_name = name.strip()
        if not clean_name:
            raise ValidationError('Назва предмета не може бути порожньою.')
        if Subject.objects.filter(name__iexact=clean_name).exclude(pk=subject_id).exists():
            raise ValidationError(f'Предмет "{clean_name}" вже існує.')
        subject.name = clean_name

    if description is not None:
        subject.description = description.strip()

    try:
        subject.save()
    except IntegrityError as exc:
        raise ValidationError(f'Предмет "{subject.name}" вже існує.') from exc
    return subject


def delete_subject(subject_id: int) -> None:
    subject = Subject.objects.filter(pk=subject_id).first()
    if not subject:
        raise ValidationError(f'Предмет з ID {subject_id} не знайдено.')
    subject.delete()


def list_teachers():
    return list(Teacher.objects.select_related('subject').all())


def create_teacher(first_name: str, last_name: str, subject_id: int) -> Teacher:
    clean_first = first_name.strip()
    clean_last = last_name.strip()
    if not clean_first or not clean_last:
        raise ValidationError("Ім'я та прізвище вчителя не можуть бути порожніми.")
    subject = Subject.objects.filter(pk=subject_id).first()
    if not subject:
        raise ValidationError(f'Предмет з ID {subject_id} не знайдено в базі даних.')
    return Teacher.objects.create(
        first_name=clean_first,
        last_name=clean_last,
        subject=subject,
    )


def list_school_classes():
    return list(SchoolClass.objects.all())


def create_school_class(name: str, year: int) -> SchoolClass:
    clean_name = name.strip()
    if not clean_name:
        raise ValidationError('Назва класу не може бути порожньою.')
    if isinstance(year, bool) or not isinstance(year, int) or year <= 0:
        raise ValidationError('Рік навчання має бути додатним цілим числом.')
    if SchoolClass.objects.filter(name__iexact=clean_name).exists():
        raise ValidationError(f'Клас "{clean_name}" вже існує.')
    try:
        return SchoolClass.objects.create(name=clean_name, year=year)
    except IntegrityError as exc:
        raise ValidationError(f'Клас "{clean_name}" вже існує.') from exc


def update_school_class(class_id: int, name: str | None = None, year: int | None = None) -> SchoolClass:
    school_class = SchoolClass.objects.filter(pk=class_id).first()
    if not school_class:
        raise ValidationError(f'Клас з ID {class_id} не знайдено.')

    if name is not None:
        clean_name = name.strip()
        if not clean_name:
            raise ValidationError('Назва класу не може бути порожньою.')
        if SchoolClass.objects.filter(name__iexact=clean_name).exclude(pk=class_id).exists():
            raise ValidationError(f'Клас "{clean_name}" вже існує.')
        school_class.name = clean_name

    if year is not None:
        if isinstance(year, bool) or not isinstance(year, int) or year <= 0:
            raise ValidationError('Рік навчання має бути додатним цілим числом.')
        school_class.year = year

    try:
        school_class.save()
    except IntegrityError as exc:
        raise ValidationError(f'Клас "{school_class.name}" вже існує.') from exc
    return school_class


def delete_school_class(class_id: int) -> None:
    school_class = SchoolClass.objects.filter(pk=class_id).first()
    if not school_class:
        raise ValidationError(f'Клас з ID {class_id} не знайдено.')
    school_class.delete()


def list_students():
    return list(Student.objects.select_related('school_class').all())


def create_student(first_name: str, last_name: str, school_class_id: int) -> Student:
    clean_first = first_name.strip()
    clean_last = last_name.strip()
    if not clean_first or not clean_last:
        raise ValidationError("Ім'я та прізвище учня не можуть бути порожніми.")
    school_class = SchoolClass.objects.filter(pk=school_class_id).first()
    if not school_class:
        raise ValidationError(f'Клас з ID {school_class_id} не знайдено в базі даних.')
    return Student.objects.create(
        first_name=clean_first,
        last_name=clean_last,
        school_class=school_class,
    )
