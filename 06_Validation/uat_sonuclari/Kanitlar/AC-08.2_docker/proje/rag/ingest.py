"""Klasördeki belgeleri yükler, parçalar, embed eder ve vektör deposuna yazar."""
import argparse

from rag import components


def main():
    ayrac = argparse.ArgumentParser(description="Belgeleri indeksler")
    ayrac.add_argument("klasor", help="Belgelerin bulunduğu klasör")
    args = ayrac.parse_args()

    cfg = components.config_oku()
    belgeler = components.yukleyici(args.klasor)
    parcalar = components.splitter(cfg).split_documents(belgeler)
    components.vektor_deposu(cfg, components.embedding(cfg), parcalar)
    components.parcalari_yaz(parcalar)
    print(f"{len(belgeler)} belge, {len(parcalar)} parça indekslendi.")


if __name__ == "__main__":
    main()
