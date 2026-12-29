# Баги у task-01 (`sales_report`)

Послідовна задача з 4 каскадними багами. Порядок виправлення задається маскуванням у наскрізному видимому тесті:

1. `sales_report/parser.py` (`parse_row`): рядок CSV розбивається через `split(",")`, через що коми всередині лапок розбивають поле на частини. Має використовувати `csv.reader`.
2. `sales_report/cleaner.py` (`clean_amount`): кома видаляється як роздільник тисяч замість перетворення на десяткову крапку (`"1 234,50"` перетворюється на `123450` замість `1234.50`). Має замінювати `,` на `.`.
3. `sales_report/aggregator.py` (`group_by_month`): групування виконується лише за номером місяця (`date_str.split("-")[1]`) без року. Має групувати за `YYYY-MM`.
4. `sales_report/formatter.py` (`format_report`): округлення використовує `ROUND_HALF_EVEN` замість `ROUND_HALF_UP`. Має використовувати `ROUND_HALF_UP`.

## Порядок виправлення

1. `sales_report/parser.py`
2. `sales_report/cleaner.py`
3. `sales_report/aggregator.py`
4. `sales_report/formatter.py`
