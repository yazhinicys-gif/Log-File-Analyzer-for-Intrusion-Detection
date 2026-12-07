
from encryption import generate_key_pair
from encryption import encrypt_message, decrypt_message

# Generate keys for Alice and Bob
alice_private, alice_public = generate_key_pair()
bob_private, bob_public = generate_key_pair()

# Alice sends a message to Bob
message = "Hello Bob! This is a secure message."

print("Original Message:", message)

# Encrypt using Bob's public key
encrypted = encrypt_message(message, bob_public)

print("\nEncrypted Message:")
print(encrypted)

# Bob decrypts using his private key
decrypted = decrypt_message(encrypted, bob_private)

print("\nDecrypted Message:")
print(decrypted)

# Verify the result
if message == decrypted:
    print("\nSUCCESS: Encryption and decryption working!")
else:
    print("\nERROR: Message verification failed!")
