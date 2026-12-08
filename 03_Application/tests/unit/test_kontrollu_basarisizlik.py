"""KONTROLLÜ BAŞARISIZLIK: bu test CI'ın başarısız bir çalışmayı yakaladığını göstermek için bilerek başarısız olur.

Ders yönergesi CI'da en az bir başarılı ve bir başarısız çalışmanın açıklanmasını ister. Bu dosya yalnızca
ci/kontrollu-basarisizlik dalında bulunur ve main'e birleştirilmez.
"""
import pytest

from app.services.estimate import format_int

pytestmark = pytest.mark.unit


def test_kontrollu_basarisizlik_binlik_ayirici():
    # Doğru değer '1.000.000'dur (Y-30). Beklenen değer bilerek yanlış yazıldı; CI bu testte kırmızı olmalı.
    assert format_int(1_000_000) == "1,000,000"
