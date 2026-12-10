from app.allImports import *
#IMPORT LOGIC FILES
from app.logic import databaseInterface
from app.logic.getAuthUser import AuthorizedUser
from app.logic.getCourses import GetCourses
from app.logic.switch import switch
from app.logic.getAll import GetAll

from app.models import Courses, Semesters, UsersCourses, Users
from flask import request, render_template, session
from secrets import token_hex

@app.route("/courses", methods = ["GET"]) #SET A DEFAULT APP ROUTE
@app.route("/courses/<term>", methods = ["GET"]) #SET A DEFAULT APP ROUTE
def courses(term = 0):


  if term == 0:
    # Gets the highest term id (201711, 201712, etc)
    currentSEID = databaseInterface.grab_current_semester()
  else:
    # Uses the term passed in via URL
    currentSEID = term
  current_term = Semesters.get(Semesters.SEID == currentSEID)
  #instantiate GetAll object
  getAll = GetAll()

  #Grab user information
  auth       = AuthorizedUser()
  user       = auth.get_user()
  user_level = auth.user_level()
  upload_token = session.get('syllabus_upload')
  if not upload_token or upload_token[0] != user.username:
    session['syllabus_upload'] = [user.username, token_hex(32)]
  #CREATE TWO DEFAULT DICTIONARIES


  getCourses            = GetCourses(auth)

  # we need to get the dictionaries that populate the tables
  two_dictionaries      = getAll.create_dictionaries(currentSEID)
  divisions_to_programs = two_dictionaries[0]
  programs_to_courses   = two_dictionaries[1]
  # MY COURSES SELECT QUERY
  my_courses                  = getCourses.check_for_my_courses(currentSEID)
  # RENDER CORRECT PAGE BASED ON ACCESS LEVEL
  for case in switch(user_level):
    if case('admin'):
      return render_template('courses/admin.html',
                              cfg                   = cfg,
                              my_courses            = my_courses,
                              isAdmin               = auth.isAdmin,
                              divisions_to_programs = divisions_to_programs,
                              programs_to_courses   = programs_to_courses,
                              current_term          = current_term
                             )
      break;
    if case('division'):
      division_key            = user.DID
      # print division_key
      return render_template('courses/division.html',
                              cfg                   = cfg,
                              my_courses            = my_courses,
                              division_key          = division_key,
                              divisions_to_programs = divisions_to_programs,
                              programs_to_courses   = programs_to_courses,
                              current_term          = current_term
                             )
      break;
    if case('program'):
      program_key             = user.PID.name
      return render_template('courses/program.html',
                              cfg                   = cfg,
                              my_courses            = my_courses,
                              program_key           = program_key,
                              programs_to_courses   = programs_to_courses,
                              current_term          = current_term
                             )
      break;

    if case('faculty'):
      return render_template('courses/faculty.html',
                              cfg                   = cfg,
                              my_courses            = my_courses,
                              current_term          = current_term
                             )
      break;
    if case():
      # TODO: return ERROR
      abort(404)
      render_template('error.html')

@app.route("/course-search", methods=["GET"])
def course_search():


  auth = AuthorizedUser()

  prefix  = request.args.get("prefix", "").strip()
  number  = request.args.get("number", "").strip()
  name    = request.args.get("name", "").strip()
  results = None
  if not prefix and not number and not name:
      flash("Please enter a course prefix and number (e.g. CSC 226), or a course name.", "info")
  elif not name and not prefix:
      flash("Please enter a course prefix (e.g. CSC).", "danger")
  elif not name and not number:
      flash("Please enter a course number (e.g. 226).", "danger")
  else:
      query = (UsersCourses
               .select(UsersCourses, Courses, Semesters, Users)
               .join(Courses)
               .join(Semesters)
               .switch(UsersCourses)
               .join(Users)
               .order_by(Semesters.SEID.desc()))
      if prefix:
          query = query.where(Courses.prefix == prefix)
      if number:
          query = query.where(Courses.number == number)
      if name:
          escaped = name.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
          query = query.where(Courses.name ** ("%" + escaped + "%"))
      results = list(query)
      if not results:
                if name and not prefix and not number:
                    flash("No courses found. Older courses may not have a name on record, try searching by prefix and number.")
                else:
                    flash("No courses found for that search. Please try a different prefix, number, or name.", "danger")
  return render_template("search.html", results=results, cfg=cfg, isAdmin=auth.isAdmin)
 
