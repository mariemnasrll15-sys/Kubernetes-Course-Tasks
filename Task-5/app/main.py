
import os
import time
import mysql.connector

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from contextlib import asynccontextmanager


APP_TITLE = os.getenv("APP_TITLE", "Guestbook API")

MYSQL_WRITE_HOST = os.getenv("MYSQL_WRITE_HOST", "mysql-write")
MYSQL_READ_HOST = os.getenv("MYSQL_READ_HOST", "mysql-read")

MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "guestbook")
MYSQL_USER = os.getenv("MYSQL_USER", "guestuser")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
DB_PORT = int(os.getenv("DB_PORT", "3306"))


def get_connection(host):
    return mysql.connector.connect(
        host=host,
        port=DB_PORT,
        database=MYSQL_DATABASE,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD
    )


def init_db():
    connection = get_connection(MYSQL_WRITE_HOST)
    try:
        cursor = connection.cursor()
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    message TEXT NOT NULL
                )
            """)
            connection.commit()
        finally:
            cursor.close()
    finally:
        connection.close()


def check_read_db():
    connection = get_connection(MYSQL_READ_HOST)
    try:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT 1 FROM messages LIMIT 1")
            cursor.fetchone()
        finally:
            cursor.close()
    finally:
        connection.close()


def check_write_db():
    connection = get_connection(MYSQL_WRITE_HOST)
    try:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        finally:
            cursor.close()
    finally:
        connection.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    for attempt in range(10):
        try:
            init_db()
            check_read_db()
            print("Write and Read databases are ready!")
            break
        except Exception as error:
            print(
                f"Waiting for MySQL Replication... "
                f"Attempt {attempt + 1}/10: {error}"
            )
            time.sleep(5)
    else:
        raise RuntimeError("Could not connect to MySQL databases")

    yield


app = FastAPI(title=APP_TITLE, lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/ready")
def readiness():
    try:
        check_write_db()
        check_read_db()
        return {"status": "ready"}
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


@app.get("/api/info")
def get_info():
    return {
        "app_name": APP_TITLE,
        "database": MYSQL_DATABASE,
        "write_host": MYSQL_WRITE_HOST,
        "read_host": MYSQL_READ_HOST,
        "status": "running"
    }


@app.get("/api/messages")
def get_messages():
    connection = get_connection(MYSQL_READ_HOST)
    try:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM messages")
            messages = cursor.fetchall()
            return messages
        finally:
            cursor.close()
    finally:
        connection.close()


class MessageCreate(BaseModel):
    name: str
    message: str


@app.post("/api/messages")
def create_message(data: MessageCreate):
    connection = get_connection(MYSQL_WRITE_HOST)
    try:
        cursor = connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO messages (name, message) VALUES (%s, %s)",
                (data.name, data.message)
            )
            connection.commit()
            new_id = cursor.lastrowid
        finally:
            cursor.close()
    finally:
        connection.close()

    return {
        "id": new_id,
        "name": data.name,
        "message": data.message
    }
