from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from database import check_password, create_database, find_user

# Create the database and the sample "admin" user when the app starts
create_database()

app = FastAPI()

# Serve the CSS and JavaScript files from the "static" folder
# Example: /static/style.css -> static/style.css
app.mount("/static", StaticFiles(directory="static"), name="static")


# The chatbot page
@app.get("/")
def chat_page():
    return FileResponse("static/index.html")


# The login page
@app.get("/login")
def login_page():
    return FileResponse("static/login.html")


# The data the login form sends to the server
class LoginData(BaseModel):
    username: str
    password: str


# Check the username and password sent by the login form
@app.post("/login")
def login(data: LoginData):
    user = find_user(data.username)

    if user is None or not check_password(data.password, user.password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    return {"message": "Logged in"}
