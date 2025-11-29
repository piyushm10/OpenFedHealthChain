// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title ModelProof
 * @dev This contract logs federated learning model updates and their ZKPs.
 */
contract ModelProof {

    /**
     * @dev A struct to hold the details of a single verified model update.
     * @param modelHash A unique hash representing the model weights.
     * @param zkProof The JSON string of the Zero-Knowledge Proof.
     * @param timestamp The time the proof was logged.
     * @param clientID A string identifying the client that submitted the update.
     */
    struct Proof {
        bytes32 modelHash;
        string zkProof;
        uint256 timestamp;
        string clientID;
    }

    // A public array to store all the proof logs.
    // 'public' automatically creates a getter function.
    Proof[] public proofLogs;

    /**
     * @dev Logs a new proof to the blockchain.
     * This function will be called by our server after a ZKP has been verified.
     * @param _modelHash The hash of the submitted model weights.
     * @param _zkProof The ZKP associated with the update.
     * @param _clientID The ID of the client.
     */
    function logProof(
        bytes32 _modelHash,
        string memory _zkProof,
        string memory _clientID
    ) public {
        // Create a new Proof struct in memory and push it to the storage array.
        proofLogs.push(
            Proof({
                modelHash: _modelHash,
                zkProof: _zkProof,
                timestamp: block.timestamp, // The timestamp of the current block
                clientID: _clientID
            })
        );
    }

    /**
     * @dev Retrieves the entire log of proofs.
     * @return An array of all stored Proof structs.
     */
    function getProofLog() public view returns (Proof[] memory) {
        return proofLogs;
    }
}