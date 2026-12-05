# File to apply the quantization

# Importing the necessary libraries
import numpy as np

# Function to construct the matrix using quantization (Delta)
def build_step_map(shape: tuple[int, int], levels: int, quality: int, is_chroma: bool = False) -> np.ndarray:

    # Checking if the input variables are valid
    if (not (1 <= quality <= 100)):
        raise ValueError("O valor da qualidade deve estar entre 1 e 100 (com ambos inclusos)")
    if (levels < 1):
        raise ValueError("O valor de levels deve ser >= 1")

    # Calculating the factor value and checking if its valid
    height = shape[0]
    width = shape[1]
    factor = 2 ** levels

    if ((height % factor != 0) or (width % factor != 0)):
        raise ValueError("As dimensões da matriz devem ser múltiplos de 2**levels")

    # Calculating the step map
    base_step = max(1.0, ((100.0 - quality) / 10.0) ** 1.5)
    if (is_chroma == True):
        base_step *= 1.5
    step_map = np.ones((height, width), dtype = np.float64)

    # Filling in the steps of the detail sub-bands for each level
    for level in range(0, levels):
        current_height = height // (2 ** level)
        current_width = width // (2 ** level)
        half_height = current_height // 2
        half_width = current_width // 2

        level_step = base_step * (1.25 ** (levels - 1 - level))

        # HLL
        step_map[:half_height, half_width:current_width] = level_step
        step_map[half_height:current_height, :half_width] = level_step

        # HH
        step_map[half_height:current_height, half_width:current_width] = level_step * 1.25

    # Calculating the final LL
    ll_height = height // factor
    ll_width = width // factor
    
    # Calculating the final values in the matrix
    step_map[:ll_height, :ll_width] = 1.0

    # Returning the final amtrix
    return step_map

# Function to quantize_wavelet
def quantize_wavelet(coeffs: np.ndarray, levels: int, quality: int =  75, is_chroma: bool = False) -> np.ndarray:

    # Checking if the matrix is valid
    if (coeffs.ndim != 2):
        raise ValueError("As dimensões da matriz são inválidas")

    # Taking the height and width
    height = coeffs.shape[0]
    width = coeffs.shape[1]
    
    # Taking the step map
    step_map = build_step_map((height, width), levels, quality, is_chroma)

    # Quantizing the coefficients
    quantized = np.round(coeffs / step_map).astype(np.int32)

    # Calculating the final LL dimensions
    factor = 2 ** levels
    ll_height = height // factor
    ll_width = width // factor

    # Creating the boolean mask in the details
    detail_mask = np.ones((height, width), dtype = bool)
    detail_mask[:ll_height, :ll_width] = False

    # Creating the dead zone mask 
    dead_zone_mask = detail_mask & (np.abs(coeffs) < 0.8 * step_map)

    # Reseting the quantized matrix in the dead zone mask positions
    quantized[dead_zone_mask] = 0

    # Returning the result matrix
    return quantized

# Function to apply the reverse: Dequantizing wavelet
def dequantize_wavelet(quantized: np.ndarray, levels: int, quality: int = 75, is_chroma: bool = False) -> np.ndarray:

    # Checking if the matrix is valid
    if (quantized.ndim != 2):
        raise ValueError("As dimensões da matriz de entrada não são válidas!")

    # Obtaining the step_map via build_step_map function
    step_map = build_step_map(quantized.shape, levels, quality, is_chroma)
    step_map = step_map.astype(np.float64)

    # Calculating the dequantized wavelet by multiplying the quantized matrix by the step map matrix
    input_matrix = quantized.astype(np.float64)
    dequantized_matrix = input_matrix * step_map

    # Returning the result matrix
    return dequantized_matrix