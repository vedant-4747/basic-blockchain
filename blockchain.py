"""
blockchain.py
Core Blockchain class: genesis block, PoW mining, validation,
and longest-chain consensus rule for the P2P demo.
"""

from block import Block


class Blockchain:
    difficulty = 4  # number of leading zeros required in the hash

    def __init__(self):
        self.unconfirmed_transactions = []
        self.chain = []
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis_block = Block(0, [], "0")
        genesis_block.hash = genesis_block.compute_hash()
        self.chain.append(genesis_block)

    @property
    def last_block(self):
        return self.chain[-1]

    def proof_of_work(self, block):
        """Increment nonce until hash satisfies the difficulty target."""
        block.nonce = 0
        computed_hash = block.compute_hash()
        target = "0" * Blockchain.difficulty
        while not computed_hash.startswith(target):
            block.nonce += 1
            computed_hash = block.compute_hash()
        return computed_hash

    def is_valid_proof(self, block, block_hash):
        target = "0" * Blockchain.difficulty
        return (block_hash.startswith(target) and
                block_hash == block.compute_hash())

    def add_block(self, block, proof):
        previous_hash = self.last_block.hash
        if previous_hash != block.previous_hash:
            return False
        if not self.is_valid_proof(block, proof):
            return False
        block.hash = proof
        self.chain.append(block)
        return True

    def add_new_transaction(self, transaction):
        self.unconfirmed_transactions.append(transaction)

    def mine(self):
        """Mine unconfirmed transactions into a new block."""
        if not self.unconfirmed_transactions:
            return False

        last_block = self.last_block
        new_block = Block(
            index=last_block.index + 1,
            transactions=self.unconfirmed_transactions,
            previous_hash=last_block.hash
        )
        proof = self.proof_of_work(new_block)
        self.add_block(new_block, proof)
        self.unconfirmed_transactions = []
        return new_block.index

    def is_chain_valid(self, chain=None):
        chain = chain or self.chain
        for i in range(1, len(chain)):
            current = chain[i]
            previous = chain[i - 1]
            if current.previous_hash != previous.hash:
                return False
            if not self.is_valid_proof(current, current.hash):
                return False
        return True

    def replace_chain_if_longer(self, new_chain_blocks):
        """Consensus rule: adopt the longest valid chain (used in P2P sync)."""
        if len(new_chain_blocks) > len(self.chain) and self.is_chain_valid(new_chain_blocks):
            self.chain = new_chain_blocks
            return True
        return False
