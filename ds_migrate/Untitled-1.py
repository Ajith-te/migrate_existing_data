import binascii
import os
import logging
import base64
import random
import string

from pymongo import MongoClient
from dotenv import load_dotenv
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


load_dotenv()

KEY = os.getenv("CIPHER_KEY")
IV = os.getenv("CIPHER_IV")
KEY = KEY.encode('utf-8')
IV = IV.encode('utf-8')

def encrypt_data(data):
    cipher = Cipher(algorithms.AES(KEY), modes.CBC(IV), backend=default_backend())
    encryptor = cipher.encryptor()
    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded_data = padder.update(data.encode()) + padder.finalize()
    encrypted = encryptor.update(padded_data) + encryptor.finalize()
    return base64.b64encode(encrypted).decode()


def random_generate_password():
    """
    Generate a random password with at least 10 characters, ensuring it contains
    at least two lowercase letters, two uppercase letters, two digits, and two special characters.
   
    Returns:
        str: A randomly generated password.
    """
    length = 12
    special_characters = "!@#$%^-_&*"

    password = [
        random.choice(string.ascii_lowercase) for _ in range(2)
    ] + [
        random.choice(string.ascii_uppercase) for _ in range(2)
    ] + [
        random.choice(string.digits) for _ in range(2)
    ] + [
        random.choice(special_characters) for _ in range(2)
    ]

    all_characters = string.ascii_letters + string.digits + special_characters
    password += random.choices(all_characters, k=length - len(password))

    random.shuffle(password)

    return ''.join(password)


password = random_generate_password()
en_pass = encrypt_data(password)

print(f"Generated Password: {password}")
print(f"Encrypted Password: {en_pass}")