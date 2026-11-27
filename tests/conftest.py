import os
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import pytest
import yaml


def pytest_configure(config):
    temporary = TemporaryDirectory(prefix='bcsr-tests-')
    config.add_cleanup(temporary.cleanup)
    environment = pytest.MonkeyPatch()
    config.add_cleanup(environment.undo)

    db = {
        'db_name': f'bcsr_test_{uuid4().hex}',
        'host': os.getenv('BCSR_TEST_MYSQL_HOST', '127.0.0.1'),
        'port': int(os.getenv('BCSR_TEST_MYSQL_PORT', '3306')),
        'username': os.getenv('BCSR_TEST_MYSQL_USER', 'bcsr_test'),
        'password': os.getenv('BCSR_TEST_MYSQL_PASSWORD', ''),
    }
    if socket := os.getenv('BCSR_TEST_MYSQL_SOCKET'):
        db['unix_socket'] = socket

    path = Path(temporary.name) / 'secret.yaml'
    path.write_text(yaml.safe_dump({'secret_key': 'test-only', 'db': db}))
    environment.setenv('BCSR_SECRET_CONFIG', str(path))
    config._bcsr_database = db['db_name']


@pytest.fixture
def demo_data(pytestconfig):
    from pymysql import connect

    from app.models import Courses, Deadline, Divisions, Programs, Semesters, Users, UsersCourses, mainDB
    from database.demodata import seed_demo_data

    name = pytestconfig._bcsr_database
    if mainDB.database != name:
        pytest.fail('The application is not using the generated test database.')

    models = [Semesters, Divisions, Programs, Users, Courses, UsersCourses, Deadline]
    with connect(**mainDB.connect_params, autocommit=True, connect_timeout=5) as connection:
        with connection.cursor() as cursor:
            cursor.execute(f'CREATE DATABASE `{name}`')
            try:
                with mainDB.connection_context():
                    mainDB.create_tables(models)
                    seed_demo_data()
                    yield mainDB
            finally:
                cursor.execute(f'DROP DATABASE `{name}`')
