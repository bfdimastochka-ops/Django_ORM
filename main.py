import os
import sys
from django.core.management import execute_from_command_line


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'school_system.settings')
    execute_from_command_line([sys.argv[0], 'cli'])


if __name__ == '__main__':
    main()
