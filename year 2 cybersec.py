import string

# ============================================================
# Enhanced 6×6 Fibonacci-XOR Playfair Cipher (E6FX-Playfair)
# ============================================================

ALPHABET = string.ascii_uppercase + "0123456789"
SIZE = 6
MOD = 36


# ---------------- VALIDATION ---------------- #

def validate_text(text, label):
    """
    Ensures that text contains only supported characters (A–Z, 0–9).
    """
    for ch in text:
        if ch not in ALPHABET:
            raise ValueError(
                f"Invalid character '{ch}' in {label}. "
                "Only A–Z and 0–9 are allowed."
            )


# ---------------- UTILITIES ---------------- #

def fibonacci_sequence(n):
    """
    Generates a Fibonacci sequence of length n starting with [0, 1].
    """
    if n <= 0:
        return []
    fib = [0, 1]
    while len(fib) < n:
        fib.append(fib[-1] + fib[-2])
    return fib[:n]


def build_playfair_matrix(key):
    """
    Builds a 6×6 Playfair matrix using the primary key (K1).
    """
    seen = []
    for ch in key:
        if ch in ALPHABET and ch not in seen:
            seen.append(ch)

    for ch in ALPHABET:
        if ch not in seen:
            seen.append(ch)

    return [seen[i:i + SIZE] for i in range(0, SIZE * SIZE, SIZE)]


def find_position(matrix, ch):
    """
    Finds the (row, column) position of a character in the matrix.
    """
    for r in range(SIZE):
        for c in range(SIZE):
            if matrix[r][c] == ch:
                return r, c
    raise ValueError("Character not found in matrix")


# ---------------- TEXT PREPARATION ---------------- #

def prepare_plaintext(text):
    """
    Prepares plaintext by forming digraphs and inserting filler 'X' where needed.
    """
    prepared = []
    i = 0

    while i < len(text):
        a = text[i]
        if i + 1 < len(text):
            b = text[i + 1]
            if a == b:
                prepared.extend([a, 'X'])
                i += 1
            else:
                prepared.extend([a, b])
                i += 2
        else:
            prepared.extend([a, 'X'])
            i += 1

    return "".join(prepared)




def remove_filler_x(text):
    """
    Removes only the trailing filler 'X' added during encryption.
    Avoids removing valid characters in alphanumeric plaintext.
    """
    if text.endswith('X'):
        return text[:-1]
    return text

# ---------------- PLAYFAIR CORE ---------------- #

def playfair_encrypt(text, matrix):
    """
    Performs classical Playfair encryption on prepared plaintext.
    """
    cipher = []

    for i in range(0, len(text), 2):
        a, b = text[i], text[i + 1]
        r1, c1 = find_position(matrix, a)
        r2, c2 = find_position(matrix, b)

        if r1 == r2:
            cipher.append(matrix[r1][(c1 + 1) % SIZE])
            cipher.append(matrix[r2][(c2 + 1) % SIZE])
        elif c1 == c2:
            cipher.append(matrix[(r1 + 1) % SIZE][c1])
            cipher.append(matrix[(r2 + 1) % SIZE][c2])
        else:
            cipher.append(matrix[r1][c2])
            cipher.append(matrix[r2][c1])

    return "".join(cipher)


def playfair_decrypt(text, matrix):
    """
    Performs classical Playfair decryption.
    """
    plain = []

    for i in range(0, len(text), 2):
        a, b = text[i], text[i + 1]
        r1, c1 = find_position(matrix, a)
        r2, c2 = find_position(matrix, b)

        if r1 == r2:
            plain.append(matrix[r1][(c1 - 1) % SIZE])
            plain.append(matrix[r2][(c2 - 1) % SIZE])
        elif c1 == c2:
            plain.append(matrix[(r1 - 1) % SIZE][c1])
            plain.append(matrix[(r2 - 1) % SIZE][c2])
        else:
            plain.append(matrix[r1][c2])
            plain.append(matrix[r2][c1])

    return "".join(plain)


# ---------------- ENHANCEMENT LAYER ---------------- #

def enhance_cipher(text, matrix, k2):
    fib = fibonacci_sequence(len(text))
    enhanced = []
    k2 = k2 & 0b111111  # 6-bit XOR key

    for i, ch in enumerate(text):
        r, c = find_position(matrix, ch)
        v = r * SIZE + c  # 0–35

        # XOR used ONLY to generate mask
        mask = (fib[i] ^ k2) % MOD

        v_prime = (v + mask) % MOD
        nr, nc = divmod(v_prime, SIZE)
        enhanced.append(matrix[nr][nc])

    return "".join(enhanced)



def reverse_enhancement(text, matrix, k2):
    fib = fibonacci_sequence(len(text))
    restored = []
    k2 = k2 & 0b111111

    for i, ch in enumerate(text):
        r, c = find_position(matrix, ch)
        v_prime = r * SIZE + c

        mask = (fib[i] ^ k2) % MOD
        v = (v_prime - mask) % MOD

        nr, nc = divmod(v, SIZE)
        restored.append(matrix[nr][nc])

    return "".join(restored)



# ---------------- MAIN PROGRAM ---------------- #
def interpret_plaintext(text):
    
    interpreted = []
    i = 0

    while i < len(text):
        # If X is between two identical letters, skip it
        if (
            i > 0 and
            i < len(text) - 1 and
            text[i] == 'X' and
            text[i - 1] == text[i + 1]
        ):
            i += 1
        else:
            interpreted.append(text[i])
            i += 1

    # Remove trailing X if it was padding
    if interpreted and interpreted[-1] == 'X':
        interpreted.pop()

    return "".join(interpreted)


def main():
    while True:
        print("\n--- Enhanced 6×6 Fibonacci-XOR Playfair Cipher ---")
        print("1. Encrypt")
        print("2. Decrypt")
        print("3. Exit")

        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                # --- START OF FIX ---
                raw_input = input("Enter plaintext (A–Z, 0–9 only): ")
                
                # This fixes the input immediately by removing spaces and capitalizing
                plaintext = raw_input.upper().replace(" ", "")
                
                if not plaintext:
                    print("Error: Input cannot be empty (or just spaces).")
                    continue
                # --- END OF FIX ---

                key = input("Enter primary key K1: ").strip().upper()
                k2 = int(input("Enter secondary numeric key K2: ").strip())

                # Now the validation checks the CLEANED text, so it won't crash
                validate_text(plaintext, "plaintext")
                validate_text(key, "primary key")

                matrix = build_playfair_matrix(key)
                prepared = prepare_plaintext(plaintext)
                pf_cipher = playfair_encrypt(prepared, matrix)
                final_cipher = enhance_cipher(pf_cipher, matrix, k2)

                print("\nEncrypted Ciphertext:", final_cipher)

            elif choice == "2":
                ciphertext = input("Enter ciphertext (A–Z, 0–9 only): ").strip().upper()
                key = input("Enter primary key K1: ").strip().upper()
                k2 = int(input("Enter secondary numeric key K2: ").strip())

                validate_text(ciphertext, "ciphertext")
                validate_text(key, "primary key")

                matrix = build_playfair_matrix(key)
                restored = reverse_enhancement(ciphertext, matrix, k2)
                decrypted = playfair_decrypt(restored, matrix)
                prepared_plaintext = decrypted
                interpreted_plaintext = interpret_plaintext(decrypted)
                print("\nDecrypted Plaintext (prepared):", prepared_plaintext)
                print("Interpreted Plaintext:", interpreted_plaintext)

                

            elif choice == "3":
                print("Exiting program.")
                break

            else:
                print("Invalid option. Please select 1, 2, or 3.")

        except Exception as e:
            print("\nERROR:", e)
            cont = input("Do you want to continue? (Y/N): ").strip().upper()
            if cont != "Y":
                break


if __name__ == "__main__":
    main()
    
