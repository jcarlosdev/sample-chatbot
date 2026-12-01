from fastapi import FastAPI, HTTPException, Request, Response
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


# The chatbot page, only for logged in users
@app.get("/")
def chat_page(request: Request):
    # "no-store" makes the browser ask the server every time, so the check always runs
    headers = {"Cache-Control": "no-store"}

    # INSECURE (on purpose, for teaching): we trust whatever the cookie says.
    # Anyone can create a "username=admin" cookie and get in without a password.
    username = request.cookies.get("username")

    if username is None or find_user(username) is None:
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
def login(data: LoginData, response: Response):
    user = find_user(data.username)

    if user is None or not check_password(data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    # INSECURE (on purpose, for teaching): the cookie is just the plain username.
    # It is not signed, so the server can't tell if the user edited or invented it.
    response.set_cookie(key="username", value=user["username"])

    return {"message": "Logged in"}
