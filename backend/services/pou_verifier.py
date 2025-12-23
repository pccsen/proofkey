import os
from typing import Optional
from eth_utils import keccak, to_bytes


class TrustMeSDKMock:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def submit_proof(self, wallet_address: str, proof_payload: str) -> str:
        raw = f"{wallet_address.lower()}::{proof_payload}"
        return keccak(to_bytes(text=raw)).hex()

    def verify_onchain(self, stored_hash: str, provided_hash: str) -> bool:
        return stored_hash == provided_hash


class PoUVerifier:
    def __init__(self):
        api_key = os.getenv("TRUSTME_API_KEY", "dev-mock")
        self.sdk = TrustMeSDKMock(api_key)

    def generate_pou_hash(self, wallet_address: str, proof_payload: str) -> str:
        return self.sdk.submit_proof(wallet_address, proof_payload)

    def verify(self, stored_hash: Optional[str], wallet_address: str, proof_payload: str) -> bool:
        if not stored_hash:
            return False
        provided = self.generate_pou_hash(wallet_address, proof_payload)
        return self.sdk.verify_onchain(stored_hash, provided)

