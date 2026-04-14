import cv2
import os
from PIL import Image

def save(folder, name, img):
    if not os.path.exists(folder):
        os.makedirs(folder)

    path = os.path.join(folder, name)
    cv2.imwrite(path, img)

def load_gray(path):
    img = Image.open(path).convert('L')  # escala de cinza
    w, h = img.size

    pixels = list(img.get_flattened_data())  # NOVO MÉTODO

    matrix = []
    for i in range(h):
        row = pixels[i*w:(i+1)*w]
        matrix.append(row)

    return matrix

def to_uint8(image):
    import numpy as np
    return np.array(image, dtype=np.uint8)

def gaussian_blur(image):
    h = len(image)
    w = len(image[0])

    kernel = [
        [1, 2, 1],
        [2, 4, 2],
        [1, 2, 1]
    ]

    output = [[0]*w for _ in range(h)]

    for i in range(1, h-1):
        for j in range(1, w-1):
            soma = 0
            for ki in range(3):
                for kj in range(3):
                    soma += image[i+ki-1][j+kj-1] * kernel[ki][kj]

            output[i][j] = int(soma / 16)

    return output

def divide_images(imgA, imgB):
    h = len(imgA)
    w = len(imgA[0])

    output = [[0]*w for _ in range(h)]

    for i in range(h):
        for j in range(w):
            if imgB[i][j] == 0:
                output[i][j] = 255
            else:
                val = (imgA[i][j] * 256) // imgB[i][j]
                output[i][j] = min(val, 255)

    return output

def resize(image, new_h, new_w):
    h = len(image)
    w = len(image[0])

    output = [[0]*new_w for _ in range(new_h)]

    for i in range(new_h):
        for j in range(new_w):
            orig_i = int(i * h / new_h)
            orig_j = int(j * w / new_w)
            output[i][j] = image[orig_i][orig_j]

    return output

def blend_images(imgA, imgB, alpha):
    h = len(imgA)
    w = len(imgA[0])

    output = [[0]*w for _ in range(h)]

    for i in range(h):
        for j in range(w):
            val = alpha * imgA[i][j] + (1 - alpha) * imgB[i][j]
            output[i][j] = int(val)

    return output

def gamma_correction(image, gamma):
    h = len(image)
    w = len(image[0])
    output = [[0]*w for _ in range(h)]

    for i in range(h):
        for j in range(w):
            norm = image[i][j] / 255.0
            corrected = pow(norm, 1/gamma)
            output[i][j] = int(corrected * 255)

    return output


def min_max(image):
    min_val = 255
    max_val = 0

    for row in image:
        for val in row:
            if val < min_val:
                min_val = val
            if val > max_val:
                max_val = val

    return min_val, max_val


def intervalo_100_200(image):
    min_val, max_val = min_max(image)

    h = len(image)
    w = len(image[0])
    output = [[0]*w for _ in range(h)]

    for i in range(h):
        for j in range(w):
            escala = (image[i][j] - min_val) / (max_val - min_val)
            output[i][j] = int(escala * 100 + 100)

    return output


def inverter_linhas_pares(image):
    h = len(image)
    w = len(image[0])
    output = [row[:] for row in image]

    for i in range(0, h, 2):
        for j in range(w):
            output[i][j] = image[i][w - j - 1]

    return output


def espelhar_metade(image):
    h = len(image)
    w = len(image[0])
    output = [row[:] for row in image]

    for i in range(h // 2):
        for j in range(w):
            output[h - i - 1][j] = image[i][j]

    return output


def espelho_vertical(image):
    h = len(image)
    w = len(image[0])
    output = [[0]*w for _ in range(h)]

    for i in range(h):
        for j in range(w):
            output[h - i - 1][j] = image[i][j]

    return output


def quantize(image, levels):
    h = len(image)
    w = len(image[0])
    output = [[0]*w for _ in range(h)]
    factor = 256 // levels

    for i in range(h):
        for j in range(w):
            output[i][j] = (image[i][j] // factor) * factor

    return output


def create_empty_like(image):
    h = len(image)
    w = len(image[0])
    return [[0]*w for _ in range(h)]


gray = load_gray('IMG 1.jpg')

# Q1
blur = gaussian_blur(gray)
sketch = divide_images(gray, blur)
save("Q1", "esboco_lapis.jpg", to_uint8(sketch))

# Q2
for g in [0.5, 1.0, 1.5, 2.0, 3.0]:
    img_gamma = gamma_correction(gray, g)
    save("Q2", f"gamma_{g}.jpg", to_uint8(img_gamma))

# Q3
imgA = load_gray('IMG 2.jpg')
imgB = load_gray('IMG 3.jpg')

imgB = resize(imgB, len(imgA), len(imgA[0]))

save("Q3", "0.2.jpg", to_uint8(blend_images(imgA, imgB, 0.2)))
save("Q3", "0.5.jpg", to_uint8(blend_images(imgA, imgB, 0.5)))
save("Q3", "0.8.jpg", to_uint8(blend_images(imgA, imgB, 0.8)))

# Q4
save("Q4", "negativo.jpg", to_uint8([[255 - p for p in row] for row in gray]))
save("Q4", "intervalo.jpg", to_uint8(intervalo_100_200(gray)))
save("Q4", "linhas_pares.jpg", to_uint8(inverter_linhas_pares(gray)))
save("Q4", "espelho_metade.jpg", to_uint8(espelhar_metade(gray)))
save("Q4", "espelho_vertical.jpg", to_uint8(espelho_vertical(gray)))

# Q5 (MOSAICO)
h = len(gray)
w = len(gray[0])

tile_h = h // 4
tile_w = w // 4

blocks = []
for i in range(4):
    for j in range(4):
        bloco = [row[j*tile_w:(j+1)*tile_w] for row in gray[i*tile_h:(i+1)*tile_h]]
        blocks.append(bloco)

order = [
    [6, 11, 13, 3],
    [8, 16, 1, 9],
    [12, 14, 2, 7],
    [4, 15, 10, 5]
]

mosaic = create_empty_like(gray)

for i in range(4):
    for j in range(4):
        bloco = blocks[order[i][j]-1]
        for y in range(tile_h):
            for x in range(tile_w):
                mosaic[i*tile_h+y][j*tile_w+x] = bloco[y][x]

save("Q5", "mosaico.jpg", to_uint8(mosaic))

# Q6
for l in [256, 64, 32, 16, 8, 4, 2]:
    save("Q6", f"{l}.jpg", to_uint8(quantize(gray, l)))

print("Imagens salvas!")