import struct
class ProtoBuf:
    VARINT, FIXED64, LENGTH, FIXED32 = 0, 1, 2, 5
    @staticmethod
    def encode_varint(value):
        result = b""
        while value > 0x7f:
            result += bytes([(value & 0x7f) | 0x80]); value >>= 7
        return result + bytes([value & 0x7f])
    @staticmethod
    def decode_varint(data, pos):
        result = 0; shift = 0
        while True:
            b = data[pos]; pos += 1
            result |= (b & 0x7f) << shift; shift += 7
            if not (b & 0x80): break
        return result, pos
    @staticmethod
    def encode_field(field_num, wire_type, value):
        tag = ProtoBuf.encode_varint((field_num << 3) | wire_type)
        if wire_type == ProtoBuf.VARINT: return tag + ProtoBuf.encode_varint(value)
        elif wire_type == ProtoBuf.LENGTH:
            if isinstance(value, str): value = value.encode("utf-8")
            return tag + ProtoBuf.encode_varint(len(value)) + value
        elif wire_type == ProtoBuf.FIXED32: return tag + struct.pack("<I", value)
        elif wire_type == ProtoBuf.FIXED64: return tag + struct.pack("<Q", value)
    @staticmethod
    def decode_message(data):
        fields = {}; pos = 0
        while pos < len(data):
            tag, pos = ProtoBuf.decode_varint(data, pos)
            field_num = tag >> 3; wire_type = tag & 0x07
            if wire_type == ProtoBuf.VARINT:
                value, pos = ProtoBuf.decode_varint(data, pos)
            elif wire_type == ProtoBuf.LENGTH:
                length, pos = ProtoBuf.decode_varint(data, pos)
                value = data[pos:pos+length]; pos += length
                try: value = value.decode("utf-8")
                except: pass
            elif wire_type == ProtoBuf.FIXED32:
                value = struct.unpack("<I", data[pos:pos+4])[0]; pos += 4
            elif wire_type == ProtoBuf.FIXED64:
                value = struct.unpack("<Q", data[pos:pos+8])[0]; pos += 8
            else: break
            fields[field_num] = value
        return fields
def demo():
    msg = b""
    msg += ProtoBuf.encode_field(1, ProtoBuf.VARINT, 42)
    msg += ProtoBuf.encode_field(2, ProtoBuf.LENGTH, "hello world")
    msg += ProtoBuf.encode_field(3, ProtoBuf.VARINT, 1)
    print(f"Encoded: {len(msg)} bytes: {msg.hex()}")
    decoded = ProtoBuf.decode_message(msg)
    print(f"Decoded: {decoded}")
if __name__ == "__main__": demo()\n