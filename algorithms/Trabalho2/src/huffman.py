# Importing the necessary libraries
import heapq
import numpy as np
from aux_functions.bits import BitWriter, BitReader

# Creating the class HuffmanNode to create a binary tree
class HuffmanNode:

    # Constructor
    def __init__(self, frequency: int, symbol: int | None = None, left = None, right = None):
        self.frequency = frequency
        self.symbol = symbol
        self.left = left
        self.right = right

    # Bool function to verify if the object frequency is lesser than other object
    def __lt__(self, other: "HuffmanNode") -> bool:
        return self.frequency < other.frequency


# Functions to apply the huffman algorithm itself

# Function to build frequency table
def build_frequency_table(symbols: np.ndarray | list[int]) -> dict[int, int]:

    # Extracting the unique symbols and their frequency
    values, counts = np.unique(symbols, return_counts = True)

    # Constructing the frequency table
    frequency_table = {}
    for symbol, count in zip(values, counts):
        frequency_table[int(symbol)] = int(count)

    # Returning the result dictionary
    return frequency_table

# Function to build the huffman tree
def build_huffman_tree(frequency_table: dict[int, int]) -> HuffmanNode | None:

    # Checking if the frequency table is empty
    if (len(frequency_table) == 0):
        return None

    # Converting the frequency table elements into a Huffman Node
    heap = []
    for symbol, frequency in frequency_table.items():
        node = HuffmanNode(frequency = frequency, symbol = symbol)
        heap.append(node)
    heapq.heapify(heap)

    # Loop to extract the nodes
    while (len(heap) > 1):
        first_node = heapq.heappop(heap)
        second_node = heapq.heappop(heap)

        # Creating the node
        frequency = first_node.frequency + second_node.frequency
        left_neighbor = first_node
        right_neighbor = second_node
        new_node = HuffmanNode(frequency = frequency, left = left_neighbor, right = right_neighbor)

        # Adding the node to heap
        heapq.heappush(heap, new_node)

    # Returning the last remaining node
    remaining_node = heapq.heappop(heap)
    return remaining_node

# Function to generate a code dictionary from the tree
def generate_codes(root: HuffmanNode | None) -> dict[int, tuple[int, int]]:

    # If the root is none, we simply return a empty dictionary
    if (root is None):
        return {}

    # Checking if there's only a single symbol
    if (root.symbol is not None):
        return {root.symbol: (0, 1)}

    # Depth First Search
    codes = {}

    def transverse(node: HuffmanNode, current_code: int, bit_length: int) -> None:

        # If we came to a leaf node, we stop it
        if (node.symbol is not None):
            codes[node.symbol] = (current_code, bit_length)
            return

        # Searching through the left
        if (node.left is not None):
            transverse(node.left, current_code << 1, bit_length + 1)

        # Searching throught the right
        if (node.right is not None):
            transverse(node.right, (current_code << 1) | 1, bit_length + 1)

    # Applying the transverse function starting in the root
    transverse(root, 0, 0)
    return codes

# Function to save the symbol sequence in the BitWriter
def huffman_encode(symbols: np.ndarray | list[int], codes: dict[int, tuple[int, int]], writer: BitWriter) -> None:

    # Converting the input symbols into a 1D list
    symbols_1D = np.asarray(symbols).ravel().tolist()

    # Writing each symbol to the bitstream
    for symbol in symbols_1D:
        code_int, bit_length = codes[symbol]
        writer.write_bits(code_int, bit_length)

# Function to decode the huffman code, reading the bits
def huffman_decode(reader: BitReader, root: HuffmanNode | None, num_symbols: int) -> list[int]:

    # Checking if the input is empty 
    if ((root is None) or (num_symbols <= 0)):
        return []

    # Checking if the tree have a single unique symbol
    if (root.symbol is not None):

        # If the condition is true, we read the bits 
        for i in range(0, num_symbols):
            reader.read_bit()

        # Returning the final list with the repeated symbols
        final_list = [root.symbol] * num_symbols
        return final_list

    # The general case, we transverse fro root to leaf for each symbol
    decoded_list = []
    for i in range(0, num_symbols):
        current_node = root
        while (current_node.symbol is None):
            # Reading the bit
            bit = reader.read_bit()
            if (bit == 0):
                # If the readed bit is 0, then we go to the left node
                current_node = current_node.left
            else:
                # Else, we go to the right node
                current_node = current_node.right
        decoded_list.append(current_node.symbol)

    # Returning the decoded list
    return decoded_list
