import struct


HEADER_LENGTH = 4


def pack_message(data: bytes) -> bytes:
    message_length = len(data)
    header = struct.pack("!I", message_length)
    return header + data


def unpack_from_buffer(buffer: bytes):
    messages = []
    offset = 0
    total_length = len(buffer)

    while total_length - offset >= HEADER_LENGTH:
        message_length = struct.unpack("!I", buffer[offset:offset + HEADER_LENGTH])[0]

        if total_length - offset - HEADER_LENGTH < message_length:
            break

        start = offset + HEADER_LENGTH
        end = start + message_length
        messages.append(buffer[start:end])
        offset = end

    remaining = buffer[offset:]
    return messages, remaining