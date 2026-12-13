import datetime
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from schedule.models import Grade, Schedule, SchoolClass, Student, Subject, Teacher

VALID_DAYS = [day for day, _ in Schedule.DAYS_OF_WEEK]


def list_subjects():
    return list(Subject.objects.all())


def create_subject(name: str, description: str = '') -> Subject:
    clean_name = name.strip()
    clean_description = description.strip()
    if not clean_name:
        raise ValidationError('Назва предмета не може бути порожньою.')
    folded = clean_name.casefold()
    if any(item.name.casefold() == folded for item in Subject.objects.only('name')):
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
        folded = clean_name.casefold()
        if any(
            item.name.casefold() == folded
            for item in Subject.objects.exclude(pk=subject_id).only('name')
        ):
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
    folded = clean_name.casefold()
    if any(item.name.casefold() == folded for item in SchoolClass.objects.only('name')):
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
        folded = clean_name.casefold()
        if any(
            item.name.casefold() == folded
            for item in SchoolClass.objects.exclude(pk=class_id).only('name')
        ):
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


def normalize_day_of_week(raw_day: str) -> str:
    cleaned = raw_day.strip()
    if cleaned.isdigit():
        idx = int(cleaned)
        if 1 <= idx <= len(VALID_DAYS):
            return VALID_DAYS[idx - 1]
    for valid_day in VALID_DAYS:
        if valid_day.lower() == cleaned.lower():
            return valid_day
    raise ValidationError(
        f"Некоректний день тижня. Оберіть один із: {', '.join(VALID_DAYS)}."
    )


def parse_start_time(raw_time: str | datetime.time) -> datetime.time:
    if isinstance(raw_time, datetime.time):
        return raw_time
    cleaned = str(raw_time).strip()
    for fmt in ('%H:%M', '%H:%M:%S'):
        try:
            return datetime.datetime.strptime(cleaned, fmt).time()
        except ValueError:
            continue
    raise ValidationError('Некоректний формат часу. Використовуйте ГГ:ХХ (наприклад, 08:30).')


def parse_grade_date(raw_date: str | datetime.date | None) -> datetime.date:
    if raw_date is None:
        return datetime.date.today()
    if isinstance(raw_date, datetime.date) and not isinstance(raw_date, datetime.datetime):
        return raw_date
    cleaned = str(raw_date).strip()
    if not cleaned:
        return datetime.date.today()
    try:
        return datetime.date.fromisoformat(cleaned)
    except ValueError as exc:
        raise ValidationError(
            'Некоректний формат дати. Використовуйте РРРР-ММ-ДД (наприклад, 2026-09-01).'
        ) from exc


def list_schedules():
    return list(
        Schedule.objects.select_related('subject', 'school_class', 'teacher').all()
    )


def create_schedule(
    day_of_week: str,
    start_time: str | datetime.time,
    subject_id: int,
    school_class_id: int,
    teacher_id: int,
) -> Schedule:
    canonical_day = normalize_day_of_week(day_of_week)
    parsed_time = parse_start_time(start_time)

    subject = Subject.objects.filter(pk=subject_id).first()
    if not subject:
        raise ValidationError(f'Предмет з ID {subject_id} не знайдено в базі даних.')

    school_class = SchoolClass.objects.filter(pk=school_class_id).first()
    if not school_class:
        raise ValidationError(f'Клас з ID {school_class_id} не знайдено в базі даних.')

    teacher = Teacher.objects.filter(pk=teacher_id).first()
    if not teacher:
        raise ValidationError(f'Вчителя з ID {teacher_id} не знайдено в базі даних.')

    if Schedule.objects.filter(
        day_of_week=canonical_day,
        start_time=parsed_time,
        school_class=school_class,
    ).exists():
        raise ValidationError(
            f'У класу "{school_class.name}" вже є заняття у {canonical_day} о {parsed_time:%H:%M}.'
        )

    if Schedule.objects.filter(
        day_of_week=canonical_day,
        start_time=parsed_time,
        teacher=teacher,
    ).exists():
        raise ValidationError(
            f'Вчитель {teacher.first_name} {teacher.last_name} вже має заняття у {canonical_day} о {parsed_time:%H:%M}.'
        )

    return Schedule.objects.create(
        day_of_week=canonical_day,
        start_time=parsed_time,
        subject=subject,
        school_class=school_class,
        teacher=teacher,
    )


def list_grades():
    return list(
        Grade.objects.select_related('student', 'student__school_class', 'subject').all()
    )


def create_grade(
    student_id: int,
    subject_id: int,
    value: int,
    grade_date: str | datetime.date | None = None,
) -> Grade:
    student = Student.objects.filter(pk=student_id).first()
    if not student:
        raise ValidationError(f'Учня з ID {student_id} не знайдено в базі даних.')

    subject = Subject.objects.filter(pk=subject_id).first()
    if not subject:
        raise ValidationError(f'Предмет з ID {subject_id} не знайдено в базі даних.')

    if isinstance(value, bool) or not isinstance(value, int) or not (1 <= value <= 12):
        raise ValidationError('Оцінка має бути цілим числом від 1 до 12.')

    parsed_date = parse_grade_date(grade_date)

    return Grade.objects.create(
        student=student,
        subject=subject,
        value=value,
        date=parsed_date,
    )
