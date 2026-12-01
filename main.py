import os
import secrets

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware

from database import check_password, create_database, find_user

# Create the database and the sample "admin" user when the app starts
create_database()

app = FastAPI()

# The secret key signs the session cookie. Keep it private: never commit it to git.
# If SECRET_KEY isn't set, a random one is made on each start (everyone gets logged out).
SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

# Adds request.session, which is stored in a signed cookie.
# If someone edits or invents the cookie, the signature won't match and it is ignored.
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)

# Serve the CSS and JavaScript files from the "static" folder
# Example: /static/style.css -> static/style.css
app.mount("/static", StaticFiles(directory="static"), name="static")


# The chatbot page, only for logged in users
@app.get("/")
def chat_page(request: Request):
    # "no-store" makes the browser ask the server every time, so the check always runs
    headers = {"Cache-Control": "no-store"}

    if "username" not in request.session:
        return FileResponse("pages/unauthorized.html", status_code=401, headers=headers)

    return FileResponse("pages/index.html", headers=headers)


# The login page
@app.get("/login")
def login_page():
    return FileResponse("pages/login.html")


# The data the login form sends to the server
class LoginData(BaseModel):
    username: str
    password: str


# Check the username and password sent by the login form
@app.post("/login")
def login(data: LoginData, request: Request):
    user = find_user(data.username)

    if user is None or not check_password(data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    # Remember who logged in. This is saved in the signed cookie.
    request.session["username"] = user["username"]

    return {"message": "Logged in"}
