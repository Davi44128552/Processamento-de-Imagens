# Importing the necessary libraries
import numpy as np
import struct

# Function to read the bmp file
def read_bmp_file(img_path: str) -> np.ndarray:

    # Reading the image
    with open(img_path, "rb") as img:
        header = img.read(54)

        # Checking if the image is a valid bmp format file
        if ((len(header) < 54) or (header[0:2] != b"BM")):
            raise ValueError("A imagem passada de entrada não é um arquivo bitmap válido!")

        # Extracting the image properties
        offset = struct.unpack("<I", header[10: 14])[0]
        height = struct.unpack("<i", header[22: 26])[0]
        width = struct.unpack("<i", header[18: 22])[0]
        bits_per_pixel = struct.unpack("<H", header[28: 30])[0]
        compression = struct.unpack("<I", header[30: 34])[0]

        # Checking if the file is valid for the program
        if not ((bits_per_pixel == 24) and (compression == 0)):
            raise ValueError("Apenas arquivos de bitmap 24 bits por pixel e sem compressão são aceitos!")

        # Aux variables
        top_down = height < 0
        abs_height = abs(height)
        row_size = width * 3
        padded_row_size = row_size + (4 - (row_size % 4)) % 4
        total_data_size = padded_row_size * abs_height

        # Reading the pixels groups
        img.seek(offset)
        raw_data = img.read(total_data_size)

    # Constructing the result matrix

    # Initial construction
    raw_data_vector = np.frombuffer(raw_data, dtype = np.uint8)
    raw_data_matrix = raw_data_vector.reshape(abs_height, padded_row_size)
    raw_data_matrix = raw_data_matrix[:, :row_size]
    raw_data_matrix = raw_data_matrix.reshape(abs_height, width, 3)

    # Setting the matrix from BGR to RGB
    final_matrix = raw_data_matrix[:, :, ::-1]

    # Checking if the original image height is greater than 0
    if (not top_down):
        # If it is, we invert the first axis
        final_matrix = final_matrix[::-1, :, :]

    # Converting the matrix to continuously reorder the bytes in memory
    final_matrix = np.ascontiguousarray(final_matrix)

    # Returning the result matrix
    return final_matrix

# Function to write in a bitmap imagem
def write_bmp_file(img_path: str, img_matrix: np.ndarray) -> None:

    # Checking if the matrix of the image is valid
    if not ((img_matrix.ndim == 3) and (img_matrix.shape[2] == 3)):
        raise ValueError("As dimensões da matriz de entrada não são válidas!")

    # Checking if the matriz type is uint8
    if (img_matrix.dtype != np.uint8):
        raise ValueError("O tipo da matriz de entrada deve ser uint8!")

    # Taking the matrix parameters
    height = img_matrix.shape[0]
    width = img_matrix.shape[1]

    # Calculating the file size
    row_size = width * 3
    padding = (4 - (row_size % 4)) % 4
    padded_row_size = row_size + padding
    img_size = padded_row_size * height
    file_size = 54 + img_size

    # Packing the headers
    file_header = struct.pack("<2sIHHI", b"BM", file_size, 0, 0, 54)
    dib_header = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, img_size, 2835, 2835, 0, 0)

    # Preparing the pixel block
    inverted_matrix = img_matrix[::-1, :, ::-1]
    result_matrix = inverted_matrix.reshape(height, row_size)

    if (padding > 0):
        zero_matrix = np.zeros((height, padding), dtype = np.uint8)
        result_matrix = np.hstack((result_matrix, zero_matrix))

    result_matrix = result_matrix.tobytes()

    # Writing the results in a file
    with open(img_path, "wb") as img:
        img.write(file_header)
        img.write(dib_header)
        img.write(result_matrix)
