# Code to apply the RLE functions

# Importing the necessary libraries
import numpy as np

# Function to split the wavelet matrix
def split_ll(quantized: np.ndarray, levels: int) -> tuple[np.ndarray, np.ndarray]:

    # Checking if the matrix is valid
    if (quantized.ndim != 2):
        raise ValueError("As dimensões da matriz de entrada não são válidas!")

    # Checking if levels is invalid
    if (levels < 1):
        raise ValueError("O valor de levels deve ser maior ou igual a 1")

    # Calculating the matrix dimensions and factor
    height = quantized.shape[0]
    width = quantized.shape[1]
    factor = 2 ** levels

    # Checking if the dimensions are valid (again)
    if ((height % factor != 0) or (width % factor != 0)):
        raise ValueError("As dimensões da matriz de entrada devem ser multiplas de 2 ** levels!")

    # Taking the ll_band from the input matrix
    ll_height = height // factor
    ll_width = width // factor
    input_matrix = quantized.astype(np.int32, copy = True)
    ll_band = quantized[:ll_height, :ll_width]

    # Creating the chunk details list
    detail_chunks = []
    for level in range(levels - 1, -1, -1):
        current_height = height // (2 ** level)
        current_width = width // (2 ** level)
        half_height = current_height // 2
        half_width = current_width // 2

        # Taking the submatrices and converting it into 1d vector
        hl = quantized[:half_height, half_width:current_width].ravel()
        lh = quantized[half_height:current_height, :half_width].ravel()
        hh = quantized[half_height:current_height, half_width:current_width].ravel()

        # Adding the 3 vectors into the chunks list
        detail_chunks.append(hl)
        detail_chunks.append(lh)
        detail_chunks.append(hh)

    # Concatenating the detail chunks
    details = np.concatenate(detail_chunks).astype(np.int32)

    # Returning the final result
    final_tuple = (ll_band, details)
    return final_tuple

# Function to merge the tuple results from the split_ll function
def merge_ll(ll_band: np.ndarray, details: np.ndarray, levels: int) -> np.ndarray:

    # Checking the input parameters
    if (ll_band.ndim != 2):
        raise ValueError("As dimensões de ll_band estão incorretas!")
    if (details.ndim != 1):
        raise ValueError("As dimensões de details estão incorretas!")
    if (levels < 1):
        raise ValueError("O valor de levels deve ser maior ou igual a um!")

    # Calculating the initial parameters
    ll_height = ll_band.shape[0]
    ll_width = ll_band.shape[1]
    factor = 2 ** levels
    height = ll_height * factor
    width = ll_width * factor 

    # Checking if the details size is valid
    if (details.size != (height * width) - ll_band.size):
        raise ValueError("Os valores de details estão errados!")
    
    # Creating the quantized matrix
    quantized = np.zeros((height, width), dtype = np.int32)
    quantized[:ll_height, :ll_width] = ll_band

    # Loop to define the quantized matrix
    offset = 0
    for level in range(levels - 1, -1, -1):

        current_height = height // (2 ** level)
        current_width = width // (2 ** level)
        half_height = current_height // 2
        half_width = current_width // 2

        # Calculating the three submatrices
        size = half_height * half_width

        # HL
        quantized[:half_height, half_width:current_width] = details[offset : offset + size].reshape((half_height, half_width))
        offset += size

        # LH
        quantized[half_height:current_height, :half_width] = details[offset : offset + size].reshape((half_height, half_width))
        offset += size

        # HH
        quantized[half_height:current_height, half_width:current_width] = details[offset : offset + size].reshape((half_height, half_width))
        offset += size

    # Returning the final matrix (quantized)
    return quantized

# RLE function to encode zeros using pairs [0, count]
def rle_encode_zeros(data: np.ndarray | list[int], max_run: int = 255) -> list[int]:

    # Checking if max run is valid
    if (max_run < 1):
        raise ValueError("O valor de max_run deve ser igual ou maior que um")
    
    # Converting the input to a list
    values = np.asarray(data, dtype = np.int32).ravel().tolist()

    # Initializing some parameters
    encoded = []
    zero_count = 0

    # Loop to run through the coeffs, accumulating the consecutive zeros
    for value in values:
        if (value == 0):
            zero_count += 1
            if (zero_count == max_run):
                encoded.extend([0, zero_count])
                zero_count = 0
        else:
            if (zero_count > 0):
                encoded.extend([0, zero_count])
                zero_count = 0
            encoded.append(value)

    # If there are still zero_count remaining we extend the encoded
    if (zero_count > 0):
        encoded.extend([0, zero_count])

    # Returning the final list result (encoded)
    return encoded

# RLE function to DECODE the zeros
def rle_decode_zeros(encoded: list[int] | np.ndarray) -> np.ndarray:

    # Converting the list into array
    values = np.asarray(encoded, dtype = np.int32).ravel().tolist()

    # Initializing some parameters
    decoded = []
    i = 0
    n = len(values)

    # Loop to convert the input into a band matrix
    while (i < n):

        if (values[i] == 0):
            # Checking the RLE flow
            if (i + 1 >= n):
                raise ValueError("Fluxo RLE truncado após marcador 0!")
            
            count = values[i + 1]
            if (count < 1):
                # If the count is < 1, we raise an error
                raise ValueError("Count inválida do RLE!")
            decoded.extend([0] * count)
            i += 2
        
        else:
            decoded.append(values[i])
            i += 1

    # Returning the result from the main loop
    final_matrix = np.array(decoded, dtype = np.int32)
    return final_matrix