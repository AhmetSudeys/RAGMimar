"""UAT paketini ve sonuç formunu üretir: 06_Validation/UAT_Paketi.md ve 06_Validation/UAT_Sonuc_Formu.xlsx.

Kaynaklar: test_cases.yaml'daki uat_senaryolari (senaryo ve AC ID'leri), 06_Validation/kaynak/kabul_kriterleri.json
(User_Stories.pdf'teki Given-When-Then metinleri, birebir) ve 06_Validation/UAT_Erisim.md (adres).
Kullanım: py -3.11 tools/xlsx/uat_formu.py
"""
import json
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from ortak import BASLIK_YAZI, KENAR, SARMALA, tablo_yaz
from test_cases import oku as testleri_oku

KOK = Path(__file__).resolve().parents[2]
VAL = KOK / "06_Validation"
SURUM = "v1.0"
# Senaryonun amacı: ne yapılmak istendiği; hangi düğmeye basılacağı yazılmaz.
AMAC = {
    "UAT-01": "Türkçe ve gizliliği yüksek bir proje için yeni bir proje açın, "
              "size verilen proje bağlantısını saklayın, "
              "projeye hazır bir mimari şablon uygulayın ve bağlantıyla projeye geri dönün.",
    "UAT-02": "Türkçe bir projede yalnızca İngilizce destekleyen bir embedding modeli seçin, sistemin bunu nasıl "
              "bildirdiğini inceleyin ve sistemin önerdiği uyumlu bir bileşenle sorunu giderin.",
    "UAT-03": "Geçerli bir mimari için kod üretin, üretilen dosyaları inceleyin ve paketi indirin. İsterseniz paketi "
              "kendi bilgisayarınızda Docker ile derleyin.",
    "UAT-04": "Bir projenin şemasını dosya olarak dışarı aktarın, "
              "ardından bu dosyadan yeni bir proje oluşturun; geçersiz "
              "bir dosyayla da deneyin.",
    "UAT-05": "Şemada birkaç değişiklik yapın, eski bir sürüme geri dönün; "
              "başkasının bağlantısını tahmin etmeyi deneyin "
              "ve sonunda projeyi silin.",
    "UAT-06": "Yönetici olarak giriş yapın, kataloğa yeni bir bileşen ekleyin, parolayla ilgili kuralları deneyin. "
              "Yönetici hesabı bilgisini geliştirici ekipten isteyin.",
}


def veriler():
    _, uat = testleri_oku()
    ac = json.loads((VAL / "kaynak" / "kabul_kriterleri.json").read_text("utf-8"))["kabul_kriterleri"]
    adres = re.search(r"https://\S+\.trycloudflare\.com", (VAL / "UAT_Erisim.md").read_text("utf-8")).group(0)
    eksik = [a for s in uat for a in s["kabul_kriterleri"] if a not in ac]
    if eksik:
        raise ValueError(f"kabul_kriterleri.json'da olmayan AC: {eksik}")
    return uat, ac, adres


def paket_yaz(uat, ac, adres) -> None:
    s = ["# UAT Paketi", "", "RAGMimar", "", "Hazırlayanlar: Ahmet Sudeys Soylu, Hakan İslam Özdoğan", "",
         f"Sürüm: {SURUM}, 7 Aralık 2026", "",
         "## Uygulama", "",
         "RAGMimar, bir RAG sisteminin mimarisini görsel olarak tasarlamayı sağlayan bir web uygulamasıdır. "
         "Seçilen bileşenlerin projeyle ve birbiriyle uyumunu denetler, uyumlu bir tasarımdan çalıştırılabilir "
         "LangChain kodu üretir.", "",
         "## Erişim", "",
         f"- Adres: {adres}",
         f"- Sürüm: {SURUM}",
         "- Kullanıcı hesabı gerekmez; her proje kendi bağlantısıyla açılır. Yönetici senaryosu için hesap bilgisini "
         "bizden isteyin.",
         "- Adres değişirse güncel adres `06_Validation/UAT_Erisim.md` dosyasındadır.", "",
         "## Nasıl yürütülür", "",
         "Her senaryoda amacı kendi yönteminizle gerçekleştirin; arayüzde nereye tıklayacağınızı biz söylemiyoruz. "
         "Senaryodaki her kabul kriteri için gözlediğiniz sonucu `UAT_Sonuc_Formu.xlsx` dosyasına yazın, Pass veya "
         "Fail işaretleyin, varsa geri bildiriminizi ve ekran görüntüsü gibi kanıtın adını ekleyin.", "",
         "Kabul kararı (Project Vision, SM-05): 6 senaryodan en az 5'i Pass ise kabul veya koşullu kabul verilebilir. "
         "Bir senaryo, bütün kabul kriterleri Pass ise Pass sayılır.", ""]
    for sen in uat:
        s += [f"## {sen['id']}: {sen['baslik']}", "", f"**Amaç:** {AMAC[sen['id']]}", "",
              "| AC | Tür | Given | When | Then |", "|---|---|---|---|---|"]
        s += [f"| {a} | {ac[a]['tur']} | {ac[a]['given']} | {ac[a]['when']} | {ac[a]['then']} |"
              for a in sen["kabul_kriterleri"]]
        s.append("")
    (VAL / "UAT_Paketi.md").write_text("\n".join(s), encoding="utf-8", newline="\n")


def form_yaz(uat, ac) -> None:
    kitap = Workbook()
    bilgi = kitap.active
    bilgi.title = "Değerlendirici"
    for satir in (["Değerlendirici grup adı", ""], ["Üyeler", ""], ["Uygulama", "RAGMimar"],
                  ["Uygulama sürümü", SURUM], ["Yürütme tarihi", ""]):
        bilgi.append(satir)
    for r in bilgi.iter_rows():
        r[0].font = BASLIK_YAZI
        for h in r:
            h.border, h.alignment = KENAR, SARMALA
    bilgi.column_dimensions["A"].width, bilgi.column_dimensions["B"].width = 26, 60

    sayfa = kitap.create_sheet("Senaryolar")
    satirlar = [[sen["id"], sen["baslik"], a, ac[a]["given"], ac[a]["when"], ac[a]["then"], "", "", "", ""]
                for sen in uat for a in sen["kabul_kriterleri"]]
    tablo_yaz(sayfa, ["Senaryo ID", "Senaryo", "AC ID", "Given", "When", "Then", "Gerçek sonuç", "Pass / Fail",
                      "Kullanıcı geri bildirimi", "Kanıt"], satirlar, [10, 26, 9, 30, 30, 40, 35, 10, 35, 20])

    karar = kitap.create_sheet("Karar")
    for satir in (["Kural", "SM-05: 6 senaryodan en az 5'i Pass ise kabul veya koşullu kabul. "
                            "Senaryo, bütün AC'leri Pass ise Pass sayılır."],
                  ["Pass olan senaryo sayısı", ""], ["Karar (Kabul / Koşullu kabul / Ret)", ""],
                  ["Koşullar veya ret gerekçesi", ""], ["Değerlendirici onayı (ad, tarih)", ""],
                  ["Geliştirici ekibin yanıtı ve kararları", ""]):
        karar.append(satir)
    for r in karar.iter_rows():
        r[0].font = Font(name="Calibri", size=11, bold=True)
        for h in r:
            h.border, h.alignment = KENAR, SARMALA
    karar.column_dimensions["A"].width, karar.column_dimensions["B"].width = 36, 80
    kitap.save(VAL / "UAT_Sonuc_Formu.xlsx")


def main() -> None:
    uat, ac, adres = veriler()
    paket_yaz(uat, ac, adres)
    form_yaz(uat, ac)
    print(f"06_Validation/UAT_Paketi.md ve UAT_Sonuc_Formu.xlsx yazıldı: {len(uat)} senaryo, "
          f"{sum(len(s['kabul_kriterleri']) for s in uat)} kabul kriteri")


if __name__ == "__main__":
    main()
