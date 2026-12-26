import secrets
from math import gcd
from my_sha256 import sha256


def is_prime(number, rounds=16):
    if number < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for prime in small_primes:
        if number == prime:
            return True
        if number % prime == 0:
            return False
    d = number - 1
    power = 0
    while d % 2 == 0:
        power += 1
        d //= 2
    for _ in range(rounds):
        base = secrets.randbelow(number - 3) + 2
        value = pow(base, d, number)
        if value in (1, number - 1):
            continue
        for _ in range(power - 1):
            value = pow(value, 2, number)
            if value == number - 1:
                break
        else:
            return False
    return True


def generate_prime(bits=128):
    if bits < 32:
        raise ValueError("Prime size must be at least 32 bits")
    while True:
        candidate = secrets.randbits(bits) | (1 << (bits - 1)) | 1
        if is_prime(candidate):
            return candidate


def extended_gcd(a, b):
    if b == 0:
        return a, 1, 0
    gcd, x1, y1 = extended_gcd(b, a % b)
    return gcd, y1, x1 - (a // b) * y1


def modular_inverse(value, modulus):
    gcd, x, _ = extended_gcd(value, modulus)
    if gcd != 1:
        raise ValueError("Modular inverse does not exist")
    return x % modulus


def generate_key_pair(bits=128):
    p = generate_prime(bits)
    q = generate_prime(bits)
    while q == p:
        q = generate_prime(bits)
    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537
    while gcd(e, phi) != 1:
        e += 2
    d = modular_inverse(e, phi)
    return {"public_key": {"e": e, "n": n}, "private_key": {"d": d, "n": n}}


def _digest_number(message, modulus):
    return int(sha256(message), 16) % modulus


def sign_message(message, private_key):
    digest = _digest_number(message, private_key["n"])
    return str(pow(digest, private_key["d"], private_key["n"]))


def verify_signature(message, signature, public_key):
    try:
        signature_number = int(signature)
        if signature_number < 0 or signature_number >= public_key["n"]:
            return False
        expected = _digest_number(message, public_key["n"])
        actual = pow(signature_number, public_key["e"], public_key["n"])
        return actual == expected
    except (TypeError, ValueError, KeyError):
        return False


def encrypt_text(message, public_key):
    modulus = public_key["n"]
    chunk_size = max(1, (modulus.bit_length() - 1) // 8)
    raw = message.encode("utf-8")
    encrypted = []
    for start in range(0, len(raw), chunk_size):
        chunk = raw[start:start + chunk_size]
        number = int.from_bytes(chunk, "big")
        encrypted.append(str(pow(number, public_key["e"], modulus)))
    return {"chunk_size": chunk_size, "chunks": encrypted}


def decrypt_text(ciphertext, private_key):
    modulus = private_key["n"]
    chunk_size = ciphertext["chunk_size"]
    chunks = ciphertext["chunks"]
    raw = bytearray()
    for index, item in enumerate(chunks):
        number = pow(int(item), private_key["d"], modulus)
        size = chunk_size
        if index == len(chunks) - 1:
            size = max(1, (number.bit_length() + 7) // 8)
        raw.extend(number.to_bytes(size, "big"))
    return bytes(raw).decode("utf-8")
