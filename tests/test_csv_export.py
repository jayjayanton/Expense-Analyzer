import csv
import io
import unittest
from zipfile import ZipFile

from app import app


class CategoryExportTest(unittest.TestCase):
    def test_spreadsheet_text_and_signed_amounts(self):
        rows = [
            {'date': '2026-12-01', 'description': '=Example', 'amount': -12.5,
             'type': 'Purchase', 'category': '@Example'},
            {'date': '+Example', 'description': 'Merchant, "North"', 'amount': '-$1,234.50',
             'type': 'Purchase', 'category': '@Example'},
            {'date': '', 'description': '\t+Example', 'amount': '=Example',
             'type': '-Example', 'category': 'Example'},
        ]
        with app.test_client() as client:
            response = client.post('/api/export-categories', json=rows)
        self.assertEqual(response.status_code, 200)
        with ZipFile(io.BytesIO(response.data)) as archive:
            def read(name):
                with archive.open(name) as member:
                    return list(csv.reader(io.TextIOWrapper(member, encoding='utf-8-sig', newline='')))

            self.assertEqual(read('Example.csv')[1:], [
                ['2026-12-01', "'=Example", '-12.5', 'Purchase', "'@Example"],
                ["'+Example", 'Merchant, "North"', '-$1,234.50', 'Purchase', "'@Example"],
            ])
            self.assertEqual(read('Non-purchase_transactions.csv')[1], [
                '', "'\t+Example", "'=Example", "'-Example", 'Example',
            ])
