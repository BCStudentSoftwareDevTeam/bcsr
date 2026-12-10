from datetime import datetime
from hmac import compare_digest
from pathlib import Path

from flask import abort, redirect, render_template, request, session, url_for
from peewee import DatabaseError

from app.allImports import app, cfg, log
from app.logic import databaseInterface
from app.logic.getAuthUser import AuthorizedUser
from app.logic.getUploads import GetUploads
from app.models import Courses, UsersCourses, mainDB


@app.route('/uploads/<int:CID>', methods=['POST'])
def uploads(CID):
    user = AuthorizedUser().get_user()
    token_user, token = session.get('syllabus_upload', (None, ''))
    submitted_token = request.form.get('uploadToken', '')
    if token_user != user.username or not compare_digest(token.encode(), submitted_token.encode()):
        abort(403)

    files = list(request.files.items(multi=True))
    if len(files) != 1 or files[0][0] != 'file':
        abort(400)
    file = files[0][1]
    if Path(file.filename).suffix.lower() not in {'.doc', '.docx', '.pdf', '.txt', '.zip'}:
        abort(400)
    if file.stream.seek(0, 2) > 24 * 1024 * 1024:
        abort(413)
    file.stream.seek(0)

    try:
        # Serialize submissions for this course while saving the file and metadata.
        with mainDB.atomic():
            course = Courses.select().where(Courses.CID == CID).for_update().get_or_none()
            if course is None:
                abort(404)
            if not (user.isAdmin or user.PID_id == course.PID_id or
                    (user.DID_id is not None and user.DID_id == course.PID.DID_id) or
                    UsersCourses.select().where(
                        UsersCourses.username == user.username, UsersCourses.CID == CID).exists()):
                abort(403)
            if course.filePath is not None:
                abort(409)

            upload = GetUploads(file)
            filename = upload.create_filename(course, databaseInterface.get_course_instructors(CID))
            course.filePath = upload.get_course_path(course) + filename
            destination = Path(upload.get_upload_path()) / course.filePath.lstrip('/')
            destination.parent.mkdir(parents=True, exist_ok=True)
            course.lastModified = f'Uploaded By {user.username} On {datetime.now():%Y-%m-%d %H:%M}'
            try:
                file.save(destination)
                course.save(only=[Courses.filePath, Courses.lastModified])
            except (OSError, DatabaseError):
                destination.unlink(missing_ok=True)
                raise
    except (OSError, DatabaseError):
        app.logger.exception('Could not save syllabus for course %s', CID)
        return render_template('error.html', cfg=cfg,
                               message='An error occurred during the upload process.'), 500

    try:
        log.writer('INFO', f'/uploads/{CID}', f'Uploads: {filename} has been {course.lastModified}')
    except OSError:
        app.logger.exception('Could not log syllabus upload for course %s', CID)
    return redirect(url_for('courses', term=course.SEID_id), code=303)
