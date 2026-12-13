"""Fictional records for an empty demo or test database."""

from datetime import date, timedelta


def seed_demo_data(today=None):
    from app.models import Courses, Deadline, Divisions, Programs, Semesters, Users, UsersCourses, mainDB

    today = today or date(2026, 10, 1)
    semesters = [
        {'SEID': 202512, 'year': 2026, 'term': 'Spring'},
        {'SEID': 202611, 'year': 2026, 'term': 'Fall'},
    ]
    divisions = [{'DID': 1, 'name': 'Science'}, {'DID': 2, 'name': 'Arts'}]
    programs = [
        {'PID': 1, 'name': 'Computer Science', 'DID': 1},
        {'PID': 2, 'name': 'History', 'DID': 2},
    ]
    roles = [
        {'username': 'admin', 'isAdmin': True, 'DID': None, 'PID': None},
        {'username': 'division_chair', 'isAdmin': False, 'DID': 1, 'PID': None},
        {'username': 'program_chair', 'isAdmin': False, 'DID': None, 'PID': 1},
        {'username': 'faculty', 'isAdmin': False, 'DID': None, 'PID': None},
        {'username': 'other_faculty', 'isAdmin': False, 'DID': None, 'PID': None},
    ]
    users = [
        dict(role, firstName=role['username'].replace('_', ' ').title(),
             lastName='Example', email=f"{role['username']}@example.test")
        for role in roles
    ]
    courses = [
        {'CID': 1, 'prefix': 'CSC', 'number': '226', 'section': 'A', 'PID': 1, 'SEID': 202611},
        {'CID': 2, 'prefix': 'CSC', 'number': '226', 'section': 'A', 'PID': 1, 'SEID': 202512},
        {'CID': 3, 'prefix': 'HIS', 'number': '226', 'section': 'A', 'PID': 2, 'SEID': 202611},
    ]
    assignments = [
        {'username': 'faculty', 'CID': 1},
        {'username': 'faculty', 'CID': 2},
        {'username': 'other_faculty', 'CID': 3},
    ]
    deadlines = [
        {'description': 'Past deadline', 'date': today - timedelta(days=1)},
        {'description': 'Upcoming deadline', 'date': today + timedelta(days=7)},
    ]

    with mainDB.atomic():
        for model, rows in (
            (Semesters, semesters), (Divisions, divisions), (Programs, programs),
            (Users, users), (Courses, courses), (UsersCourses, assignments),
            (Deadline, deadlines),
        ):
            model.insert_many(rows).execute()
