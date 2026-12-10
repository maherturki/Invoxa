# European Language Localization Matrix

**Evidence date:** 2026-12-10

## Current localization

INVOXA currently has complete locale-key sets for:

| Language | BCP 47 | Website | PDF static labels | Invoice values |
|---|---|---|---|---|
| English | en | SUPPORTED | SUPPORTED | Never translated |
| French | fr | SUPPORTED | SUPPORTED | Never translated |
| German | de | SUPPORTED | SUPPORTED | Never translated |
| Italian | it | SUPPORTED | SUPPORTED | Never translated |
| Dutch | nl | SUPPORTED | SUPPORTED | Never translated |

Locale completeness is testable by key parity. Translation review is not a claim
of legal or language-quality certification.

## Target language inventory

| Language | BCP 47/locale | Common scope | Website/PDF priority | Script/font requirements |
|---|---|---|---|---|
| Luxembourgish | lb-LU | Luxembourg | Medium | Latin extended |
| Spanish | es-ES | Spain | High | Latin |
| Catalan | ca-ES | Spain | Medium | Latin |
| Basque | eu-ES | Spain | Low/medium | Latin |
| Portuguese | pt-PT | Portugal | High | Latin |
| Greek | el-GR | Greece/Cyprus | High | Greek glyph coverage |
| Maltese | mt-MT | Malta | Medium | Latin; Maltese-specific diacritics |
| Danish | da-DK | Denmark | High | Latin |
| Swedish | sv-SE | Sweden | High | Latin |
| Norwegian Bokmål | nb-NO | Norway | High | Latin |
| Norwegian Nynorsk | nn-NO | Norway | Low/medium | Latin |
| Finnish | fi-FI | Finland | High | Latin |
| Icelandic | is-IS | Iceland | Medium | Latin extended |
| Polish | pl-PL | Poland | High | Latin extended |
| Czech | cs-CZ | Czechia | High | Latin extended |
| Slovak | sk-SK | Slovakia | High | Latin extended |
| Hungarian | hu-HU | Hungary | High | Latin extended |
| Slovenian | sl-SI | Slovenia | High | Latin extended |
| Croatian | hr-HR | Croatia | High | Latin extended |
| Serbian | sr-RS | Serbia | Medium/high | Cyrillic and Latin |
| Bosnian | bs-BA | Bosnia and Herzegovina | Medium | Latin/Cyrillic |
| Montenegrin | sr-ME | Montenegro | Medium | Latin/Cyrillic |
| Macedonian | mk-MK | North Macedonia | Medium | Cyrillic |
| Albanian | sq-AL | Albania/Kosovo | Medium/high | Latin |
| Romanian | ro-RO | Romania/Moldova | High | Latin |
| Bulgarian | bg-BG | Bulgaria | High | Cyrillic |
| Estonian | et-EE | Estonia | High | Latin |
| Latvian | lv-LV | Latvia | High | Latin |
| Lithuanian | lt-LT | Lithuania | High | Latin |
| Irish | ga-IE | Ireland | Medium | Latin |
| Welsh | cy-GB | United Kingdom | Low/medium | Latin |
| Ukrainian | uk-UA | Ukraine | Medium/high | Cyrillic |
| Belarusian | be-BY | Belarus | Medium | Cyrillic |
| Russian | ru-RU | Russia/Belarus/Europe | Medium/high | Cyrillic |

## Localization completion standard

Future language implementation is complete only when:

1. All website message keys exist.
2. PDF static labels and headings exist.
3. Date, decimal and number formats are tested.
4. Font glyph coverage is tested.
5. Original invoice values remain byte-semantic exact in presentation.
6. RTL or script-specific layout requirements are tested, if applicable.
7. A native-speaker or professionally reviewed translation baseline exists.

INVOXA must never translate source invoice descriptions, names, identifiers,
amounts, dates or values.
