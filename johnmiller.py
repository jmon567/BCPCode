
"""
John Miller-Basic Blockchain Example in Python
"""

import hashlib
import json
import time

class Blockchain:
    def __init__(self):
        """
        Constructor for the Blockchain class.
        Initializes the chain and pending transactions list.
        Creates the genesis block.
        """
        self.chain = []
        self.pending_transactions = []
        
        # Create the genesis block (the very first block in the chain)
        # It has a hardcoded previous_hash and proof.
        self.new_block(previous_hash="1", proof=100)

    def new_block(self, proof, previous_hash=None):
        """
        Creates a new Block and adds it to the chain.
        
        :param proof: <int> The proof given by the Proof of Work algorithm
        :param previous_hash: (Optional) <str> Hash of the previous Block. If None, it will be calculated.
        :return: <dict> The new Block
        """
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time.time(),
            'transactions': self.pending_transactions,
            'proof': proof,
            'previous_hash': previous_hash or self.hash(self.chain[-1]),
        }

        # Reset the current list of pending transactions, as they've been added to the block.
        self.pending_transactions = []

        self.chain.append(block)
        return block

    def new_transaction(self, sender, recipient, amount):
        """
        Creates a new transaction to go into the next mined Block.
        
        :param sender: <str> Address of the Sender
        :param recipient: <str> Address of the Recipient
        :param amount: <float> Amount transferred
        :return: <int> The index of the Block that will hold this transaction
        """
        self.pending_transactions.append({
            'sender': sender,
            'recipient': recipient,
            'amount': amount,
        })
        
        # Return the index of the next block to be mined, which will hold this transaction.
        return self.last_block['index'] + 1

    @property
    def last_block(self):
        
       # Returns the last Block in the chain.
        return self.chain[-1]

    @staticmethod
    def hash(block):
        """
        Creates a SHA-256 hash of a Block.
        :param block: <dict> Block
        :return: <str> Hash string
        
        
         Must make sure that the Dictionary is Ordered, or we'll have inconsistent hashes.
         json.dumps converts the dict to a string, sort_keys=True ensures order.
         .encode() converts the string to bytes, as required by hashlib.
        """
        block_string = json.dumps(block, sort_keys=True).encode()
        
        return hashlib.sha256(block_string).hexdigest()

    def proof_of_work(self, last_proof):
        """
        Simple Proof of Work (PoW) Algorithm:
         - Find a number 'proof' (p') such that hash(last_proof, proof) 
           contains 4 leading zeroes.
         - 'last_proof' (p) is the proof from the previous block.
        
        :param last_proof: <int>
        :return: <int> The new proof
        """
        proof = 0
        while self.valid_proof(last_proof, proof) is False:
            proof += 1
            
        return proof

    @staticmethod
    def valid_proof(last_proof, proof):
        """
        Validates the Proof: Does hash(last_proof, proof) contain 4 leading zeroes?
        
        :param last_proof: <int> Previous Proof
        :param proof: <int> Current Proof
        :return: <bool> True if correct, False if not.
        """
        
        # Create the string to be hashed
        guess = f'{last_proof}{proof}'.encode()
        
        # Hash the string
        guess_hash = hashlib.sha256(guess).hexdigest()
        
        # Check if the hash starts with 4 zeros. This is the "difficulty".
        return guess_hash[:4] == "0000"


# --- Example Usage ---
if __name__ == "__main__":
    print("Creating a new blockchain...")
    blockchain = Blockchain()

    print("Mining first block (after genesis)...")
    
    # 1. Get the last proof from the genesis block
    last_proof = blockchain.last_block['proof']
    
    # 2. Find the new proof of work
    proof = blockchain.proof_of_work(last_proof)
    
    # 3. Add a "mining reward" transaction. 
    #    Sender "0" signifies a new coin being minted.
    blockchain.new_transaction(
        sender="0",
        recipient="my_node_address",
        amount=1,
    )
    
    # 4. Forge the new Block by adding it to the chain
    previous_hash = blockchain.hash(blockchain.last_block)
    block = blockchain.new_block(proof, previous_hash)

    print("\nBlock #1 successfully mined:")
    print(json.dumps(block, indent=4))

    print("\nAdding new transactions to the pending pool...")
    blockchain.new_transaction(
        sender="my_node_address",
        recipient="a_friend_address",
        amount=5,
    )
    blockchain.new_transaction(
        sender="a_friend_address",
        recipient="another_friend_address",
        amount=10,
    )

    print("Mining second block...")
    
    # 1. Get the last proof
    last_proof = blockchain.last_block['proof']
    
    # 2. Find the new proof
    proof = blockchain.proof_of_work(last_proof)

    # 3. Add the mining reward
    blockchain.new_transaction(
        sender="0",
        recipient="my_node_address",
        amount=1,
    )
    
    # 4. Forge the new block
    previous_hash = blockchain.hash(blockchain.last_block)
    block = blockchain.new_block(proof, previous_hash)
    
    print("\nBlock #2 successfully mined:")
    print(json.dumps(block, indent=4))

    print("\n--- Full Blockchain ---")
    print(json.dumps(blockchain.chain, indent=4))