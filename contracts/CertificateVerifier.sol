// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract CertificateVerifier {
    // Mappings to store the hashes using the candidate ID as the key
    mapping(string => bytes32) public certificateHashes;
    mapping(string => bytes32) public interviewHashes;

    // Events to log when a hash is stored
    event CertificateStored(string indexed candidateId, bytes32 fileHash);
    event InterviewStored(string indexed candidateId, bytes32 interviewHash);

    /**
     * @dev Stores the SHA256 hash of an uploaded certificate.
     * @param candidateId The unique identifier for the candidate.
     * @param fileHash The SHA256 hash of the PDF certificate.
     */
    function storeCertificateHash(string memory candidateId, bytes32 fileHash) public {
        certificateHashes[candidateId] = fileHash;
        emit CertificateStored(candidateId, fileHash);
    }

    /**
     * @dev Verifies if a provided certificate hash matches the stored hash for a candidate.
     * @param candidateId The unique identifier for the candidate.
     * @param fileHash The SHA256 hash to verify against the stored hash.
     * @return bool True if the hash exists and matches, false otherwise.
     */
    function verifyCertificateHash(string memory candidateId, bytes32 fileHash) public view returns (bool) {
        bytes32 storedHash = certificateHashes[candidateId];
        // If the stored hash is empty (0x0), it means no certificate was uploaded for this candidate yet
        if (storedHash == 0x0) {
            return false;
        }
        return storedHash == fileHash;
    }

    /**
     * @dev Stores the SHA256 hash of an interview evaluation.
     * @param candidateId The unique identifier for the candidate.
     * @param interviewHash The SHA256 hash of the interview evaluation JSON/text.
     */
    function storeInterviewHash(string memory candidateId, bytes32 interviewHash) public {
        interviewHashes[candidateId] = interviewHash;
        emit InterviewStored(candidateId, interviewHash);
    }

    /**
     * @dev Verifies if a provided interview hash matches the stored hash for a candidate.
     * @param candidateId The unique identifier for the candidate.
     * @param interviewHash The SHA256 hash to verify against the stored hash.
     * @return bool True if the hash exists and matches, false otherwise.
     */
    function verifyInterviewHash(string memory candidateId, bytes32 interviewHash) public view returns (bool) {
        bytes32 storedHash = interviewHashes[candidateId];
        // If the stored hash is empty (0x0), it means no interview evaluation was saved for this candidate yet
        if (storedHash == 0x0) {
            return false;
        }
        return storedHash == interviewHash;
    }
}
