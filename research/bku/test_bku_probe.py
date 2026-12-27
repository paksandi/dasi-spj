import copy
import tempfile
import unittest
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors
from bku_probe import HEADER, NUMBERS, reconcile, probe

PAGES = [[HEADER, NUMBERS, ['01-01-2025','','','','Saldo awal','1.000','0','1.000'], ['02-01-2025','01.01.01.','5.1.02\n01','TEST1','Barang contoh','0','200','800']], [NUMBERS, ['02-01-2025','01.01.01.','5.1.02\n01','TEST1','Barang contoh','0','200','600'], ['Jumlah','','','','','1.000','400','600']]]

class TestBKU(unittest.TestCase):
    def test_reconcile(self):
        rows, totals = reconcile(PAGES, (2025,1))
        self.assertEqual(totals, (1000,400,600))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[1]['account'], '5.1.0201')
        self.assertEqual(rows[1]['proof'], rows[2]['proof'])
    def test_bad_balance(self):
        p = copy.deepcopy(PAGES); p[1][1][-1] = '601'
        with self.assertRaises(ValueError): reconcile(p, (2025,1))
    def test_bad_total(self):
        p = copy.deepcopy(PAGES); p[1][-1][-2] = '401'
        with self.assertRaises(ValueError): reconcile(p, (2025,1))
    def test_missing_page(self):
        with self.assertRaises(ValueError): reconcile(PAGES[:1], (2025,1))
    def test_wrong_period(self):
        with self.assertRaises(ValueError): reconcile(PAGES, (2025,2))
    def test_pdf(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'synthetic.pdf'
            c = canvas.Canvas(str(path), pagesize=(900,600))
            for i, rows in enumerate(PAGES,1):
                if i == 1:
                    for j, line in enumerate(['BUKU KAS UMUM','BULAN : JANUARI TAHUN : 2025','NPSN : 00000000','Sumber Dana : Contoh fiktif']):
                        c.drawString(30,570-j*15,line)
                data = copy.deepcopy(rows)
                if i == 2:
                    data[-1][0] = 'Jumlah'
                t = Table(data, colWidths=[85,115,115,85,180,85,100,75])
                style = [('GRID',(0,0),(-1,-1),0.5,colors.black),('FONTSIZE',(0,0),(-1,-1),8)]
                if i == 2: style.append(('SPAN',(0,-1),(4,-1)))
                t.setStyle(TableStyle(style)); w,h=t.wrap(900,600); t.drawOn(c,20,470-h)
                c.drawString(650,25,f'Halaman {i} dari 2'); c.showPage()
            c.save()
            a = probe(path); b = probe(path)
            self.assertEqual(a,b)
            self.assertEqual((a['rows'],a['proofs'],a['balance']),(3,1,600))

if __name__ == '__main__': unittest.main()
