import unittest
from pathlib import Path
from avto.core import (extract_checklist, filter_methods, list_methods,
                       load_catalog, search_by_symptom, search_methods, sections)
ROOT = Path(__file__).resolve().parents[1]
HOME = {"bazovye-proverki.md","hv-bezopasnost.md","ev-12v-i-gotovnost.md",
        "ev-zaryadka.md","zaryadka-12v.md","utechka-toka.md",
        "ohlazhdenie-ventilyator.md","dop-multimedia-kamery-svet-farkop.md",
        "proverka-pered-pokupkoy.md","gibrid-vidy.md","zapusk-starter.md",
        "passat-b5-dom.md"}

class TestDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()
        cls.methods = list_methods(cls.catalog)
        cls.texts = {m.filename: m.text() for m in cls.methods}
    def test_skeleton_all_methods(self):
        self.assertEqual(len(self.methods), 49)
        for name, text in self.texts.items():
            self.assertIn("Скелет полной версии", text, name)
            self.assertIn("Содержимое — в полной версии", text, name)
    def test_home_content(self):
        for name in HOME:
            self.assertIn("Чек-лист по шагам", self.texts[name], name)
            self.assertGreaterEqual(len(extract_checklist(self.texts[name])), 3, name)
        self.assertIn("Лампочки", self.texts["bazovye-proverki.md"])
        self.assertIn("Passat B5", self.texts["passat-b5-dom.md"])
        self.assertIn("Nissan Leaf", self.texts["ev-zaryadka.md"])
        self.assertIn("Оранжевые кабели", self.texts["hv-bezopasnost.md"])
    def test_special_content_removed(self):
        joined = "\n".join(self.texts.values())
        for word in ["PSG16", "Airmatic", "ODIS", "максимальные обороты"]:
            self.assertNotIn(word, joined)
        self.assertIn("Добавление ключа", self.texts["klyuchi-dobavlenie.md"])
    def test_search_and_filter(self):
        self.assertTrue(search_methods(self.methods, "лампочки"))
        self.assertTrue(filter_methods(self.methods, vehicle="ev"))
        self.assertTrue(search_by_symptom(self.methods, "не заряжается"))
    def test_sections(self):
        self.assertTrue(sections(self.texts["bazovye-proverki.md"]))
    def test_safety_warnings_everywhere(self):
        for name, text in self.texts.items():
            self.assertIn("не инструкция для повторения", text, name)
            self.assertIn("на сервисе у специалистов", text, name)
            self.assertIn("эвакуатор/сервис", text, name)
        for rel in ["README.md", "main.py", "docs/INSTRUKCIYA.md",
                    "avto-diagnost-pwa/index.html", "avto-diagnost-pwa/app.js",
                    "avto-diagnost-pwa/README.txt"]:
            body = (ROOT / rel).read_text()
            self.assertIn("не инструкция для повторения", body, rel)
            self.assertIn("сервис", body, rel)
    def test_dangerous_instructions_removed(self):
        joined = "\n".join(self.texts.values())
        for phrase in ["плюс к плюсу", "минус донора на массу",
                       "клемму минус снять", "снять минус первым",
                       "Поддомкрачивать машину", "Гайки колёс после шиномонтажа проверить",
                       "Запусти двигатель, измерь", "Полностью заряди 12 В"]:
            self.assertNotIn(phrase, joined)
    def test_no_bot_files(self):
        names = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file()]
        self.assertFalse(any("telegram" in n or "bot_" in n for n in names))

    def test_no_tariff_restrictions(self):
        for rel in ["avto/tariff.py", "tests/test_tariff.py", "LICENSE",
                    "COMMERCIAL-LICENSE"]:
            self.assertFalse((ROOT / rel).exists(), rel)
        for rel in ["main.py", "README.md", "docs/INSTRUKCIYA.md",
                    "avto-diagnost-pwa/index.html", "avto-diagnost-pwa/app.js",
                    "avto-diagnost-pwa/README.txt"]:
            body = (ROOT / rel).read_text().lower()
            for phrase in ["одна своя машина", "смена раз в 30 дней",
                           "коммерческий режим", "1% от дохода",
                           "vin_hash", "телеметр", "активац"]:
                self.assertNotIn(phrase, body, rel)
        self.assertIn("без ограничений", (ROOT / "README.md").read_text())

if __name__ == "__main__":
    unittest.main()
