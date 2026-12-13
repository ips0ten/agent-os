import argparse
from io import BytesIO
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from xml.dom import minidom
from xml.etree import ElementTree as ET
from zipfile import ZipFile


NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
W = f'{{{NS}}}'
SOURCE = Path(__file__).with_name('report.html')
FONT = 'Noto Sans Arabic'


def run(*args):
    return subprocess.check_output(args)


def rewrite_package(source, transform_document, transform_styles=lambda root: None):
    output = BytesIO()
    with ZipFile(BytesIO(source)) as original, ZipFile(output, 'w') as result:
        for entry in original.infolist():
            data = original.read(entry)
            transform = {'word/document.xml': transform_document,
                         'word/styles.xml': transform_styles}.get(entry.filename)
            if transform:
                with minidom.parseString(data) as document:
                    transform(document)
                    data = document.toxml(encoding='utf-8')
            result.writestr(entry, data)
    return output.getvalue()


def a4(document):
    section, = document.getElementsByTagNameNS(NS, 'sectPr')
    sizes = section.getElementsByTagNameNS(NS, 'pgSz')
    if sizes:
        page, = sizes
    else:
        page = document.createElementNS(NS, 'w:pgSz')
        section.insertBefore(page, section.firstChild)
    page.setAttributeNS(NS, 'w:w', '11906')
    page.setAttributeNS(NS, 'w:h', '16838')


def set_fonts(styles):
    for fonts in styles.getElementsByTagNameNS(NS, 'rFonts'):
        for key in tuple(fonts.attributes.keys()):
            fonts.removeAttribute(key)
        for key in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
            fonts.setAttributeNS(NS, f'w:{key}', FONT)


def rtl_table(document):
    props, = document.getElementsByTagNameNS(NS, 'tblPr')
    if not props.getElementsByTagNameNS(NS, 'bidiVisual'):
        width, = props.getElementsByTagNameNS(NS, 'tblW')
        props.insertBefore(document.createElementNS(NS, 'w:bidiVisual'), width)


def build(work):
    (work / 'reference.docx').write_bytes(rewrite_package(
        run('pandoc', '--print-default-data-file=reference.docx'), a4, set_fonts))
    docx = work / 'report.docx'
    draft = work / 'draft.docx'
    run('pandoc', str(SOURCE), '-M', 'title=', '--reference-doc',
        str(work / 'reference.docx'), '-o', str(draft))
    docx.write_bytes(rewrite_package(draft.read_bytes(), rtl_table))
    run('libreoffice', f'-env:UserInstallation={(work / "profile").as_uri()}', '--headless',
        '--convert-to', 'pdf:writer_pdf_Export', '--outdir', str(work), str(docx))


class ReportChecks(unittest.TestCase):
    def test_docx_preserves_editable_cells_and_directions(self):
        with ZipFile(WORK / 'report.docx') as docx:
            document = ET.fromstring(docx.read('word/document.xml'))
        title = document.find(f'.//{W}p')
        self.assertEqual(''.join(t.text for t in title.iter(f'{W}t')), 'تقرير التسليم')
        self.assertIsNotNone(title.find(f'.//{W}rtl'))
        table = document.find(f'.//{W}tbl')
        self.assertIsNotNone(table.find(f'.//{W}bidiVisual'))
        self.assertEqual([[''.join(t.text for t in cell.iter(f'{W}t'))
                            for cell in row.findall(f'{W}tc')]
                          for row in table.findall(f'{W}tr')],
                         [['المرجع', 'المبلغ'], ['INV-204', '1,250.50']])

    def test_pdf_places_printed_row_right_to_left_inside_a4(self):
        tree = ET.fromstring(run('pdftotext', '-bbox-layout', str(WORK / 'report.pdf'), '-'))
        page, = tree.findall('.//{*}page')
        self.assertAlmostEqual(float(page.attrib['width']), 595.28, delta=1)
        self.assertAlmostEqual(float(page.attrib['height']), 841.89, delta=1)
        words = list(page.iter('{http://www.w3.org/1999/xhtml}word'))
        by_text = {word.text: word.attrib for word in words}
        amount = by_text['1,250.50']
        if 'INV-204' in by_text:
            ref = by_text['INV-204']
        else:
            # pdftotext may split the hyphenated token into 'INV' + '-204'
            index = next(i for i, word in enumerate(words)
                         if word.text == 'INV' and i + 1 < len(words) and words[i + 1].text == '-204')
            ref = words[index].attrib
        self.assertGreater(float(ref['xMin']), float(amount['xMax']))
        self.assertAlmostEqual(float(ref['yMin']), float(amount['yMin']), delta=12)
        for word in words:
            x1, y1, x2, y2 = (float(word.attrib[key]) for key in ('xMin', 'yMin', 'xMax', 'yMax'))
            self.assertTrue(36 < x1 < x2 < 559 and 36 < y1 < y2 < 806, word.text)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, help='مسار مجلد جديد لحفظ ملفات العينة')
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        WORK = Path(tmp)
        build(WORK)
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(ReportChecks))
        if not result.wasSuccessful():
            raise SystemExit(1)
        if args.output:
            args.output.mkdir()
            for name in ('report.docx', 'report.pdf'):
                (args.output / name).write_bytes((WORK / name).read_bytes())
            print(args.output)
