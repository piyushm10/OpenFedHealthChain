from flask import Flask, request, jsonify
from zkps.python_zkp import SchnorrZKP
import json

# Initialize the Flask application
app = Flask(__name__)

# Initialize our ZKP system
zkp_verifier = SchnorrZKP()

@app.route('/verify_update', methods=['POST'])
def verify_update():
    """
    This endpoint receives a ZKP from a client and verifies it.
    """
    print("Received a request for ZKP verification...")

    # --- 1. Get Data from Request ---
    # We expect the client to send a JSON payload with the public key,
    # the proof object, and the message that was proven.
    data = request.get_json()
    if not data or not all(k in data for k in ['public_key', 'proof', 'message']):
        print("Malformed request: Missing required fields.")
        return jsonify({"status": "error", "message": "Missing required fields"}), 400

    public_key = data['public_key']
    proof_str = data['proof'] # The proof is sent as a JSON string
    message = data['message']

    print(f"Verifying proof for message: {message[:10]}...")

    # --- 2. Verify the ZKP ---
    # We use the verify method from our ZKP class.
    is_valid = zkp_verifier.verify(
        public_key=public_key,
        message=message,
        proof_str=proof_str
    )

    # --- 3. Handle Verification Result ---
    if is_valid:
        print(" Proof is VALID.")
        # --- TODO: Blockchain Logging (Prompt 9) ---
        # In a future step, we will call our blockchain script here.
        # For now, we'll just print a success message.
        print("Blockchain logging would be triggered here.")
        # --- End TODO ---
        
        return jsonify({"status": "verified"})
    else:
        print(" Proof is INVALID.")
        return jsonify({"status": "verification_failed"}), 400

if __name__ == '__main__':
    # This will run the Flask app on localhost, port 5000.
    # The host '0.0.0.0' makes it accessible from other computers on the network.
    app.run(host='0.0.0.0', port=5000, debug=True)