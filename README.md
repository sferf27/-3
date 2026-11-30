Структура проекта

* `вкс3.py` — основной скрипт первой части работы .
* `вкс3.2.py` — скрипт второй части работы .
* `orders.csv` — исходный набор данных.
* `bench.*` (`csv`, `json`, `parquet`, `h5`) — тестовые файлы для замера скорости чтения/записи и размера.
* `data_*.parquet` — файлы Parquet с разными алгоритмами сжатия (`snappy`, `gzip`, `brotli`).
* `data_with_index.csv` / `data_no_index.csv` — сравнение сохранения CSV с индексом и без него.
* `nested_*.json` — варианты сериализации вложенных структур JSON (`records`, `split`, `index`, `columns`).
* `storage_fixed.h5` / `storage_table.h5` — файлы HDF5 в форматах `fixed` и `table`.
