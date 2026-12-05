# Function to apply quantization in the image

# Importing the necessary libraries
import numpy as np

# Function to apply the Haar (first level)
def haar_2d_step_forward(input_matrix: np.ndarray) -> np.ndarray:

    # Transforming the rows
    even_columns = input_matrix[:, 0::2]
    odd_columns = input_matrix[:, 1::2]

    low_h = (even_columns + odd_columns) / np.sqrt(2.0)
    high_h = (even_columns - odd_columns) / np.sqrt(2.0)
    temp = np.hstack((low_h, high_h))

    # Transforming the columns
    even_rows = temp[0::2, :]
    odd_rows = temp[1::2, :]

    low_v = (even_rows + odd_rows) / np.sqrt(2)
    high_v = (even_rows - odd_rows) / np.sqrt(2)
    result_matrix = np.vstack((low_v, high_v))

    # Returning the final matrix
    return result_matrix

# Function to apply the reverse haar
def haar_2d_step_inverse(input_matrix: np.ndarray) -> np.ndarray:

    # Obtaining the halp dimensions
    half_height = input_matrix.shape[0] // 2
    half_width = input_matrix.shape[1] // 2
    
    # Reverting the vertical axis
    low_v = input_matrix[:half_height, :]
    high_v = input_matrix[half_height:, :]

    temp_matrix = np.empty_like(input_matrix)
    temp_matrix[0::2, :] = (low_v + high_v) / np.sqrt(2.0)
    temp_matrix[1::2, :] = (low_v - high_v) / np.sqrt(2.0)

    # Reverting the horizontal axis
    low_h = temp_matrix[:, :half_width]
    high_h = temp_matrix[:, half_width:]

    result_matrix = np.empty_like(temp_matrix)
    result_matrix[:, 0::2] = (low_h + high_h) / np.sqrt(2.0)
    result_matrix[:, 1::2] = (low_h - high_h) / np.sqrt(2.0)

    # Returning the final matrix
    return result_matrix

# Function to apply Haar transformation at multilevel
def haar_2d_forward(channel: np.ndarray, levels: int = 3) -> np.ndarray:

    # Checking if the channel matrix is valid
    if ((channel.ndim != 2) or (levels < 1)):
        raise ValueError()

    # Converting the matrix
    input_matrix = channel.astype(np.float64, copy = True)

    # Calculating the factor
    height = input_matrix.shape[0]
    width = input_matrix.shape[1]

    # Calculating the padded and factor
    factor = 2 ** levels
    padded_height = (factor - (height % factor)) % factor
    padded_width = (factor - (width % factor)) % factor

    # If the padded is greater than 0, we adjust it
    if ((padded_height > 0) or (padded_width > 0)):
        input_matrix = np.pad(input_matrix, ((0, padded_height), (0, padded_width)), mode = "edge")
    
    # Checking if the new matrix is valid
    padded_height = input_matrix.shape[0]
    padded_width = input_matrix.shape[1]
    if ((padded_height < factor) or (padded_width < factor)):
            raise ValueError("A matriz é muito pequena para a quantidade de níveis!")
    
    # Applying the haar function into the matrix
    result_matrix = input_matrix
    for level in range(0, levels):
        current_height = padded_height // (2 ** level)
        current_width = padded_width // (2 ** level)
        result_matrix[:current_height, :current_width] = haar_2d_step_forward(result_matrix[:current_height, :current_width])

    # Returning the final matrix
    return result_matrix

# Function to apply the haar 2d inverse transformation at multilevel
def haar_2d_inverse(coeffs: np.ndarray, levels: int, target_height: int, target_width: int) -> np.ndarray:

    # Checking if the matrix is valid
    if ((coeffs.ndim != 2) or (levels < 1)):
        raise ValueError("Dimensões de matriz ou levels inconsistentes!")

    # Converting the matrix
    input_matrix = coeffs.astype(np.float64, copy = True)

    # Calculating the paddeds and factor
    padded_height = coeffs.shape[0]
    padded_width = coeffs.shape[1]
    
    # Checking if the new matrix is valid
    factor = 2 ** levels
    if ((padded_height < factor) or (padded_width < factor) or (padded_height % factor != 0) or (padded_width % factor != 0)):
        raise ValueError("As dimensões da matriz devem ser múltiplos de 2**levels!")
    
    # Applying the haar function into the matrix
    result_matrix = input_matrix
    
    # The main loop to apply the inverse transformation
    for level in range(levels - 1, -1, -1):
        current_height = padded_height // (2 ** level)
        current_width = padded_width // (2 ** level)
        result_matrix[:current_height, :current_width] = haar_2d_step_inverse(result_matrix[:current_height, :current_width])

    # Returning the final matrix
    result_matrix = result_matrix[:target_height, :target_width]
    return result_matrix