#!/usr/bin/env python3
"""Fetch and parse Wahl-O-Mat BW 2026 data into CSV files."""

import csv
import re
import urllib.request

URL_MAIN = 'https://www.wahl-o-mat.de/bw2026/app/definitionen/module_definition.js'
URL_STATEMENTS = 'https://www.wahl-o-mat.de/bw2026/app/definitionen/module_definition_statements.js'

def fetch_data():
    main = urllib.request.urlopen(URL_MAIN).read().decode('utf-8')
    statements = urllib.request.urlopen(URL_STATEMENTS).read().decode('utf-8')
    return main, statements

def parse_theses(data):
    titles = re.findall(
        r'^WOMT_aThesen\[\d+\]\[\d+\]\[0\] = \'(.+?)\';', data, re.MULTILINE)
    questions = re.findall(
        r'^WOMT_aThesen\[\d+\]\[\d+\]\[1\] = \'(.+?)\';', data, re.MULTILINE)
    return list(zip(range(len(titles)), titles, questions))

def parse_parties(data):
    long_names = re.findall(
        r'^WOMT_aParteien\[\d+\]\[\d+\]\[0\] ?= ?\'(.+?)\';', data, re.MULTILINE)
    short_names = re.findall(
        r'^WOMT_aParteien\[\d+\]\[\d+\]\[1\] ?= ?\'(.+?)\';', data, re.MULTILINE)
    descriptions = re.findall(
        r'^WOMT_aParteien\[\d+\]\[\d+\]\[2\] ?= ?\'(.+?)\';', data, re.MULTILINE)
    rows = []
    for i in range(len(short_names)):
        desc = descriptions[i] if i < len(descriptions) else ''
        # Unescape JS string escapes
        desc = desc.replace("\\'", "'")
        rows.append((i, short_names[i], long_names[i], desc))
    return rows

def parse_positions(data):
    matches = re.findall(
        r'^WOMT_aThesenParteien\[(\d+)\]\[(\d+)\] ?= ?\'(-?[01])\';', data, re.MULTILINE)
    rows = []
    for thesis_id, party_id, position in matches:
        rows.append((int(party_id), int(thesis_id), int(position)))
    return rows

def parse_standpunkte(data):
    # Party reasoning texts: WOMT_aThesenParteienText[thesis][party][0] = 'text';
    matches = re.findall(
        r'^WOMT_aThesenParteienText\[(\d+)\]\[(\d+)\]\[0\] ?= ?\'(.*?)\';',
        data, re.MULTILINE)
    rows = []
    for thesis_id, party_id, text in matches:
        text = text.replace("\\'", "'")
        rows.append((int(party_id), int(thesis_id), text))
    return rows

def write_csv(path, header, rows, bom=False):
    with open(path, 'w', newline='', encoding='utf-8-sig' if bom else 'utf-8') as f:
        # Write header without quotes (matching 2021 format)
        f.write(';'.join(header) + '\n')
        writer = csv.writer(f, delimiter=';', quoting=csv.QUOTE_NONNUMERIC)
        for row in rows:
            writer.writerow(row)

def main():
    print('Fetching data...')
    main_data, statements_data = fetch_data()
    print(f'Downloaded {len(main_data)} + {len(statements_data)} bytes')

    theses = parse_theses(main_data)
    print(f'Parsed {len(theses)} theses')

    parties = parse_parties(main_data)
    print(f'Parsed {len(parties)} parties')

    positions = parse_positions(main_data)
    print(f'Parsed {len(positions)} positions')

    standpunkte = parse_standpunkte(statements_data)
    print(f'Parsed {len(standpunkte)} standpunkte')

    base = '/home/tim/Projekte/wahlomat_bw_2026'

    write_csv(f'{base}/thesenkatalog.csv',
              ['thesen_id', 'thema', 'these'], theses, bom=True)

    write_csv(f'{base}/id_name_und_beschreibung_aller_parteien.csv',
              ['parteien_id', 'name_kurz', 'name_lang', 'partei_beschreibung'],
              parties, bom=True)

    write_csv(f'{base}/positionen_der_parteien_in_ziffern.csv',
              ['parteien_id', 'thesen_id', 'parteien_positionen'], positions)

    write_csv(f'{base}/standpunkte_der_parteien_in_textform.csv',
              ['parteien_id', 'thesen_id', 'parteien_standpunkte'], standpunkte)

    print('Done! Files written to', base)

if __name__ == '__main__':
    main()
