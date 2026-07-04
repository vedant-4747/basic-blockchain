"""
app.py
Flask node exposing REST endpoints so multiple instances can form a
simple peer-to-peer blockchain network.

Run multiple copies on different ports to simulate a P2P network:
    python app.py 8000
    python app.py 8001
"""

import sys
import json
import requests
from flask import Flask, request, jsonify

from block import Block
from blockchain import Blockchain

app = Flask(__name__)
blockchain = Blockchain()
peers = set()


@app.route("/new_transaction", methods=["POST"])
def new_transaction():
    tx_data = request.get_json()
    required_fields = ["author", "content"]
    if not all(field in tx_data for field in required_fields):
        return "Invalid transaction data", 400
    blockchain.add_new_transaction(tx_data)
    return "Transaction added", 201


@app.route("/chain", methods=["GET"])
def get_chain():
    chain_data = [block.to_dict() for block in blockchain.chain]
    return jsonify({"length": len(chain_data), "chain": chain_data, "peers": list(peers)})


@app.route("/mine", methods=["GET"])
def mine_unconfirmed_transactions():
    result = blockchain.mine()
    if not result:
        return "No transactions to mine", 200
    announce_new_block(blockchain.last_block)
    return f"Block #{result} mined successfully", 200


@app.route("/register_node", methods=["POST"])
def register_node():
    node_address = request.get_json()["node_address"]
    if not node_address:
        return "Invalid node address", 400
    peers.add(node_address)
    return get_chain()


@app.route("/register_with", methods=["POST"])
def register_with_existing_node():
    """Register this node with a remote node and sync its chain."""
    node_address = request.get_json()["node_address"]
    if not node_address:
        return "Invalid node address", 400

    data = {"node_address": request.host_url}
    response = requests.post(node_address + "/register_node", json=data)

    if response.status_code == 200:
        peers.add(node_address)
        global blockchain
        chain_dump = response.json()["chain"]
        blockchain = create_chain_from_dump(chain_dump)
        return "Registration successful", 200
    return "Registration failed", response.status_code


def create_chain_from_dump(chain_dump):
    new_blockchain = Blockchain()
    for idx, block_data in enumerate(chain_dump):
        if idx == 0:
            continue
        block = Block(
            block_data["index"],
            block_data["transactions"],
            block_data["previous_hash"],
            block_data["timestamp"],
            block_data["nonce"]
        )
        proof = block_data["hash"]
        added = new_blockchain.add_block(block, proof)
        if not added:
            raise Exception("The chain dump is tampered!")
    return new_blockchain


@app.route("/add_block", methods=["POST"])
def verify_and_add_block():
    block_data = request.get_json()
    block = Block(
        block_data["index"],
        block_data["transactions"],
        block_data["previous_hash"],
        block_data["timestamp"],
        block_data["nonce"]
    )
    proof = block_data["hash"]
    added = blockchain.add_block(block, proof)
    if not added:
        return "The block was discarded by the node", 400
    return "Block added to the chain", 201


def announce_new_block(block):
    """Broadcast a newly mined block to every known peer."""
    for peer in peers:
        url = f"{peer}add_block"
        requests.post(url, json=block.to_dict())


@app.route("/pending_tx")
def get_pending_tx():
    return jsonify(blockchain.unconfirmed_transactions)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    app.run(debug=True, port=port)
