import os
import hashlib
import json

class SchnorrZKP:
    """
    A simple class to demonstrate a non-interactive Zero-Knowledge Proof
    based on the Schnorr protocol. This is for educational/proof-of-concept use.

    The protocol proves that the prover knows a secret 'x' (private key)
    corresponding to a public key 'y', without revealing 'x'.
    """

    def __init__(self):
        # These are public parameters for the cryptographic group.
        # In a real system, these would be much larger and generated carefully.
        self.p = 23 # A small prime number
        self.g = 5  # A generator for the group

    def setup(self):
        """
        Generates a private/public key pair for the user (the client).
        - The private key (x) must be kept secret by the client.
        - The public key (y) can be shared and is used for verification.
        """
        # x is the secret private key
        private_key = int.from_bytes(os.urandom(16), 'big') % (self.p - 1) + 1
        
        # y = g^x mod p is the public key
        public_key = pow(self.g, private_key, self.p)
        
        return private_key, public_key

    def prove(self, private_key: int, message: str) -> str:
        """
        Generates a proof that the prover knows the private_key.
        The message is included in the hash to make the proof specific to this transaction.
        """
        # 1. Commitment Phase
        k = int.from_bytes(os.urandom(16), 'big') % (self.p - 1) + 1 # A secret random number
        r = pow(self.g, k, self.p) # The commitment

        # 2. Challenge Phase (Non-interactive)
        # The challenge 'e' is created by hashing the commitment 'r' and the message.
        # This makes the proof non-interactive because the prover generates their own challenge.
        hasher = hashlib.sha256()
        hasher.update(str(r).encode())
        hasher.update(message.encode())
        e = int.from_bytes(hasher.digest(), 'big') % (self.p - 1)

        # 3. Response Phase
        # s = k - e*x
        s = (k - e * private_key) % (self.p - 1)
        
        # The final proof is the commitment (r) and the response (s)
        proof = {"r": r, "s": s}
        return json.dumps(proof)

    def verify(self, public_key: int, message: str, proof_str: str) -> bool:
        """
        Verifies the proof provided by the prover.
        Returns True if the proof is valid, False otherwise.
        """
        try:
            proof = json.loads(proof_str)
            r = proof["r"]
            s = proof["s"]
        except (json.JSONDecodeError, KeyError):
            return False # Proof is malformed

        # 1. Recreate the Challenge
        # The verifier recalculates the same challenge 'e'.
        hasher = hashlib.sha256()
        hasher.update(str(r).encode())
        hasher.update(message.encode())
        e = int.from_bytes(hasher.digest(), 'big') % (self.p - 1)

        # 2. Verify the equation: g^s * y^e == r (mod p)
        # This works because:
        # g^s * y^e = g^(k-ex) * (g^x)^e = g^(k-ex) * g^(ex) = g^k = r
        left_side = (pow(self.g, s, self.p) * pow(public_key, e, self.p)) % self.p
        
        print(f"Verifier Check: Left side ({left_side}) == Right side ({r})")

        return left_side == r

# Example usage (for testing purposes)
if __name__ == '__main__':
    zkp_system = SchnorrZKP()

    # 1. A client sets up its keys once and shares the public key
    client_private_key, client_public_key = zkp_system.setup()
    print(f"Client Private Key (secret): {client_private_key}")
    print(f"Client Public Key (shared): {client_public_key}\n")

    # 2. A client wants to prove ownership for a specific model update
    model_update_hash = "some_hash_of_model_weights_12345"
    print(f"Client is creating a proof for message: '{model_update_hash}'\n")
    proof = zkp_system.prove(client_private_key, model_update_hash)
    print(f"Generated Proof (as JSON string): {proof}\n")

    # 3. The server receives the public key, message, and proof, and verifies it
    print("Server is verifying the proof...")
    is_valid = zkp_system.verify(client_public_key, model_update_hash, proof)

    print(f"\nVerification Result: {'✅ Valid' if is_valid else '❌ Invalid'}")