// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract PoURegistry {
    mapping(bytes32 => bool) public proofs;

    event ProofStored(address indexed user, bytes32 indexed proofHash);

    function storeProof(bytes32 proofHash) external {
        proofs[proofHash] = true;
        emit ProofStored(msg.sender, proofHash);
    }

    function verifyProof(bytes32 proofHash) external view returns (bool) {
        return proofs[proofHash];
    }
}

