# SSMS – School Sports Management System

## 1. Project Overview
SSMS is a web-based system for managing students, sports teams and school matches. It helps an administrator organise sports activities in one place.

## 2. Main Features
- Admin signup and login.
- Add, view, search, update and delete students.
- Assign students to sports teams.
- Choose sports for students.
- Add, view, search and manage matches.
- Validate user input.

## 3. Teams and Sports

**Teams**
- MUHABURA – Green
- AKAGERA – Blue
- UBUTWARI – Red
- NDABAGA – Yellow

**Sports**
- Football
- Basketball
- Tennis
- Swimming

## 4. Technologies Used
- Python
- FastAPI
- HTML, CSS and JavaScript
- Postman
- Visual Studio Code

## 5. How to Run the Project

Install the required packages:

```bash
pip install -r requirements.txt
```

Start the server:

```bash
python -m uvicorn main:app --reload
```

Open the system in a browser:

```text
http://127.0.0.1:8000
```

To view and test the API, open:

```text
http://127.0.0.1:8000/docs
```

## 6. API Testing
The API was tested using Postman. The collection contains requests for testing the system's main features.

**Postman collection:** `SSMS - School Sports Management System API.postman_collection.json`

## 7. Data Storage
The system currently stores data using Python lists and dictionaries. Data is temporary and resets when the server restarts.

## 8. Conclusion
SSMS provides a simple way to manage students, teams, sports and matches through a web application.