import os
import time
import mysql.connector

from fastapi import FastAPI
from pydantic import BaseModel
from contextlib import asynccontextmanager

APP_TITLE = os.getenv("APP_TITLE", "Guestbook API")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "guestbook")
MYSQL_USER = os.getenv("MYSQL_USER", "guestuser")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
DB_PORT = int(os.getenv("DB_PORT", "3306"))

def get_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        port=DB_PORT,
        database=MYSQL_DATABASE,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD
    )
    
def init_db():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            message TEXT NOT NULL
        )
    """)

    connection.commit()
    cursor.close()
    connection.close()
    
@asynccontextmanager
async def lifespan(app: FastAPI):
    for attempt in range(10):
        try:
            init_db()
            print("Database is ready!")
            break
        except Exception as error:
            print(f"Waiting for MySQL... Attempt {attempt + 1}/10")
            time.sleep(5)
    else:
        raise RuntimeError("Could not connect to MySQL")

    yield
    
app = FastAPI(title=APP_TITLE,lifespan=lifespan)

@app.get("/api/info")
def get_info():
    return {
        "app_name": APP_TITLE,
        "database": MYSQL_DATABASE,
        "status": "running"
    }
    
@app.get("/api/messages")
def get_messages():
    connection=get_connection()
    cursor=connection.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM messages")
    messages=cursor.fetchall()
    
    cursor.close()
    connection.close()
    
    return messages

class MessageCreate(BaseModel):
    name:str
    message:str

@app.post("/api/messages")
def create_message(data:MessageCreate):
    connection=get_connection()
    cursor=connection.cursor()
    
    cursor.execute("INSERT INTO messages (name,message) VALUES (%s,%s)",(data.name,data.message))
    
    connection.commit()
    
    new_id=cursor.lastrowid
    
    cursor.close()
    connection.close()
    
    return {
        "id":new_id,
        "name": data.name,
        "message": data.message
    }