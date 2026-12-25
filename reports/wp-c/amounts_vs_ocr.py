"""List amounts in a document's text layer that a separate OCR of the same page does not show.

usage: amounts_vs_ocr.py TEXT_FILE OCR_PREFIX   (TEXT_FILE from pdftotext; OCR files OCR_PREFIX-1.txt, -2.txt ...)
A match means the figure occurs on the page, not that it belongs to the right item.
"""
import re, sys
from collections import Counter
from pathlib import Path

AMOUNT = re.compile(r'(?:rs\.?|₹|rupees)\s*\(?\s*([\d,]+(?:\.\d+)?)|([\d,]+(?:\.\d+)?)\s*(?:%|per ?cent|lakhs?|crores?|days|weeks|months|years)', re.I)
total, missing = 0, []
for number, page in enumerate(Path(sys.argv[1]).read_text(errors='replace').split('\f')[:-1], 1):
    text = re.sub(r'\s+', ' ', page)
    ocr = Path(f'{sys.argv[2]}-{number}.txt').read_text(errors='replace')
    seen = Counter(x.replace(',', '').strip('.') for x in re.findall(r'\d[\d,]*(?:\.\d+)?', ocr))
    for m in AMOUNT.finditer(text):
        value = (m[1] or m[2]).replace(',', '').strip('.')
        if value:
            total += 1
            if not seen[value]:
                missing.append((number, value, text[max(0, m.start() - 30):m.end() + 20]))
print('amounts', total, 'not in OCR', len(missing), 'by page', dict(Counter(m[0] for m in missing)))
for m in missing:
    print(*m, sep='\t')
