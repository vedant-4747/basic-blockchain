"""
test_local.py
Quick local demo (no networking) proving hashing + PoW + validation work.
Run: python test_local.py
"""

from blockchain import Blockchain

bc = Blockchain()
print("Genesis block hash:", bc.last_block.hash)

bc.add_new_transaction({"author": "Vedant", "content": "First transfer: 5 coins to Asha"})
bc.add_new_transaction({"author": "Asha", "content": "Second transfer: 2 coins to Ravi"})
index = bc.mine()
print(f"Mined block #{index} -> hash: {bc.last_block.hash} (nonce={bc.last_block.nonce})")

bc.add_new_transaction({"author": "Ravi", "content": "Third transfer: 1 coin to Vedant"})
bc.mine()

for block in bc.chain:
    print(block.to_dict())

print("Chain valid?", bc.is_chain_valid())
