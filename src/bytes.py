LOAD_CONSTANT = 6
WRITE_MEMORY = 5
SIGN = 15
READ_MEMORY = 30

CONSTANT_BITS = 17
CONSTANT_MASK = (1 << CONSTANT_BITS) - 1
CONSTANT_SIGN_BIT = 1 << (CONSTANT_BITS - 1)

INSTRUCTION_SIZES = {
    LOAD_CONSTANT: 6,
    WRITE_MEMORY: 7,
    SIGN: 7,
    READ_MEMORY: 9,
}


def encode_load(a, b, c, d=0):
    """Упаковывает поля команды в байты."""
    if a == LOAD_CONSTANT:
        if not -CONSTANT_SIGN_BIT <= c < CONSTANT_SIGN_BIT:
            raise ValueError(f"константа вне диапазона: {c}")
        c &= CONSTANT_MASK
    if a == READ_MEMORY:
        f = a | (b | (c | d << 24) << 24) << 5
    else:
        f = a | (b | c << 24) << 5
    return f.to_bytes(INSTRUCTION_SIZES[a], "little")


def decode_constant(bits):
    """Читает знаковое значение из 17-битного поля константы."""
    value = bits & CONSTANT_MASK
    if value & CONSTANT_SIGN_BIT:
        return value - (CONSTANT_MASK + 1)
    return value


if __name__ == "__main__":
    print(encode_load(LOAD_CONSTANT, 545, 215).hex(" "))
    print(encode_load(WRITE_MEMORY, 276, 37).hex(" "))
    print(encode_load(SIGN, 263, 283).hex(" "))
    print(encode_load(READ_MEMORY, 711, 690, 26).hex(" "))
