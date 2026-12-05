import numpy as np

# Code to implement lossless predictive coding

# Function to generate the residual matrix 
def predictive_encode(channel: np.ndarray) -> np.ndarray:

    # Checking if the image dimensions are valid
    if (channel.ndim != 2):
        raise ValueError("A matriz do canal deve ser uma matriz 2D")

    # Converting the matrix to avoid underflow errors
    input_matrix = channel.astype(np.int32)

    # Creating the prediction matrix
    prediction_matrix = np.zeros_like(input_matrix)
    prediction_matrix[:, 1:] = input_matrix[:, :-1]
    prediction_matrix[1:, 0] = input_matrix[:-1, 0]

    # Calculating the residual
    residual_matrix = input_matrix - prediction_matrix

    # Returning the matrix
    return residual_matrix

# Function to generate the reconstructed matrix
def predictive_decode(residuals: np.ndarray) -> np.ndarray:

    # Checking if the image dimensions are valid
    if (residuals.ndim != 2):
        raise ValueError("A matriz residual deve ser uma matriz 2D!")

    # Creating the reconstructed matrix 
    reconstructed_matrix = residuals.astype(np.int32, copy = True)
    
    # Reconstructing the first column
    reconstructed_matrix[:, 0] = np.cumsum(reconstructed_matrix[:, 0], axis = 0, dtype = np.int32)
    
    # Reconstructing all rows
    reconstructed_matrix = np.cumsum(reconstructed_matrix, axis = 1, dtype = np.int32)

    # Returning the reconstructed matrix
    return reconstructed_matrix