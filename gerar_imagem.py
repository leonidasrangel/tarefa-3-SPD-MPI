import argparse
import numpy as np

def gerar(altura, largura, fracao_ruido, semente):
    rng = np.random.default_rng(semente)
    linha = np.linspace(0, 255, largura, dtype=np.float64)
    img = np.tile(linha, (altura, 1))

    yy, xx = np.mgrid[0:altura, 0:largura]
    for _ in range(8):
        cy = rng.integers(0, altura)
        cx = rng.integers(0, largura)
        raio = rng.integers(min(altura, largura) // 20, min(altura, largura) // 6)
        cor = rng.integers(0, 256)
        dentro = (yy - cy) ** 2 + (xx - cx) ** 2 <= raio ** 2
        img[dentro] = cor

    img = img.astype(np.uint8)

    mascara = rng.random((altura, largura)) < fracao_ruido
    sal = rng.random((altura, largura)) < 0.5
    img[mascara & sal] = 255
    img[mascara & ~sal] = 0

    return img

def salvar_imagem(img, caminho):
    try:
        import cv2
        cv2.imwrite(caminho, img)
        print(f"Imagem salva em {caminho} ({img.shape[0]}x{img.shape[1]}, via OpenCV)")
        return
    except ImportError:
        pass
    try:
        from PIL import Image
        Image.fromarray(img).save(caminho)
        print(f"Imagem salva em {caminho} ({img.shape[0]}x{img.shape[1]}, via PIL)")
        return
    except ImportError:
        pass
    caminho_npy = caminho.rsplit(".", 1)[0] + ".npy"
    import numpy as np
    np.save(caminho_npy, img)
    print(f"cv2 e PIL nao instalados; salvo como {caminho_npy} (instale opencv-python)")

def main():
    p = argparse.ArgumentParser(description="Gera a imagem de teste em escala de cinza.")
    p.add_argument("--altura", type=int, default=3000)
    p.add_argument("--largura", type=int, default=3000)
    p.add_argument("--ruido", type=float, default=0.05)
    p.add_argument("--semente", type=int, default=42)
    p.add_argument("--saida", type=str, default="imagem.png")
    args = p.parse_args()

    img = gerar(args.altura, args.largura, args.ruido, args.semente)
    salvar_imagem(img, args.saida)

if __name__ == "__main__":
    main()
