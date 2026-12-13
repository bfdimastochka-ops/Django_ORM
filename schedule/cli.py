from django.core.exceptions import ValidationError
from schedule import services


def format_error(exc: ValidationError) -> str:
    return '; '.join(exc.messages)


def prompt_int(prompt_text: str, allow_empty: bool = False) -> int | None:
    raw = input(prompt_text).strip()
    if allow_empty and not raw:
        return None
    try:
        return int(raw)
    except ValueError as exc:
        raise ValidationError('Потрібно ввести ціле число.') from exc


def print_records(items, empty_message: str) -> bool:
    if not items:
        print(f'\n{empty_message}')
        return False
    print()
    for idx, item in enumerate(items, start=1):
        print(f'{idx}. [ID: {item.id}] {item}')
    return True


def handle_subjects_menu() -> None:
    while True:
        print('\n--- Керування предметами ---')
        print('1. Переглянути список предметів')
        print('2. Додати предмет')
        print('3. Редагувати предмет')
        print('4. Видалити предмет')
        print('0. Назад')
        choice = input('Ваш вибір: ').strip()

        try:
            if choice == '1':
                print_records(services.list_subjects(), 'Список предметів порожній.')
            elif choice == '2':
                name = input('Назва предмета: ')
                description = input('Опис предмета: ')
                subject = services.create_subject(name, description)
                print(f'Додано предмет: [ID: {subject.id}] {subject}')
            elif choice == '3':
                if not print_records(services.list_subjects(), 'Немає предметів для редагування.'):
                    continue
                subject_id = prompt_int('Введіть ID предмета для редагування: ')
                new_name = input('Нова назва (Enter, щоб залишити без змін): ')
                new_desc = input('Новий опис (Enter, щоб залишити без змін): ')
                subject = services.update_subject(
                    subject_id,
                    name=new_name if new_name.strip() else None,
                    description=new_desc if new_desc != '' else None,
                )
                print(f'Оновлено предмет: [ID: {subject.id}] {subject}')
            elif choice == '4':
                if not print_records(services.list_subjects(), 'Немає предметів для видалення.'):
                    continue
                subject_id = prompt_int('Введіть ID предмета для видалення: ')
                services.delete_subject(subject_id)
                print('Предмет успішно видалено.')
            elif choice == '0':
                return
            else:
                print('Невідома команда. Спробуйте ще раз.')
        except ValidationError as exc:
            print(f'Помилка: {format_error(exc)}')


def handle_teachers_menu() -> None:
    while True:
        print('\n--- Керування вчителями ---')
        print('1. Переглянути список вчителів')
        print('2. Додати вчителя')
        print('0. Назад')
        choice = input('Ваш вибір: ').strip()

        try:
            if choice == '1':
                print_records(services.list_teachers(), 'Список вчителів порожній.')
            elif choice == '2':
                subjects = services.list_subjects()
                if not print_records(subjects, 'Спочатку додайте хоча б один предмет.'):
                    continue
                subject_id = prompt_int('Введіть ID предмета зі списку вище: ')
                first_name = input("Ім'я вчителя: ")
                last_name = input('Прізвище вчителя: ')
                teacher = services.create_teacher(first_name, last_name, subject_id)
                print(f'Додано вчителя: [ID: {teacher.id}] {teacher}')
            elif choice == '0':
                return
            else:
                print('Невідома команда. Спробуйте ще раз.')
        except ValidationError as exc:
            print(f'Помилка: {format_error(exc)}')


def handle_classes_menu() -> None:
    while True:
        print('\n--- Керування класами ---')
        print('1. Переглянути список класів')
        print('2. Додати клас')
        print('3. Редагувати клас')
        print('4. Видалити клас')
        print('0. Назад')
        choice = input('Ваш вибір: ').strip()

        try:
            if choice == '1':
                print_records(services.list_school_classes(), 'Список класів порожній.')
            elif choice == '2':
                name = input('Назва класу (наприклад, 10-А): ')
                year = prompt_int('Рік навчання: ')
                school_class = services.create_school_class(name, year)
                print(f'Додано клас: [ID: {school_class.id}] {school_class}')
            elif choice == '3':
                if not print_records(services.list_school_classes(), 'Немає класів для редагування.'):
                    continue
                class_id = prompt_int('Введіть ID класу для редагування: ')
                new_name = input('Нова назва (Enter, щоб залишити без змін): ')
                new_year = prompt_int('Новий рік навчання (Enter, щоб залишити без змін): ', allow_empty=True)
                school_class = services.update_school_class(
                    class_id,
                    name=new_name if new_name.strip() else None,
                    year=new_year,
                )
                print(f'Оновлено клас: [ID: {school_class.id}] {school_class}')
            elif choice == '4':
                if not print_records(services.list_school_classes(), 'Немає класів для видалення.'):
                    continue
                class_id = prompt_int('Введіть ID класу для видалення: ')
                services.delete_school_class(class_id)
                print('Клас успішно видалено.')
            elif choice == '0':
                return
            else:
                print('Невідома команда. Спробуйте ще раз.')
        except ValidationError as exc:
            print(f'Помилка: {format_error(exc)}')


def handle_students_menu() -> None:
    while True:
        print('\n--- Керування учнями ---')
        print('1. Переглянути список учнів')
        print('2. Додати учня')
        print('0. Назад')
        choice = input('Ваш вибір: ').strip()

        try:
            if choice == '1':
                print_records(services.list_students(), 'Список учнів порожній.')
            elif choice == '2':
                classes = services.list_school_classes()
                if not print_records(classes, 'Спочатку додайте хоча б один клас.'):
                    continue
                class_id = prompt_int('Введіть ID класу зі списку вище: ')
                first_name = input("Ім'я учня: ")
                last_name = input('Прізвище учня: ')
                student = services.create_student(first_name, last_name, class_id)
                print(f'Додано учня: [ID: {student.id}] {student}')
            elif choice == '0':
                return
            else:
                print('Невідома команда. Спробуйте ще раз.')
        except ValidationError as exc:
            print(f'Помилка: {format_error(exc)}')


def handle_schedule_menu() -> None:
    while True:
        print('\n--- Керування розкладом ---')
        print('1. Переглянути розклад')
        print('2. Додати заняття')
        print('0. Назад')
        choice = input('Ваш вибір: ').strip()

        try:
            if choice == '1':
                print_records(services.list_schedules(), 'Розклад порожній.')
            elif choice == '2':
                subjects = services.list_subjects()
                if not subjects:
                    print('\nСпочатку додайте хоча б один предмет.')
                    continue
                classes = services.list_school_classes()
                if not classes:
                    print('\nСпочатку додайте хоча б один клас.')
                    continue
                teachers = services.list_teachers()
                if not teachers:
                    print('\nСпочатку додайте хоча б одного вчителя.')
                    continue

                print('\nДні тижня:')
                for idx, day in enumerate(services.VALID_DAYS, start=1):
                    print(f'{idx}. {day}')
                day_input = input('Оберіть номер або назву дня тижня: ')
                start_time = input('Година початку (ГГ:ХХ, наприклад 08:30): ')

                print('\nДоступні предмети:')
                print_records(subjects, '')
                subject_id = prompt_int('Введіть ID предмета: ')

                print('\nДоступні класи:')
                print_records(classes, '')
                class_id = prompt_int('Введіть ID класу: ')

                print('\nДоступні вчителі:')
                print_records(teachers, '')
                teacher_id = prompt_int('Введіть ID вчителя: ')

                lesson = services.create_schedule(
                    day_of_week=day_input,
                    start_time=start_time,
                    subject_id=subject_id,
                    school_class_id=class_id,
                    teacher_id=teacher_id,
                )
                print(f'Додано заняття: [ID: {lesson.id}] {lesson}')
            elif choice == '0':
                return
            else:
                print('Невідома команда. Спробуйте ще раз.')
        except ValidationError as exc:
            print(f'Помилка: {format_error(exc)}')


def handle_grades_menu() -> None:
    while True:
        print('\n--- Керування оцінками ---')
        print('1. Переглянути оцінки')
        print('2. Додати оцінку')
        print('0. Назад')
        choice = input('Ваш вибір: ').strip()

        try:
            if choice == '1':
                print_records(services.list_grades(), 'Список оцінок порожній.')
            elif choice == '2':
                students = services.list_students()
                if not students:
                    print('\nСпочатку додайте хоча б одного учня.')
                    continue
                subjects = services.list_subjects()
                if not subjects:
                    print('\nСпочатку додайте хоча б один предмет.')
                    continue

                print('\nДоступні учні:')
                print_records(students, '')
                student_id = prompt_int('Введіть ID учня: ')

                print('\nДоступні предмети:')
                print_records(subjects, '')
                subject_id = prompt_int('Введіть ID предмета: ')

                value = prompt_int('Оцінка (1–12): ')
                grade_date = input('Дата (РРРР-ММ-ДД або Enter для сьогоднішньої): ')

                grade = services.create_grade(
                    student_id=student_id,
                    subject_id=subject_id,
                    value=value,
                    grade_date=grade_date,
                )
                print(f'Додано оцінку: [ID: {grade.id}] {grade}')
            elif choice == '0':
                return
            else:
                print('Невідома команда. Спробуйте ще раз.')
        except ValidationError as exc:
            print(f'Помилка: {format_error(exc)}')


def run_cli() -> None:
    try:
        while True:
            print('\n=== Шкільна система (Django ORM) ===')
            print('1. Предмети')
            print('2. Вчителі')
            print('3. Класи')
            print('4. Учні')
            print('5. Розклад')
            print('6. Оцінки')
            print('0. Вихід')
            choice = input('Оберіть розділ: ').strip()

            if choice == '1':
                handle_subjects_menu()
            elif choice == '2':
                handle_teachers_menu()
            elif choice == '3':
                handle_classes_menu()
            elif choice == '4':
                handle_students_menu()
            elif choice == '5':
                handle_schedule_menu()
            elif choice == '6':
                handle_grades_menu()
            elif choice == '0':
                print('До побачення!')
                break
            else:
                print('Невідома команда. Спробуйте ще раз.')
    except (KeyboardInterrupt, EOFError):
        print('\nЗавершення роботи.')
