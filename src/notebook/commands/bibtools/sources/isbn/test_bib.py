import json

import stdnum.isbn

from notebook.bibtex import BibAuthor, BibEntry

from .bib import isbn_book_to_bib
from .fixtures import get_isbn_fixture_path
from .model import parse_isbn_json


def test_parse_9780821810255(isbn: str = '978-0-8218-1025-5') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
        entry_type='book',
        entry_name='Birkhoff1979AmerMathematicalSoc',
        title='Lattice Theory (Colloquium Publications (Amer Mathematical Soc))',
        authors=[
            BibAuthor(full_name='Garrett Birkhoff'),
        ],
        languages=['english'],
        publishers=['American Mathematical Society'],
        isbn=isbn,
        date='December 1979',
    )


def test_parse_9780821847817(isbn: str = '978-0-8218-4781-7') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
        entry_type='book',
        entry_name='Aluffi2009Algebra',
        title='Algebra',
        authors=[
            BibAuthor(full_name='Paolo Aluffi'),
        ],
        isbn=isbn,
        languages=['english'],
        publishers=['American Mathematical Society', 'Brand: American Mathematical Society'],
        date='2009',
    )


def test_parse_3885380064_polish(isbn: str = '3-88538-006-4') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
        entry_type='book',
        entry_name='Engelking1989Topology',
        title='General topology',
        authors=[
            BibAuthor(full_name='Ryszard Engelking'),
        ],
        languages=['english', 'polish'],
        publishers=['Heldermann'],
        date='1989',
        isbn=isbn,
    )


def test_parse_5791300166_toc_and_no_authors(isbn: str = '0-471-43334-9') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
        entry_type='book',
        entry_name='2004AbstractAlgebra',
        title='Abstract algebra',
        authors=[],
        languages=['english'],
        date='2004',
        publishers=['Wiley'],
        isbn=isbn,
    )


def test_parse_0387987606_first_sentence(isbn: str = '0-387-98760-6') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
        entry_type='book',
        entry_name='Marker2002ModelTheory',
        title='Model Theory',
        subtitle='An Introduction',
        authors=[
            BibAuthor(full_name='David Marker'),
        ],
        languages=['english'],
        date='August 21, 2002',
        publishers=['Springer'],
        isbn=isbn,
    )


def test_parse_9780521763240_full_title(isbn: str = '978-0-521-76324-0') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
        entry_type='book',
        entry_name='Tent2012ModelTheory',
        title='A course in model theory',
        authors=[
            BibAuthor(full_name='Katrin Tent'),
        ],
        languages=['english'],
        date='2012',
        publishers=['Cambridge University Press'],
        isbn=isbn,
    )


def test_parse_9785922102667_russian(isbn: str = '978-5-9221-0266-7') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
        entry_type='book',
        entry_name='Колмогоров2006ÉлементыТеорииФункций',
        title='Éлементы теории функций и функционалЬного анализа',
        authors=[
            BibAuthor(full_name='Андреи Николаевич Колмогоров'),
        ],
        languages=['russian'],
        publishers=['Физматлит'],
        date='2006',
        isbn=isbn,
    )


def test_parse_9785922107785_bad_unicode(isbn: str = '978-5-9221-0778-5') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
        entry_type='book',
        entry_name='Тыртышников2007МатричныĭАнализ',
        title='Матричныĭ анализ и линеĭнаи͡а алгебра',
        authors=[
            BibAuthor(full_name='Е. Е. Тыртышников'),
        ],
        languages=['russian'],
        date='2007',
        publishers=['Физматлит'],
        isbn=isbn,
    )


def test_parse_9780198833871_bad_unicode(isbn: str = '978-0-19-883387-1') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
      entry_type='book',
      entry_name='Lorch2021ShortIntroduction',
      title='Biochemistry A Very Short Introduction',
      subtitle='A Very Short Introduction',
      authors=[
          BibAuthor(full_name='Mark Lorch', short_name=None),
      ],
      languages=['english'],
      publishers=['Oxford University Press'],
      date='Aug 03, 2021',
      isbn=isbn,
    )


def test_parse_9781470450557_missing_number_of_pages(isbn: str = '978-1-4704-5055-7') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
      entry_type='book',
      entry_name='Knospe2019Cryptography',
      title='Course in Cryptography',
      authors=[
          BibAuthor(full_name='Heiko Knospe', short_name=None),
      ],
      languages=['english'],
      publishers=['American Mathematical Society'],
      date='2019',
      isbn=isbn,
    )


def test_parse_9780444818164_other_titles(isbn: str = '978-0-444-81816-4') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)

    assert entry == BibEntry(
      entry_type='book',
      entry_name='Deliĭska1995ElsevierSDictionary',
      title="Elsevier's dictionary of computer science and mathematics",
      subtitle='in English, German, French, and Russian',
      authors=[
          BibAuthor(full_name='Bori͡ana Deliĭska', short_name=None),
      ],
      languages=['english'],
      publishers=['Elsevier'],
      date='1995',
      isbn=isbn,
    )


def test_parse_9780444818164_is_box_and_wikidata(isbn: str = '978-0-06-012563-9') -> None:
    with get_isbn_fixture_path(stdnum.isbn.compact(isbn)).open() as file:
        book_json = json.load(file)

    book = parse_isbn_json(book_json)
    entry = isbn_book_to_bib(book, isbn)
    assert entry == BibEntry(
      entry_type='book',
      entry_name='LeGuin1999AmbiguousUtopia',
      title='The Dispossessed',
      subtitle='An Ambiguous Utopia',
      authors=[
          BibAuthor(full_name='Ursula K. Le Guin', short_name=None),
      ],
      languages=['english'],
      publishers=['Gollancz'],
      date='1999',
      isbn=isbn,
    )
