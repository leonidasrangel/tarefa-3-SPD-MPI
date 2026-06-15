import numpy as np

def _replica_borda(img):
    return np.pad(img, pad_width=1, mode="edge")


def filtro_media_3x3(img):
    a = _replica_borda(img).astype(np.float64)

    soma = (a[0:-2, 0:-2] + a[0:-2, 1:-1] + a[0:-2, 2:] +
            a[1:-1, 0:-2] + a[1:-1, 1:-1] + a[1:-1, 2:] +
            a[2:,   0:-2] + a[2:,   1:-1] + a[2:,   2:])

    return np.rint(soma / 9.0).astype(img.dtype)

def filtro_mediana_3x3(img):
    a = _replica_borda(img)

    vizinhos = np.stack([
        a[0:-2, 0:-2], a[0:-2, 1:-1], a[0:-2, 2:],
        a[1:-1, 0:-2], a[1:-1, 1:-1], a[1:-1, 2:],
        a[2:,   0:-2], a[2:,   1:-1], a[2:,   2:],
    ], axis=0)

    mediana = np.median(vizinhos, axis=0)

    return mediana.astype(img.dtype)

FILTROS = {
    "media": filtro_media_3x3,
    "mediana": filtro_mediana_3x3,
}
