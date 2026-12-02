from pathlib import Path
import shelve
from person import Person
from manager import Manager

FOLDER = Path(__file__).resolve().parent / 'db'
DB_NAME = 'class-shelve'
PATH = FOLDER / DB_NAME


def init():
    records = [Person('bob', 'Bob Smith', 42, 30000.0, 'software engineer'),

               Person('sue', 'Sue Jones', 40, 40000.0, 'hardware engineer'),

               Manager('tom', 'Tom Doe', 50, 50000.0)]


    db = get_db()

    for record in records:
        db[record.pk] = record

    db.close()


def dump():
    db = get_db()
    for key in db:
        print(key, '=>\n ', db[key].name, db[key].pay)


def get_keys():
    db = get_db()
    keys = [db[key].pk for key in db]
    return keys

def get_db() -> shelve.Shelf:
    FOLDER.mkdir(exist_ok=True)
    return shelve.open(str(PATH))


def get_record(key: str) -> Person | None:
    with get_db() as db:
        return db.get(key)


def save_record(record: Person):
    db = get_db()

    db[record.pk] = record

    db.close()


def del_record(pk: str):
    db = get_db()

    del db[pk]

    db.close()


def get_null_record() -> Person:
    return Person(pk='', name='', age=0, job='', pay=0.0)
