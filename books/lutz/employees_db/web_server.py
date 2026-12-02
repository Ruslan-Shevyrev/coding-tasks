from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs

import db_handler
from person import Person


FORM = Path(__file__).with_name("web_source") / "form.html"
FIELDS = ("pk", "name", "age", "job", "pay")


class EmployeeHandler(BaseHTTPRequestHandler):
    def show_form(self, values, message="", status=200):
        fields = {key: escape(str(values.get(key, ""))) for key in FIELDS}
        body = Template(FORM.read_text(encoding="utf-8")).substitute(
            fields, message=escape(message)
        ).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        self.show_form({})

    def do_POST(self):
        if self.path != "/":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 16_384:
                raise ValueError
            form = parse_qs(self.rfile.read(size).decode("utf-8"), keep_blank_values=True)
        except ValueError:
            self.send_error(400, "Invalid form data")
            return

        values = {key: form.get(key, [""])[0].strip() for key in FIELDS}
        key = values["pk"]
        action = form.get("action", [""])[0]
        if not key:
            self.show_form(values, "Enter an employee key.", 400)
            return

        record = db_handler.get_record(key)
        if action == "Fetch":
            if record is None:
                self.show_form({"pk": key}, "Employee not found.", 404)
                return
            self.show_form({field: getattr(record, field) for field in FIELDS})
            return
        if action != "Update":
            self.show_form(values, "Unknown action.", 400)
            return

        try:
            age, pay = int(values["age"]), float(values["pay"])
        except ValueError:
            self.show_form(values, "Enter a whole-number age and numeric pay.", 400)
            return

        if record is None:
            record = Person(key, values["name"], age, pay, values["job"])
        else:
            record.name = values["name"]
            record.age = age
            record.pay = pay
            record.job = values["job"]
        db_handler.save_record(record)
        self.show_form(values, "Employee saved.")


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 8000), EmployeeHandler) as server:
        print("Employees form: http://127.0.0.1:8000", flush=True)
        server.serve_forever()
