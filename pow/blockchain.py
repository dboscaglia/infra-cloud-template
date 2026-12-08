"""Mini proof-of-work blockchain: the BASELINE you extend into your TF.

What is already here (read it once, it is short):
  - Block: the data of one block and its sha256 hash.
  - genesis(): the first block, the same on every node.
  - mine(): the simplest PoW loop there is, with a FIXED difficulty.
  - new_block(): the next block on top of a chain.

What is NOT here: everything marked TODO(TF). That is your Trabajo Final:
a PoW blockchain of your own, with several nodes, running in the cloud.
Standard library only.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict, dataclass, field

GENESIS_PREV = "0" * 64

# Dificultad dinamica: cada bloque guarda la suya y se reajusta cada
# ADJUST_EVERY bloques segun el tiempo promedio entre bloques. Son constantes
# (no variables de entorno) para que todos los nodos calculen lo mismo.
DIFFICULTY = 3              # dificultad inicial (la del genesis y los primeros bloques)
TARGET_BLOCK_SECONDS = 15   # cuanto queremos que tarde, en promedio, cada bloque
ADJUST_EVERY = 5            # cada cuantos bloques se revisa la dificultad
MIN_DIFFICULTY = 1
MAX_DIFFICULTY = 6


@dataclass
class Block:
    index: int
    previous_hash: str
    transactions: list[dict]
    timestamp: float = field(default_factory=time.time)
    nonce: int = 0
    hash: str = ""
    difficulty: int = DIFFICULTY

    def header(self) -> str:
        """Everything the hash covers except the nonce, as canonical JSON."""
        payload = {
            "index": self.index,
            "previous_hash": self.previous_hash,
            "transactions": self.transactions,
            "timestamp": self.timestamp,
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":"))

    def compute_hash(self, nonce: int | None = None) -> str:
        n = self.nonce if nonce is None else nonce
        return hashlib.sha256(f"{self.header()}{n}".encode()).hexdigest()

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Block":
        return cls(**data)


def mine(block: Block) -> Block:
    """Try nonces 0, 1, 2, ... until the hash starts with block.difficulty zeros."""
    target = "0" * block.difficulty
    while True:
        h = block.compute_hash()
        if h.startswith(target):
            block.hash = h
            return block
        block.nonce += 1


def genesis() -> Block:
    """Block 0. Fixed timestamp, so every node computes the same genesis."""
    return mine(Block(0, GENESIS_PREV, [{"msg": "genesis infra-cloud"}], timestamp=0.0))


def next_difficulty(chain: list[Block]) -> int:
    """Dificultad que le toca al proximo bloque, mirando la cadena."""
    current = chain[-1].difficulty
    new_index = len(chain)

    # Solo se ajusta cada ADJUST_EVERY bloques, y no al principio
    # (el genesis tiene timestamp 0 y arruinaria el promedio).
    if new_index % ADJUST_EVERY != 0 or new_index <= ADJUST_EVERY:
        return current

    window = chain[-ADJUST_EVERY:]
    average = (window[-1].timestamp - window[0].timestamp) / (ADJUST_EVERY - 1)

    if average < TARGET_BLOCK_SECONDS * 0.8:
        return min(current + 1, MAX_DIFFICULTY)
    if average > TARGET_BLOCK_SECONDS * 1.2:
        return max(current - 1, MIN_DIFFICULTY)
    return current


def new_block(chain: list[Block], transactions: list[dict]) -> Block:
    last = chain[-1]
    return Block(last.index + 1, last.hash, transactions, difficulty=next_difficulty(chain))


def validate_chain(chain: list[Block]) -> tuple[bool, str]:
    """Validate a chain RECEIVED from another node. Return (ok, reason).

    Never trust a chain that arrived over the network: check the genesis, the
    indexes, the previous_hash links, recompute every hash and check the
    difficulty each block claims against the one the chain says it should have.
    """
    if not chain:
        return False, "Empty chain"
    if chain[0].to_dict() != genesis().to_dict():
        return False, "Genesis does not match"

    i = 0
    while i < len(chain):
        current_block = chain[i]
        if current_block.index != i:
            return False, f"Block {i} has a wrong index"
        if i > 0 and current_block.previous_hash != chain[i - 1].hash:
            return False, f"Block {i} does not link to the previous block"
        h = current_block.compute_hash()
        if h != current_block.hash:
            return False, f"Block {i} has a wrong hash"
        if not current_block.hash.startswith("0" * current_block.difficulty):
            return False, f"Block {i} does not meet its difficulty"
        if i > 0 and current_block.difficulty != next_difficulty(chain[:i]):
            return False, f"Block {i} has a wrong difficulty"
        i += 1

    return True, "ok"


def choose_best_chain(candidates: list[list[Block]]) -> list[Block] | None:
    """TODO(TF): consensus. Among the VALID candidates (yours + your peers'),
    pick the one every node should keep: the longest valid chain (or the one
    with the most accumulated work). What happens on a tie?
    """
    raise NotImplementedError("TODO(TF): longest-valid-chain consensus")
