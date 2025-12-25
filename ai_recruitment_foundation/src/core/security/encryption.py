from cryptography.fernet import Fernet
import os

class EncryptionManager:
    def __init__(self, key: str = None):
        # In production, the key is loaded from a Secrets Manager (AWS Secret Manager / Vault)
        self.key = key or os.getenv("ENCRYPTION_KEY", Fernet.generate_key().decode())
        self.fernet = Fernet(self.key.encode())

    def encrypt_data(self, plain_text: str) -> str:
        if not plain_text:
            return ""
        return self.fernet.encrypt(plain_text.encode()).decode()

    def decrypt_data(self, cipher_text: str) -> str:
        if not cipher_text:
            return ""
        return self.fernet.decrypt(cipher_text.encode()).decode()