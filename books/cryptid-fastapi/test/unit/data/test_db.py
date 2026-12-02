from src.data.creature import get_all


def test_get_all(creature_db):
    creature_db.execute(
        "INSERT INTO creature (name, country, area, description, aka) VALUES "
        "('Yeti', 'CN', 'Himalayas', 'Scary', 'Snowman'), "
        "('Nessie', 'GB', 'Loch Ness', 'Aquatic', 'Loch Ness Monster')"
    )

    assert {creature.name for creature in get_all()} == {"Yeti", "Nessie"}
