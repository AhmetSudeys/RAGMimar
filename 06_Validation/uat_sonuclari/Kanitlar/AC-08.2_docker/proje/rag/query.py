"""Soruyu alır, ilgili parçaları getirir, (varsa) yeniden sıralar ve LLM ile yanıtlar."""
import argparse

from rag import components


def main():
    ayrac = argparse.ArgumentParser(description="Dokümanlara dayalı soru sorar")
    ayrac.add_argument("soru", help="Sorulacak soru")
    args = ayrac.parse_args()

    cfg = components.config_oku()
    depo = components.vektor_deposu(cfg, components.embedding(cfg))
    getirici = components.reranker(cfg, components.retriever(cfg, depo))
    parcalar = getirici.invoke(args.soru)
    baglam = "\n\n".join(parca.page_content for parca in parcalar)
    istem = ("Aşağıdaki bağlama dayanarak soruyu yanıtla. Bağlamda yoksa bilmediğini söyle.\n\n"
             f"Bağlam:\n{baglam}\n\nSoru: {args.soru}\nYanıt:")
    print(components.llm(cfg).invoke(istem).content)


if __name__ == "__main__":
    main()
