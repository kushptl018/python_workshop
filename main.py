import pymysql
import html
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import os

DB_CONFIG = {
    "host":"localhost",
    "user":"root",
    "password":"",
    "autocommit":True
}
DB_NAME = "scoreboard_db"
HTML_FILE = "index.html"

def init_db():
    my_conn = pymysql.connect(**DB_CONFIG)
    with my_conn.cursor() as cursor:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    my_conn.close()

    conn = pymysql.connect(**DB_CONFIG, database=DB_NAME)
    with conn.cursor() as cursor:
        cursor.execute("""CREATE TABLE IF NOT EXISTS students(
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(50) NOT NULL,
        score INT NOT NULL)""")
    return conn

conn = init_db()

def render_html(context):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    template_path = os.path.join(base_dir,HTML_FILE)
    with open(template_path, "r", encoding="utf-8") as file:
        content = file.read()
    for key,value in context.items():
        content = content.replace(f"{{{{{key}}}}}",str(value))
    return content

class CRUDOpt(BaseHTTPRequestHandler):
    def do_GET(self):
        conn.ping(reconnect=True)
        parse_path = urlparse(self.path)
        params = parse_qs(parse_path.query)

        if parse_path.path == "/delete" and "id" in params:
            student_id = params['id'][0]
            with conn.cursor() as cursor:
                cursor.excute("DELETE FROM students WHERE id = %s",(student_id))
                print(f"DELETE : student removed ID {student_id}")
                self.redirect("/?msg = deleted")
                return

if __name__ == "__main__":
    server = HTTPServer(("localhost",8000),CRUDOpt)
    print("Server running at localhost:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nserver stopped")
        conn.close()
    