from blockchain import (
    DIFFICULTY,
    GENESIS_PREV,
    MAX_DIFFICULTY,
    MIN_DIFFICULTY,
    Block,
    genesis,
    mine,
    new_block,
    next_difficulty,
    validate_chain,
)


def test_genesis_is_the_same_on_every_node():
    a, b = genesis(), genesis()
    assert a.hash == b.hash
    assert a.previous_hash == GENESIS_PREV


def test_mine_meets_the_fixed_difficulty():
    g = genesis()
    b = mine(new_block([g], [{"sender": "ana", "to": "beto", "amount": 1}]))
    assert b.hash.startswith("0" * DIFFICULTY)
    assert b.hash == b.compute_hash()
    assert b.previous_hash == g.hash


def test_tampering_changes_the_hash():
    b = mine(new_block([genesis()], [{"amount": 1}]))
    b.transactions = [{"amount": 999}]
    assert b.compute_hash() != b.hash


def test_validate_chain_rejects_a_tampered_chain():
    g = genesis()
    b = mine(new_block([g], [{"amount": 1}]))
    assert validate_chain([g, b])[0]
    b.transactions = [{"amount": 999}]
    assert not validate_chain([g, b])[0]


def make_chain(gap_seconds, length, difficulty=DIFFICULTY):
    """Cadena falsa con bloques separados por gap_seconds (sin minar, solo para next_difficulty)."""
    chain = [genesis()]
    for i in range(1, length):
        chain.append(Block(i, chain[-1].hash, [], timestamp=1000 + i * gap_seconds, difficulty=difficulty))
    return chain


def test_difficulty_goes_up_when_blocks_are_fast():
    assert next_difficulty(make_chain(gap_seconds=1, length=10)) == DIFFICULTY + 1


def test_difficulty_goes_down_when_blocks_are_slow():
    assert next_difficulty(make_chain(gap_seconds=100, length=10)) == DIFFICULTY - 1


def test_difficulty_stays_when_blocks_are_on_target():
    assert next_difficulty(make_chain(gap_seconds=15, length=10)) == DIFFICULTY


def test_difficulty_only_changes_every_n_blocks():
    assert next_difficulty(make_chain(gap_seconds=1, length=7)) == DIFFICULTY


def test_difficulty_has_limits():
    assert next_difficulty(make_chain(1, 10, difficulty=MAX_DIFFICULTY)) == MAX_DIFFICULTY
    assert next_difficulty(make_chain(100, 10, difficulty=MIN_DIFFICULTY)) == MIN_DIFFICULTY


def test_validate_chain_rejects_wrong_difficulty():
    g = genesis()
    b = mine(new_block([g], [{"amount": 1}]))
    b.difficulty = 1  # alguien la cambia a mano
    assert not validate_chain([g, b])[0]


def test_old_blocks_without_difficulty_still_load():
    data = genesis().to_dict()
    del data["difficulty"]
    assert Block.from_dict(data).difficulty == DIFFICULTY
