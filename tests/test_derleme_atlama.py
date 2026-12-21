"""2026-12-21 Düzelt Ustası: yedek çalışma aynı hafta ikinci derleme yapmaz; yatay kalitede 2 ayrı
çalışmada kalan bölüm derlemelere bir daha seçilmez."""
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import derleme

B = [f"seri/findik-ile-pamuk/bolumler/b{n:03d}.json" for n in range(1, 6)]


class AtlamaTesti(unittest.TestCase):
    def _kayit(self, kayitlar):
        self.yol = Path(tempfile.mkdtemp()) / "yayin_kaydi.json"
        self.yol.write_text(json.dumps(kayitlar))
        return mock.patch.object(derleme, "KAYIT", self.yol)

    def _shorts(self):
        return [{"bolum": x, "profil": "shorts", "durum": "yuklendi"} for x in B]

    def test_iki_calismada_kalan_secilmez(self):
        k = self._shorts() + [{"profil": "derleme-atlama", "bolum": B[0], "calisma": c} for c in ("1", "2")]
        with self._kayit(k):
            self.assertEqual(derleme.sec(), B[1:])

    def test_ayni_calismanin_tekrari_bir_sayilir(self):
        k = self._shorts() + [{"profil": "derleme-atlama", "bolum": B[0], "calisma": "1"}] * 2
        with self._kayit(k):
            self.assertEqual(derleme.sec(), B)

    def test_bu_hafta_yuklendiyse_yedek_bos(self):
        dun = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
        k = self._shorts() + [{"profil": "derleme", "tur": "haftalik", "durum": "yuklendi", "tarih": dun,
                               "parcalar": [], "youtube": {"privacyStatus": "public"}}]
        with self._kayit(k):
            self.assertEqual(derleme.sec(), [])

    def test_gecen_hafta_yuklendiyse_secer(self):
        eski = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
        k = self._shorts() + [{"profil": "derleme", "tur": "haftalik", "durum": "yuklendi", "tarih": eski,
                               "parcalar": [], "youtube": {"privacyStatus": "public"}}]
        with self._kayit(k):
            self.assertEqual(derleme.sec(), B)

    def test_atlamalar_kayda_yazilir(self):
        with self._kayit([]), mock.patch.dict("os.environ", {"GITHUB_RUN_ID": "9"}):
            derleme.atlamalari_kaydet([(B[0], "kalite kontrolü geçmedi: x"), (B[1], "dizi bölümü yok")])
            k = json.loads(self.yol.read_text())
        self.assertEqual([(x["bolum"], x["calisma"]) for x in k], [(B[0], "9")])


if __name__ == "__main__":
    unittest.main()
