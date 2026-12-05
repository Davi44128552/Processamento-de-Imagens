# Code to create the compressed file format

# Importing the necessary libraries
import struct
import numpy as np
from aux_functions.bits import BitWriter, BitReader
from predictive import predictive_decode, predictive_encode
from huffman import *
from colors import *
from wavelets import *
from quantization import *
from rle import *

# Defining the global variables
MAGIC_NUMBER = b"CIMG"
MODE_LOSSLESS = 0
MODE_LOSSY = 1
MODE_LOSSY_ONLY = 2

# Function to pack the frequency tables
def _pack_frequency_tables(frequency_tables: list[dict[int, int]]) -> bytearray:
    buffers = bytearray()
    for frequency_table in frequency_tables:
        buffers.extend(struct.pack(">H", len(frequency_table)))
        for symbol, count in sorted(frequency_table.items()):
            buffers.extend(struct.pack(">hI", symbol, count))
    return buffers

# Function to read the frequency tables
def _read_frequency_tables(img, num_tables: int) -> list:
    trees = []
    for i in range(0, num_tables):
        entries_bytes = img.read(2)
        (num_entries,) = struct.unpack(">H", entries_bytes)

        freq_table = {}
        for j in range(0, num_entries):
            pair_bytes = img.read(6)
            symbol, count = struct.unpack(">hI", pair_bytes)
            freq_table[symbol] = count
        trees.append(build_huffman_tree(freq_table))
    return trees

# Function to calculate the ll shape
def _calculate_ll_shape(channel_h: int, channel_w: int, levels: int = 1) -> tuple[int, int]:
    factor = 2 ** levels
    padded_height = ((channel_h + factor - 1) // factor) * factor
    padded_width = ((channel_w + factor - 1) // factor) * factor
    final_result = (padded_height // factor, padded_width // factor)
    return final_result

# Function to save the compressed image
def save_compressed_image(output_path: str, img_matrix: np.ndarray, mode: int = MODE_LOSSLESS, quality: int = 75, levels: int = 3) -> None:

    # Checking if the input matrix is valid
    if ((img_matrix.ndim != 3) or (img_matrix.shape[2] != 3)):
        raise ValueError("A matriz deve ter 3 dimensões e a terceira deve ser formada por 3 canais (RGB)")

    # Checking if the matrix type is valid
    if (img_matrix.dtype != np.uint8):
        raise ValueError("O tipo da matriz de entrada deve ser unsigned int 8!")

    # Checking if the mode is correct
    if (mode not in (MODE_LOSSLESS, MODE_LOSSY, MODE_LOSSY_ONLY)):
        raise ValueError(f"Modo de compressão não suportado: {mode}")

    # Extracting the image/matrix variables
    height = img_matrix.shape[0]
    width = img_matrix.shape[1]

    # Creating the cimg header
    header = struct.pack(">4sBII", MAGIC_NUMBER, mode, height, width)
    writer = BitWriter()

    # if we apply the mode lossless

    if (mode == MODE_LOSSLESS):
        # Function variables
        frequency_tables = []
        
        # Image loop
        for i in range(0, 3):

            # Constructing the frequency tables
            residuals = predictive_encode(img_matrix[:, :, i])
            frequency_table = build_frequency_table(residuals)
            frequency_tables.append(frequency_table)

            # Constructing te huffman tree and compresing the image
            tree = build_huffman_tree(frequency_table)
            codes = generate_codes(tree)
            huffman_encode(residuals, codes, writer)

        # Packing the color channels
        buffers = _pack_frequency_tables(frequency_tables)

        # Writing in disk
        payload = writer.get_bytes()
        with open(output_path, "wb") as img:
            img.write(header)
            img.write(buffers)
            img.write(payload)

    # else if we apply the mode_lossy
    elif (mode == MODE_LOSSY):

        # Checking if the lossy parameters are valid
        if not (1 <= quality <= 100):
            raise ValueError("A qualidade definida na entrada deve estar entre 1 e 100!")
        if not (1 <= levels <= 6):
            raise ValueError("O valor de levels deve ser algo entre 1 e 6!")

        # Converting the RGB image into YCbCr
        Y, Cb, Cr = convert_rgb_ycbcr(img_matrix)
        Cb_sub = downsample_420(Cb)
        Cr_sub = downsample_420(Cr)

        # Applying the transformation Haar 2D -> Quantization -> Split LL/Details -> DPCM (LL) & RLE
        ll_streams = []
        rle_streams = []

        loop_list = [(Y, False), (Cb_sub, True), (Cr_sub, True)]
        for canal, is_chroma in loop_list:
            coeffs = haar_2d_forward(canal, levels)
            quantized = quantize_wavelet(coeffs, levels, quality, is_chroma)
            ll_band, details = split_ll(quantized, levels)
            ll_streams.append(predictive_encode(ll_band))
            rle_streams.append(rle_encode_zeros(details))

        # Building the 2 shared huffman tables
            # LL
        stream_list = []
        for stream in ll_streams:
            stream_list.append(stream.ravel())
        all_ll = np.concatenate(stream_list)
        ll_frequency = build_frequency_table(all_ll)
        ll_codes = generate_codes(build_huffman_tree(ll_frequency))

            # RLE
        all_rle = rle_streams[0] + rle_streams[1] + rle_streams[2]
        rle_frequency = build_frequency_table(all_rle)
        rle_codes = generate_codes(build_huffman_tree(rle_frequency))

        # Writing the bits in the order LL, RLE
        for ll_stream in ll_streams:
            huffman_encode(ll_stream, ll_codes, writer)
        for rle_stream in rle_streams:
            huffman_encode(rle_stream, rle_codes, writer)

        # Packing the lossy metadata, the frequency tables and payload
        lossy_meta = struct.pack(">BBIII", levels, quality, len(rle_streams[0]), len(rle_streams[1]), len(rle_streams[2]))
        buffers = _pack_frequency_tables([ll_frequency, rle_frequency])
        payload = writer.get_bytes()

        # Writing and saving the image
        with open(output_path, "wb") as img:
            img.write(header)
            img.write(lossy_meta)
            img.write(buffers)
            img.write(payload)

    elif (mode == MODE_LOSSY_ONLY):

        # Checking if the lossy parameters are valid
        if not (1 <= quality <= 100):
            raise ValueError("A qualidade definida na entrada deve estar entre 1 e 100!")
        if not (1 <= levels <= 6):
            raise ValueError("O valor de levels deve ser algo entre 1 e 6!")

        # Converting the RGB image into YCbCr
        Y, Cb, Cr = convert_rgb_ycbcr(img_matrix)
        Cb_sub = downsample_420(Cb)
        Cr_sub = downsample_420(Cr)

        # Applying the transformation Haar 2D -> Quantization -> Split LL/Details
        ll_streams = []
        detail_streams = []

        loop_list = [(Y, False), (Cb_sub, True), (Cr_sub, True)]
        for canal, is_chroma in loop_list:
            coeffs = haar_2d_forward(canal, levels)
            quantized = quantize_wavelet(coeffs, levels, quality, is_chroma)
            ll_band, details = split_ll(quantized, levels)
            ll_streams.append(ll_band)
            detail_streams.append(details)

        # Packing the LL bands without DPCM or Huffman
        ll_bytes = bytearray()
        for ll_band in ll_streams:
            ll_bytes.extend(ll_band.astype(">i2").tobytes())

        # Writing the details in width bits
        meta_params = [levels, quality]
        for details in detail_streams:
            if (details.size > 0):
                min_val = int(details.min())
                max_val = int(details.max())
                num_bits = int(max_val - min_val).bit_length()
            else:
                min_val = 0
                num_bits = 0

            meta_params.extend([min_val, num_bits])

            if (num_bits > 0):
                for val in (details - min_val).tolist():
                    writer.write_bits(val, num_bits)

        # Packing the metadata and payload
        lossy_only_meta = struct.pack(">BBhBhBhB", *meta_params)
        payload = writer.get_bytes()

        # Writing and saving the image
        with open(output_path, "wb") as img:
            img.write(header)
            img.write(lossy_only_meta)
            img.write(ll_bytes)
            img.write(payload)
        
# Function to read cimg images
def load_compressed_image(input_path: str) -> np.ndarray:

    # Opening the file
    with open(input_path, "rb") as img:

        # Taking header
        header = img.read(13)

        # Checking if the header is valid
        if (len(header) < 13):
            raise ValueError("Cabeçalho inválido ou arquivo truncado!")

        # Taking the variables from the image
        magic, mode, height, width = struct.unpack(">4sBII", header)

        # Checking if the magic isn't valid
        if (magic != MAGIC_NUMBER):
            raise ValueError(f"Assinatura inválida: esperado {MAGIC_NUMBER!r}, recebido {magic!r}")

        # Checking if the mode isn't valid
        if (mode not in (MODE_LOSSLESS, MODE_LOSSY, MODE_LOSSY_ONLY)):
            raise ValueError(f"Modo de compressão não suportado: {mode}")

        if (mode == MODE_LOSSLESS):
        # Constructing the frequency tables and the huffman tree
            trees = _read_frequency_tables(img, 3)
            payload = img.read()
            reader = BitReader(payload)
            channels = []

            # Reconstructing the image matrix
            for i in range(0, 3):
                huffman_decode_list = huffman_decode(reader, trees[i], height * width)
                residuals = np.array(huffman_decode_list, dtype = np.int32).reshape((height, width))
                predictive_decode_array = predictive_decode(residuals)
                channels.append(predictive_decode_array)

            # Merging the channels
            img_reconstructed = np.stack(channels, axis = -1)

            # Returning the final result
            final_matrix = np.clip(img_reconstructed, 0, 255)
            return final_matrix.astype(np.uint8)

        # Loading the image in the lossy mode
        elif (mode == MODE_LOSSY):

            # Reading the lossy metadata
            meta_bytes = img.read(14)
            if (len(meta_bytes) < 14):
                raise ValueError("Arquivo truncado ao ler metadados!")
            levels, quality, rle_len_y, rle_len_cb, rle_len_cr = struct.unpack(">BBIII", meta_bytes)

            # Reading the huffman trees
            ll_tree, rle_tree = _read_frequency_tables(img, 2)
            payload = img.read()
            reader = BitReader(payload)
            
            # Channel dimensions
            sub_height = (height + 1) // 2
            sub_width = (width + 1) // 2
            channels_specifications = [(height, width, False, rle_len_y), (sub_height, sub_width, True, rle_len_cb), (sub_height, sub_width, True, rle_len_cr)]

            # Decoding the 3 LLs bands
            ll_bands = []
            for ch_height, ch_width, _, _ in channels_specifications:
                ll_height, ll_width = _calculate_ll_shape(ch_height, ch_width, levels)
                ll_1d = huffman_decode(reader, ll_tree, ll_height * ll_width)
                ll_res = np.array(ll_1d, dtype = np.int32).reshape((ll_height, ll_width))
                ll_bands.append(predictive_decode(ll_res))

            # Decoding the 3 RLE details
            details = []
            for _, _, _, rle_len in channels_specifications:
                rle_syms = huffman_decode(reader, rle_tree, rle_len)
                details.append(rle_decode_zeros(rle_syms))

            # Merging the wavelets -> dequantizing and inverse haar for each channel
            reconstructed_channels = []
            for i, (ch_h, ch_w, is_chroma, _) in enumerate(channels_specifications):
                quantized = merge_ll(ll_bands[i], details[i], levels)
                coeffs = dequantize_wavelet(quantized, levels, quality, is_chroma)
                reconstructed_ch = haar_2d_inverse(coeffs, levels, target_height = ch_h, target_width = ch_w)
                reconstructed_channels.append(reconstructed_ch)

            # Converting the image to RGB
            Y_reconstructed = reconstructed_channels[0]
            Cb_reconstructed = upsample_420(reconstructed_channels[1], height, width)
            Cr_reconstructed = upsample_420(reconstructed_channels[2], height, width)

            # Returning the final result
            final_matrix = convert_ycbcr_rgb((Y_reconstructed, Cb_reconstructed, Cr_reconstructed))
            return final_matrix

        # Loading the image in the lossy only mode
        elif (mode == MODE_LOSSY_ONLY):

            # Reading the lossy-only metadata
            meta_bytes = img.read(11)
            if (len(meta_bytes) < 11):
                raise ValueError("Arquivo truncado ao ler metadados!")
            levels, quality, min_y, bits_y, min_cb, bits_cb, min_cr, bits_cr = struct.unpack(">BBhBhBhB", meta_bytes)

            # Channel dimensions
            sub_height = (height + 1) // 2
            sub_width = (width + 1) // 2
            channels_specifications = [
                (height, width, False, min_y, bits_y),
                (sub_height, sub_width, True, min_cb, bits_cb),
                (sub_height, sub_width, True, min_cr, bits_cr),
            ]

            # Reading the 3 raw LL bands
            ll_bands = []
            detail_counts = []
            factor = 2 ** levels
            for ch_height, ch_width, _, _, _ in channels_specifications:
                ll_height, ll_width = _calculate_ll_shape(ch_height, ch_width, levels)
                num_ll = ll_height * ll_width
                raw_ll = img.read(num_ll * 2)
                if (len(raw_ll) < num_ll * 2):
                    raise ValueError("Arquivo truncado ao ler sub-banda LL!")
                ll_band = np.frombuffer(raw_ll, dtype = ">i2").astype(np.int32).reshape((ll_height, ll_width))
                ll_bands.append(ll_band)
                detail_counts.append((ll_height * factor) * (ll_width * factor) - num_ll)

            # Reading the width details
            payload = img.read()
            reader = BitReader(payload)

            details = []
            for i, (_, _, _, min_val, num_bits) in enumerate(channels_specifications):
                count = detail_counts[i]
                if (num_bits == 0):
                    details.append(np.full(count, min_val, dtype = np.int32))
                else:
                    det_list = [reader.read_bits(num_bits) + min_val for _ in range(count)]
                    details.append(np.array(det_list, dtype = np.int32))

            # Merging the wavelets -> dequantizing and inverse haar for each channel
            reconstructed_channels = []
            for i, (ch_h, ch_w, is_chroma, _, _) in enumerate(channels_specifications):
                quantized = merge_ll(ll_bands[i], details[i], levels)
                coeffs = dequantize_wavelet(quantized, levels, quality, is_chroma)
                reconstructed_ch = haar_2d_inverse(coeffs, levels, target_height = ch_h, target_width = ch_w)
                reconstructed_channels.append(reconstructed_ch)

            # Converting the image to RGB
            Y_reconstructed = reconstructed_channels[0]
            Cb_reconstructed = upsample_420(reconstructed_channels[1], height, width)
            Cr_reconstructed = upsample_420(reconstructed_channels[2], height, width)

            # Returning the final result
            final_matrix = convert_ycbcr_rgb((Y_reconstructed, Cb_reconstructed, Cr_reconstructed))
            return final_matrix