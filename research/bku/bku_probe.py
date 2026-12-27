"""Local research prototype; not a production importer. GPL-3.0."""
import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
import pdfplumber

HEADER = ['TANGGAL', 'KODE KEGIATAN', 'KODE REKENING', 'NO. BUKTI', 'URAIAN', 'PENERIMAAN', 'PENGELUARAN', 'SALDO']
NUMBERS = list(map(str, range(1, 9)))
MONTHS = 'JANUARI FEBRUARI MARET APRIL MEI JUNI JULI AGUSTUS SEPTEMBER OKTOBER NOVEMBER DESEMBER'.split()

def clean(value):
    return ' '.join((value or '').split())

def money(value):
    value = clean(value)
    if not re.fullmatch(r'-?(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)', value):
        raise ValueError('Unsupported monetary format')
    return int(value.replace('.', ''))

def reconcile(pages, period):
    rows, total = [], None
    running = 0
    for index, table in enumerate(pages, 1):
        expected = [HEADER, NUMBERS] if index == 1 else [NUMBERS]
        if [[clean(c) for c in row] for row in table[:len(expected)]] != expected:
            raise ValueError(f'Page {index}: unsupported header')
        if len(table) <= len(expected):
            raise ValueError(f'Page {index}: no rows')
        for position, row in enumerate(table[len(expected):], 1):
            if len(row) != 8 or total is not None:
                raise ValueError(f'Page {index}: unexpected row')
            values = [clean(c) for c in row]
            if values[0].lower() == 'jumlah':
                if index != len(pages) or any(values[1:5]):
                    raise ValueError('Unexpected total row')
                total = tuple(map(money, values[5:]))
                continue
            try:
                date = datetime.strptime(values[0], '%d-%m-%Y').date()
                if (date.year, date.month) != period:
                    raise ValueError('Date outside period')
                receipt, expense, balance = map(money, values[5:])
                if min(receipt, expense) < 0 or (receipt and expense) or not values[4]:
                    raise ValueError('Invalid transaction')
                running += receipt - expense
                if balance != running:
                    raise ValueError('Running balance mismatch')
            except ValueError as exc:
                raise ValueError(f'Page {index}, row {position}: invalid date, amount or balance') from exc
            rows.append(dict(date=date.isoformat(), activity=values[1], account=''.join(values[2].split()), proof=values[3], description=values[4], receipt=receipt, expense=expense, balance=balance))
    calculated = (sum(r['receipt'] for r in rows), sum(r['expense'] for r in rows), running)
    if not rows or total != calculated:
        raise ValueError('Missing or inconsistent grand total')
    return rows, total

def probe(path):
    path = Path(path)
    if path.stat().st_size > 25 * 1024 * 1024:
        raise ValueError('File exceeds prototype limit')
    pages = []
    with pdfplumber.open(path) as doc:
        if not 1 <= len(doc.pages) <= 100:
            raise ValueError('Unsupported page count')
        first = doc.pages[0].extract_text() or ''
        match = re.search(r'BULAN\s*:\s*(\w+)\s+TAHUN\s*:\s*(\d{4})', first)
        school = re.search(r'^NPSN\s*:\s*(\d{8})\b', first, re.M)
        fund = re.search(r'^Sumber Dana\s*:\s*(.+)$', first, re.M)
        if not match or match[1] not in MONTHS or not school or not fund or 'BUKUKASUMUM' not in re.sub(r'\s+', '', first):
            raise ValueError('Unsupported report identity')
        period = (int(match[2]), MONTHS.index(match[1]) + 1)
        for i, page in enumerate(doc.pages, 1):
            text = page.extract_text() or ''
            if not re.search(rf'Halaman\s+{i}\s+dari\s+{len(doc.pages)}\b', text):
                raise ValueError(f'Page {i}: missing page marker')
            tables = page.extract_tables()
            if len(tables) != 1:
                raise ValueError(f'Page {i}: unsupported table layout')
            pages.append(tables[0])
    rows, totals = reconcile(pages, period)
    identity = [school[1], period, clean(fund[1]), rows]
    fingerprint = hashlib.sha256(json.dumps(identity, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return dict(pages=len(pages), rows=len(rows), proof_rows=sum(bool(r['proof']) for r in rows), proofs=len({r['proof'] for r in rows if r['proof']}), receipts=totals[0], expenses=totals[1], balance=totals[2], fingerprint=fingerprint)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Local BKU extraction research prototype')
    parser.add_argument('pdf')
    args = parser.parse_args()
    try:
        print(json.dumps(probe(args.pdf), indent=2))
    except Exception:
        parser.exit(1, 'BKU validation failed; do not import.\n')
