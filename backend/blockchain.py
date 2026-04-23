"""
Smart Farm Blockchain Module
Implements a SHA-256 based blockchain for secure, tamper-proof farm data storage.
"""

import hashlib
import json
import time
from datetime import datetime


class Block:
    def __init__(self, index, timestamp, data, previous_hash, nonce=0):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, difficulty=2):
        """Simple proof-of-work mining"""
        target = "0" * difficulty
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "timestamp_readable": datetime.fromtimestamp(self.timestamp).strftime("%Y-%m-%d %H:%M:%S"),
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash,
            "nonce": self.nonce
        }


class SmartFarmBlockchain:
    def __init__(self, difficulty=2):
        self.chain = []
        self.difficulty = difficulty
        self.pending_data = []
        self._create_genesis_block()

    def _create_genesis_block(self):
        genesis = Block(
            index=0,
            timestamp=time.time(),
            data={"type": "GENESIS", "message": "Smart Farm Blockchain Initialized"},
            previous_hash="0" * 64
        )
        genesis.mine_block(self.difficulty)
        self.chain.append(genesis)

    def get_latest_block(self):
        return self.chain[-1]

    def add_sensor_data(self, sensor_data):
        """Add new sensor reading to the blockchain"""
        new_block = Block(
            index=len(self.chain),
            timestamp=time.time(),
            data=sensor_data,
            previous_hash=self.get_latest_block().hash
        )
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        return new_block

    def is_chain_valid(self):
        """Validate the entire blockchain integrity"""
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            # Recompute hash to verify data integrity
            if current.hash != current.calculate_hash():
                return False, f"Block {i} has been tampered!"

            # Verify chain linkage
            if current.previous_hash != previous.hash:
                return False, f"Block {i} is not linked to Block {i-1}!"

        return True, "Blockchain is valid and secure."

    def get_chain_as_dict(self):
        return [block.to_dict() for block in self.chain]

    def get_statistics(self):
        """Compute analytics from stored blockchain data"""
        readings = [b.data for b in self.chain[1:] if b.data.get("type") == "SENSOR_READING"]
        if not readings:
            return {}

        soil_values = [r["soil_moisture"] for r in readings if "soil_moisture" in r]
        temp_values = [r["temperature"] for r in readings if "temperature" in r]
        humidity_values = [r["humidity"] for r in readings if "humidity" in r]
        water_values = [r["water_level"] for r in readings if "water_level" in r]

        def safe_stats(values):
            if not values:
                return {"min": 0, "max": 0, "avg": 0}
            return {
                "min": round(min(values), 2),
                "max": round(max(values), 2),
                "avg": round(sum(values) / len(values), 2)
            }

        return {
            "total_readings": len(readings),
            "soil_moisture": safe_stats(soil_values),
            "temperature": safe_stats(temp_values),
            "humidity": safe_stats(humidity_values),
            "water_level": safe_stats(water_values)
        }


# Singleton blockchain instance
farm_blockchain = SmartFarmBlockchain(difficulty=2)