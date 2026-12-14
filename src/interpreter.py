import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile

from bytes import (
    INSTRUCTION_SIZES, LOAD_CONSTANT, READ_MEMORY, SIGN, WRITE_MEMORY,
    decode_constant,
)

MIN_ADDRESS = 0
MAX_ADDRESS = (1 << 24) - 1
OFFSET_MASK = (1 << 15) - 1


def sign(value):
    """Возвращает знак числа."""
    if value < 0:
        return -1
    if value > 0:
        return 1
    return 0


def parse_address_range(text):
    """Читает включительный диапазон адресов для дампа."""
    try:
        start, end = map(int, text.split(":"))
    except ValueError as error:
        raise argparse.ArgumentTypeError("формат: START:END") from error
    if not MIN_ADDRESS <= start <= end <= MAX_ADDRESS:
        raise argparse.ArgumentTypeError(
            f"ожидается 0 <= начало <= конец <= {MAX_ADDRESS}"
        )
    return start, end


def write_memory_dump(path, memory, addresses):
    """Записывает ячейки памяти из указанного диапазона в XML."""
    start, end = addresses
    stream = NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False
    )
    temporary_path = Path(stream.name)
    try:
        with stream:
            stream.write('<?xml version="1.0" encoding="utf-8"?>\n')
            stream.write("<memory>\n")
            for address in range(start, end + 1):
                value = memory.get(address, 0)
                stream.write(f'  <cell address="{address}">{value}</cell>\n')
            stream.write("</memory>\n")
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


parser = argparse.ArgumentParser(description="Интерпретатор УВМ, вариант 25")
parser.add_argument("program", type=Path, help="путь к двоичной программе")
parser.add_argument("dump", type=Path, help="путь к выходному XML-файлу")
parser.add_argument(
    "addresses",
    type=parse_address_range,
    metavar="START:END",
    help="диапазон адресов для дампа, включительно",
)
args = parser.parse_args()

try:
    data = args.program.read_bytes()
except OSError as error:
    parser.error(str(error))

offset = 0
memory = {}
for index in range(len(data)):
    memory[index] = data[index]
while offset < len(data):
    first_byte = memory[offset]
    opcode = first_byte & 0b11111
    size = INSTRUCTION_SIZES[opcode]
    command_bytes = []
    for i in range(offset, offset + size):
        command_bytes.append(memory[i])
    print(command_bytes)
    cmd = int.from_bytes(command_bytes, "little")
    field_c = cmd >> 29 & 0b111111111111111111111111
    if opcode == LOAD_CONSTANT:
        field_b = cmd >> 5 & 0b111111111111111111111111
        field_c = decode_constant(cmd >> 29)
        fields = (opcode, field_b, field_c)
        memory[field_b] = field_c
    elif opcode == WRITE_MEMORY:
        field_b = cmd >> 5 & 0b111111111111111111111111
        fields = (opcode, field_b, field_c)
        destination_address = memory.get(field_c, 0)
        value = memory.get(field_b, 0)
        memory[destination_address] = value
        print(memory[destination_address])
    elif opcode == SIGN:
        field_b = cmd >> 5 & 0b111111111111111111111111
        fields = (opcode, field_b, field_c)
        destination_address = memory.get(field_b, 0)
        value = memory.get(field_c, 0)
        memory[destination_address] = sign(value)
    elif opcode == READ_MEMORY:
        field_b = cmd >> 5 & 0b111111111111111111111111
        field_c = cmd >> 29 & 0b111111111111111111111111
        field_d = cmd >> 53 & OFFSET_MASK
        fields = (opcode, field_b, field_c, field_d)
        base_address = memory.get(field_b, 0)
        source_address = base_address + field_d
        value = memory.get(source_address, 0)
        memory[field_c] = value
        print(memory[field_c])

    print(fields)
    offset += size

try:
    write_memory_dump(args.dump, memory, args.addresses)
except OSError as error:
    parser.error(str(error))
