from src.model.Creature import Creature, CreatureNoId
from src.service import creature


def test_create(creature_db):
    sample = CreatureNoId(
        name="Yeti", country="CN", area="Himalayas", description="Scary", aka="Snowman"
    )

    creature_id = creature.create(sample)

    assert isinstance(creature_id, int)
    row = creature_db.execute(
        "SELECT name, country, area, description, aka FROM creature WHERE id = ?",
        (creature_id,),
    ).fetchone()
    assert row == ("Yeti", "CN", "Himalayas", "Scary", "Snowman")


def test_exists(creature_db):
    creature_db.execute(
        "INSERT INTO creature (id, name, country, area, description, aka) "
        "VALUES (1, 'Yeti', 'CN', 'Himalayas', 'Scary', 'Snowman')"
    )

    assert creature.get(1) == Creature(
        id=1, name="Yeti", country="CN", area="Himalayas", description="Scary", aka="Snowman"
    )


def test_not_exists(creature_db):
    assert creature.get(3) is None
