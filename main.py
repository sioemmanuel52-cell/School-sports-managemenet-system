from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse

app = FastAPI(title="SSMS - School Sports Management System")

# =====================================
# DATA STORAGE
# =====================================

admins = []
students = []
matches = []

teams = ["MUHABURA", "AKAGERA", "UBUTWARI", "NDABAGA"]
sports = ["Football", "Basketball", "Tennis", "Swimming"]

next_admin_id = 1
next_student_id = 1
next_match_id = 1

STUDENT_FIELDS = ["name", "age", "team", "sport"]
MATCH_FIELDS = ["team", "sport", "opponent", "location", "date", "time"]


# =====================================
# WEBSITE FILES
# Keep Index.html and background.png
# in the same folder as main.py.
# =====================================

@app.get("/", response_class=HTMLResponse)
def home():
    try:
        file = open("Index.html", "r", encoding="utf-8")
        page = file.read()
        file.close()
        return page
    except FileNotFoundError:
        return HTMLResponse(
            content="Index.html was not found beside main.py.",
            status_code=404
        )


@app.get("/background.png")
def get_background():
    try:
        return FileResponse("background.png", media_type="image/png")
    except Exception:
        return {"message": "background.png was not found beside main.py"}


# =====================================
# VALIDATION FUNCTIONS
# =====================================

def valid_text(value):
    return isinstance(value, str) and value.strip() != ""


def valid_password(value):
    return valid_text(value) and len(value) >= 6


def valid_age(value):
    return isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 100


def valid_team(value):
    return valid_text(value) and value.strip().upper() in teams


def valid_sport(value):
    return valid_text(value) and value.strip().title() in sports


def valid_date(value):
    if not valid_text(value):
        return False

    parts = value.split("-")

    if len(parts) != 3:
        return False

    year, month, day = parts

    if len(year) != 4 or len(month) != 2 or len(day) != 2:
        return False

    if not year.isdigit() or not month.isdigit() or not day.isdigit():
        return False

    year = int(year)
    month = int(month)
    day = int(day)

    if year < 2000 or month < 1 or month > 12:
        return False

    days_in_month = [31, 29 if year % 4 == 0 else 28, 31, 30, 31, 30,
                     31, 31, 30, 31, 30, 31]

    if day < 1 or day > days_in_month[month - 1]:
        return False

    return len(year.__str__()) == 4 and len(month.__str__()) <= 2 and len(day.__str__()) <= 2


def valid_time(value):
    if not valid_text(value):
        return False

    parts = value.split(":")

    if len(parts) != 2:
        return False

    hour, minute = parts

    if not hour.isdigit() or not minute.isdigit():
        return False

    hour = int(hour)
    minute = int(minute)

    return 0 <= hour <= 23 and 0 <= minute <= 59


def clean(field, value):
    if field == "team":
        return value.strip().upper()

    if field == "sport":
        return value.strip().title()

    if isinstance(value, str):
        return value.strip()

    return value


def check_student_field(field, value):
    if field == "name":
        if not valid_text(value):
            return "Student name is required"
        if len(value.strip()) < 2:
            return "Student name must contain at least 2 characters"

    elif field == "age":
        if not valid_age(value):
            return "Age must be a whole number between 1 and 100"

    elif field == "team":
        if not valid_team(value):
            return "Choose MUHABURA, AKAGERA, UBUTWARI or NDABAGA"

    elif field == "sport":
        if not valid_sport(value):
            return "Choose Football, Basketball, Tennis or Swimming"

    return None


def check_match_field(field, value):
    if field == "team":
        if not valid_team(value):
            return "Choose MUHABURA, AKAGERA, UBUTWARI or NDABAGA"

    elif field == "sport":
        if not valid_sport(value):
            return "Choose Football, Basketball, Tennis or Swimming"

    elif field == "opponent":
        if not valid_text(value):
            return "Opponent name is required"

    elif field == "location":
        if not valid_text(value):
            return "Match location is required"

    elif field == "date":
        if not valid_date(value):
            return "Invalid date. Use YYYY-MM-DD"

    elif field == "time":
        if not valid_time(value):
            return "Invalid time. Use HH:MM"

    return None


def check_all_fields(data, fields, checker):
    if not isinstance(data, dict):
        return "Request data must be a dictionary"

    for field in fields:
        if field not in data:
            return field.replace("_", " ").title() + " is required"

        error = checker(field, data[field])

        if error:
            return error

    return None


def check_partial_fields(data, fields, checker):
    if not isinstance(data, dict) or len(data) == 0:
        return "Enter at least one field to update"

    for field in data:
        if field not in fields:
            return "Unknown field: " + str(field)

        error = checker(field, data[field])

        if error:
            return error

    return None


# =====================================
# FIND AND VERIFICATION FUNCTIONS
# =====================================

def find_admin(name):
    for admin in admins:
        if admin["name"].lower() == name.strip().lower():
            return admin
    return None


def find_student(student_id):
    for student in students:
        if student["id"] == student_id:
            return student
    return None


def find_match(match_id):
    for match in matches:
        if match["id"] == match_id:
            return match
    return None


def student_name_taken(name, ignore_id=None):
    for student in students:
        if student["id"] != ignore_id:
            if student["name"].lower() == name.strip().lower():
                return True
    return False


def match_exists(candidate, ignore_id=None):
    for match in matches:
        if match["id"] != ignore_id:
            if (match["team"] == candidate["team"]
                    and match["sport"] == candidate["sport"]
                    and match["date"] == candidate["date"]
                    and match["time"] == candidate["time"]):
                return True
    return False


# =====================================
# ACCOUNT REGISTRATION
# =====================================

@app.post("/signup")
def signup(data: dict):
    global next_admin_id

    name = data.get("name")
    password = data.get("password")
    secret_word = data.get("secret_word")

    if not valid_text(name):
        return {"message": "Username is required"}

    if not valid_password(password):
        return {"message": "Password must contain at least 6 characters"}

    if not valid_text(secret_word):
        return {"message": "Secret word is required"}

    if len(name.strip()) < 3:
        return {"message": "Username must contain at least 3 characters"}

    if len(secret_word.strip()) < 3:
        return {"message": "Secret word must contain at least 3 characters"}

    if find_admin(name) is not None:
        return {"message": "Username already exists"}

    admins.append({
        "id": next_admin_id,
        "name": name.strip(),
        "password": password,
        "secret_word": secret_word.strip()
    })

    next_admin_id += 1

    return {"message": "Admin account created successfully"}


# =====================================
# ACCOUNT LOGIN
# =====================================

@app.post("/login")
def login(data: dict):
    name = data.get("name")
    password = data.get("password")

    if not valid_text(name):
        return {"message": "Username is required"}

    if not valid_text(password):
        return {"message": "Password is required"}

    admin = find_admin(name)

    if admin is None:
        return {"message": "Username not found"}

    if admin["password"] != password:
        return {"message": "Incorrect password"}

    return {
        "message": "Login successful",
        "username": admin["name"]
    }


# =====================================
# FORGOT PASSWORD
# =====================================

@app.post("/forgot_password")
def forgot_password(data: dict):
    name = data.get("name")
    secret_word = data.get("secret_word")

    if not valid_text(name) or not valid_text(secret_word):
        return {"message": "Username and secret word are required"}

    admin = find_admin(name)

    if admin is None:
        return {"message": "Username not found"}

    if admin["secret_word"].lower() != secret_word.strip().lower():
        return {"message": "Incorrect secret word"}

    return {"message": "Secret word correct. You can now reset your password"}


# =====================================
# RESET PASSWORD
# =====================================

@app.put("/reset_password")
def reset_password(data: dict):
    name = data.get("name")
    secret_word = data.get("secret_word")
    new_password = data.get("new_password")

    if not valid_text(name) or not valid_text(secret_word):
        return {"message": "Username and secret word are required"}

    if not valid_password(new_password):
        return {"message": "New password must contain at least 6 characters"}

    admin = find_admin(name)

    if admin is None:
        return {"message": "Username not found"}

    if admin["secret_word"].lower() != secret_word.strip().lower():
        return {"message": "Incorrect secret word"}

    if admin["password"] == new_password:
        return {"message": "New password must be different from the old password"}

    admin["password"] = new_password

    return {"message": "Password reset successfully"}


# =====================================
# ADD STUDENT - POST
# =====================================

@app.post("/add_student")
def add_student(data: dict):
    global next_student_id

    error = check_all_fields(data, STUDENT_FIELDS, check_student_field)
    if error:
        return {"message": error}

    if student_name_taken(data["name"]):
        return {"message": "Student already exists"}

    student = {"id": next_student_id}

    for field in STUDENT_FIELDS:
        student[field] = clean(field, data[field])

    students.append(student)
    next_student_id += 1

    return {"message": "Student added successfully", "student": student}


# =====================================
# GET ALL STUDENTS - GET
# =====================================

@app.get("/all_students")
def all_students():
    return {"total": len(students), "students": students}


# =====================================
# GET ONE STUDENT - GET
# =====================================

@app.get("/student")
def get_student(student_id: int):
    student = find_student(student_id)

    if student is None:
        return {"message": "Student not found"}

    return student


# =====================================
# SEARCH STUDENTS - GET
# =====================================

@app.get("/search_students")
def search_students(name: str = "", team: str = "", sport: str = ""):
    results = []

    for student in students:
        if name.strip().lower() not in student["name"].lower():
            continue

        if team and student["team"] != team.strip().upper():
            continue

        if sport and student["sport"].lower() != sport.strip().lower():
            continue

        results.append(student)

    return {"total": len(results), "students": results}


# =====================================
# UPDATE FULL STUDENT - PUT
# =====================================

@app.put("/update_student")
def update_student(student_id: int, data: dict):
    student = find_student(student_id)

    if student is None:
        return {"message": "Student not found"}

    error = check_all_fields(data, STUDENT_FIELDS, check_student_field)
    if error:
        return {"message": error}

    if student_name_taken(data["name"], ignore_id=student_id):
        return {"message": "Student name already exists"}

    for field in STUDENT_FIELDS:
        student[field] = clean(field, data[field])

    return {"message": "Student updated successfully", "student": student}


# =====================================
# UPDATE PART OF STUDENT - PATCH
# =====================================

@app.patch("/edit_student")
def edit_student(student_id: int, data: dict):
    student = find_student(student_id)

    if student is None:
        return {"message": "Student not found"}

    error = check_partial_fields(data, STUDENT_FIELDS, check_student_field)
    if error:
        return {"message": error}

    if "name" in data and student_name_taken(data["name"], ignore_id=student_id):
        return {"message": "Student name already exists"}

    changes = {}

    for field in data:
        changes[field] = clean(field, data[field])

    student.update(changes)

    return {"message": "Student information updated successfully", "student": student}


# =====================================
# DELETE STUDENT - DELETE
# =====================================

@app.delete("/delete_student")
def delete_student(student_id: int):
    student = find_student(student_id)

    if student is None:
        return {"message": "Student not found"}

    students.remove(student)

    return {"message": "Student deleted successfully"}


# =====================================
# ADD MATCH - POST
# =====================================

@app.post("/add_match")
def add_match(data: dict):
    global next_match_id

    error = check_all_fields(data, MATCH_FIELDS, check_match_field)
    if error:
        return {"message": error}

    match = {"id": next_match_id}

    for field in MATCH_FIELDS:
        match[field] = clean(field, data[field])

    if match_exists(match):
        return {"message": "This team already has a match of this sport at that date and time"}

    matches.append(match)
    next_match_id += 1

    return {"message": "Match scheduled successfully", "match": match}


# =====================================
# GET ALL MATCHES - GET
# =====================================

@app.get("/all_matches")
def all_matches():
    return {"total": len(matches), "matches": matches}


# =====================================
# GET ONE MATCH - GET
# =====================================

@app.get("/match")
def get_match(match_id: int):
    match = find_match(match_id)

    if match is None:
        return {"message": "Match not found"}

    return match


# =====================================
# SEARCH MATCHES - GET
# =====================================

@app.get("/search_matches")
def search_matches(team: str = "", sport: str = ""):
    results = []

    for match in matches:
        if team and match["team"] != team.strip().upper():
            continue

        if sport and match["sport"].lower() != sport.strip().lower():
            continue

        results.append(match)

    return {"total": len(results), "matches": results}


# =====================================
# UPDATE FULL MATCH - PUT
# =====================================

@app.put("/update_match")
def update_match(match_id: int, data: dict):
    match = find_match(match_id)

    if match is None:
        return {"message": "Match not found"}

    error = check_all_fields(data, MATCH_FIELDS, check_match_field)
    if error:
        return {"message": error}

    updated = {"id": match_id}

    for field in MATCH_FIELDS:
        updated[field] = clean(field, data[field])

    if match_exists(updated, ignore_id=match_id):
        return {"message": "This team already has a match of this sport at that date and time"}

    match.update(updated)

    return {"message": "Match updated successfully", "match": match}


# =====================================
# UPDATE PART OF MATCH - PATCH
# =====================================

@app.patch("/edit_match")
def edit_match(match_id: int, data: dict):
    match = find_match(match_id)

    if match is None:
        return {"message": "Match not found"}

    error = check_partial_fields(data, MATCH_FIELDS, check_match_field)
    if error:
        return {"message": error}

    updated = dict(match)

    for field in data:
        updated[field] = clean(field, data[field])

    if match_exists(updated, ignore_id=match_id):
        return {"message": "This team already has a match of this sport at that date and time"}

    match.update(updated)

    return {"message": "Match information updated successfully", "match": match}


# =====================================
# DELETE MATCH - DELETE
# =====================================

@app.delete("/delete_match")
def delete_match(match_id: int):
    match = find_match(match_id)

    if match is None:
        return {"message": "Match not found"}

    matches.remove(match)

    return {"message": "Match deleted successfully"}


# =====================================
# TEAM INFORMATION - GET
# =====================================

@app.get("/all_teams")
def all_teams():
    information = []

    for team in teams:
        student_count = 0
        match_count = 0

        for student in students:
            if student["team"] == team:
                student_count += 1

        for match in matches:
            if match["team"] == team:
                match_count += 1

        information.append({
            "name": team,
            "total_students": student_count,
            "total_matches": match_count
        })

    return {"total": len(teams), "teams": information}
