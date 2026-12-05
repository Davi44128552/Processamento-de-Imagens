# Creating the classes to manipulate the image

# Bitwriter
class BitWriter:

    # Constructor
    def __init__(self):
        self.buffer = bytearray()
        self.current_byte: int = 0
        self.bit_count: int = 0

    # Function to write a bit
    def write_bit(self, bit: int) -> None:

        # Adding the bit in the class
        self.current_byte = (self.current_byte << 1) | (bit & 1)
        self.bit_count += 1

        # If the bit bucket is full, we add the current byte to the buffer
        if (self.bit_count == 8):
            self.buffer.append(self.current_byte)
            self.current_byte = 0
            self.bit_count = 0

    # Function to write more than 1 bit
    def write_bits(self, value: int, num_bits: int) -> None:

        # Writing the bits from the most to the least significant
        for i in range(num_bits - 1, -1, -1):
            self.write_bit((value >> i) & 1)

    # Function to get bytes
    def get_bytes(self) -> bytes:

        # Checking if the bucket is not empty
        if (self.bit_count > 0):

            # if it is true, we throw the byte to the left
            self.buffer.append(self.current_byte << (8 - self.bit_count))
            self.current_byte = 0
            self.bit_count = 0

        # Returning the bytes from the buffer
        return bytes(self.buffer)

# Class to read the bits
class BitReader:

    # Constructor
    def __init__(self, data: bytes):
        self.data = data
        self.byte_position = 0
        self.bit_position = 0

    # Function to read a single bit
    def read_bit(self) -> int:

        # Checking if the byte flow is over
        if (self.byte_position >= len(self.data)):
            raise EOFError("O fluxo de bits acabou!")

        # Taking the current bit
        bit = (self.data[self.byte_position] >> (7 - self.bit_position)) & 1
        self.bit_position += 1

        # Checking if the byte is full (if bit position is equal to 8)
        if (self.bit_position == 8):
            self.bit_position = 0
            self.byte_position += 1

        # Returning the value
        return bit

    # Function to read more than one bit
    def read_bits(self, num_bits: int) -> int:
        value = 0

        # Pushing the value in 1 position to the left and adding the next bit
        for i in range(0, num_bits):
            value = (value << 1) | self.read_bit()

        # Returning the result
        return value
