from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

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
