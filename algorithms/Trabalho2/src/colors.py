# Function to do the colors transformations

# Importing the necessary libraries
import numpy as np

# Function to convert RGB to YCbCr
def convert_rgb_ycbcr(img_matrix: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:

    # Checking if the matrix dimensions are not valid
    if ((img_matrix.ndim != 3) or (img_matrix.shape[2] != 3)):
        raise ValueError("As dimensões da matriz de entrada são inválidas!")

    # Converting the input matrix
    input_matrix = img_matrix.astype(np.float64)

    # Separanting the channels
    R = input_matrix[:, :, 0]
    G = input_matrix[:, :, 1]
    B = input_matrix[:, :, 2]

    # Calculating the YCbCr values
    Y_matrix = 0.299 * R + 0.587 * G + 0.114 * B
    Cb_matrix = -0.168736 * R - 0.331264 * G + 0.5 * B + 128.0
    Cr_matrix = 0.5 * R - 0.418688 * G - 0.081312 * B + 128.0

    # Creating the result tuple
    final_result = (Y_matrix, Cb_matrix, Cr_matrix)

    # Returning the final result
    return final_result

# Function to convert YCbCr to RGB
def convert_ycbcr_rgb(matrices_tuple: tuple[np.ndarray, np.ndarray, np.ndarray]) -> np.ndarray:

    # Separating the "channels"
    Y_matrix = matrices_tuple[0]
    Cb_matrix = matrices_tuple[1]
    Cr_matrix = matrices_tuple[2]

    # Calculating the RGB values
    R = Y_matrix + 1.402 * (Cr_matrix - 128.0)
    G = Y_matrix - 0.344136 * (Cb_matrix - 128.0) - 0.714136 * (Cr_matrix - 128.0)
    B = Y_matrix + 1.772 * (Cb_matrix - 128.0)

    # Merging the matrices
    final_matrix = np.dstack((R, G, B))
    final_matrix = np.clip(np.round(final_matrix), 0, 255)

    # Converting and returning the matrix
    final_matrix = final_matrix.astype(np.uint8)
    return final_matrix

# Function to reduce the channel in the half
def downsample_420(channel: np.ndarray) -> np.ndarray:

    # Checking if the input matrix is valid
    if (channel.ndim != 2):
        raise ValueError("O formato da matrix é inválido!")
    
    # Converting the matrix
    input_matrix = channel.astype(np.float64)

    # Taking the matrix dimensions
    height = input_matrix.shape[0]
    width = input_matrix.shape[1]

    # Defining the padding
    height_padding = height % 2
    width_padding = width % 2

    # Resizing the input matrix if necessary
    if ((height_padding > 0) or (width_padding > 0)):
        input_matrix = np.pad(input_matrix, ((0, height_padding), (0, width_padding)), mode = 'edge')

    # Taking the new dimension values
    height_padding = input_matrix.shape[0]
    width_padding = input_matrix.shape[1]
    
    # Calculating the mean for each block
    blocks = input_matrix.reshape(height_padding // 2, 2, width_padding // 2, 2)
    final_matrix = blocks.mean(axis = (1, 3))

    # Returning the result matrix
    return final_matrix

# Function to reconstruct the channel to targets height and width
def upsample_420(channel: np.ndarray, target_height: int, target_width: int) -> np.ndarray:

    # Checking if the channel is valid
    if (channel.ndim != 2):
        raise ValueError("O formato da matriz de entrada é inválido!")

    # Changing the rows and columns
    expanded_matrix = np.repeat(channel, 2, axis = 0)
    expanded_matrix = np.repeat(expanded_matrix, 2, axis = 1)

    # Generating the final matrix
    final_matrix = expanded_matrix[:target_height, :target_width]
    return final_matrix
