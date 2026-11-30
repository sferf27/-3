import os
import time
import numpy as np
import pandas as pd

pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

# ЗАДАЧА 1
np.random.seed(42)
n = 10000

departments = ['IT', 'Analytics', 'Marketing', 'Sales', 'HR']
names = ['Ivan Petrov', 'Anna Smirnova', 'Pavel Ivanov', 'Maria Sokolova', 'Sergey Volkov']

df = pd.DataFrame({
    'id': np.arange(1, n + 1),
    'name': np.random.choice(names, size=n),
    'age': np.random.randint(21, 60, size=n),
    'salary': np.round(np.random.uniform(50000, 250000, size=n), 2),
    'department': np.random.choice(departments, size=n),
    'hiredate': pd.to_datetime('2020-01-01') + pd.to_timedelta(np.random.randint(0, 1800, size=n), unit='D'),
    'is_active': np.random.choice([True, False], size=n)
})

print("ЗАДАЧА 1: df (первые 5 строк и типы) ")
print(df.head())
print(df.dtypes)


# ЗАДАЧА 2
df.to_csv('data_with_index.csv')
df.to_csv('data_no_index.csv', index=False)

df_csv_default = pd.read_csv('data_no_index.csv')

size_with_idx = os.path.getsize('data_with_index.csv')
size_no_idx = os.path.getsize('data_no_index.csv')

df_csv_opt = pd.read_csv(
    'data_no_index.csv',
    dtype={
        'id': 'int32',
        'age': 'int8',
        'salary': 'float32',
        'department': 'category',
        'is_active': 'bool'
    },
    parse_dates=['hiredate'],
    usecols=['id', 'name', 'age', 'salary', 'department', 'hiredate', 'is_active']
)

print(" ЗАДАЧА 2: CSV (размеры и типы после чтения) ")
print(f"Размер с index: {size_with_idx} байт | без index: {size_no_idx} байт (экономия: {size_with_idx - size_no_idx} байт)")
print("\nТипы при обычном read_csv (hiredate стал object):")
print(df_csv_default.dtypes)
print("\nТипы при оптимизированном read_csv (dtype + parse_dates):")
print(df_csv_opt.dtypes)


# ЗАДАЧА 3
df_nested = pd.DataFrame({
    'id': [1, 2, 3],
    'name': ['Ivan Petrov', 'Anna Smirnova', 'Pavel Ivanov'],
    'skills': [
        ['Python', 'SQL', 'Pandas'],
        ['Excel', 'Power BI'],
        ['Python', 'Docker', 'Airflow', 'Spark']
    ],
    'profile': [
        {'city': 'Moscow', 'level': 'Middle'},
        {'city': 'Kazan', 'level': 'Junior'},
        {'city': 'Saint Petersburg', 'level': 'Senior'}
    ]
})

orientations = ['records', 'columns', 'index', 'split']
json_sizes = []

for orient in orientations:
    fname = f'nested_{orient}.json'
    df_nested.to_json(fname, orient=orient, force_ascii=False, indent=2)
    json_sizes.append({'orient': orient, 'size_bytes': os.path.getsize(fname)})

df_json_sizes = pd.DataFrame(json_sizes)

df_from_json = pd.read_json('nested_records.json', orient='records')
df_normalized = pd.json_normalize(df_from_json.to_dict(orient='records'))

print("=== ЗАДАЧА 3: JSON и json_normalize ===")
print(df_json_sizes)
print("\nРазвёрнутая таблица после json_normalize:")
print(df_normalized[['id', 'name', 'skills', 'profile.city', 'profile.level']])


# ЗАДАЧА 4
compressions = ['snappy', 'gzip', 'brotli']
parquet_stats = []

for comp in compressions:
    fname = f'data_{comp}.parquet'
    df.to_parquet(fname, engine='pyarrow', compression=comp, index=False)
    parquet_stats.append({
        'format': f'parquet ({comp})',
        'size_bytes': os.path.getsize(fname)
    })

parquet_stats.append({'format': 'csv (no index)', 'size_bytes': size_no_idx})
df_parquet_sizes = pd.DataFrame(parquet_stats)

t0 = time.perf_counter()
_ = pd.read_csv('data_no_index.csv', parse_dates=['hiredate'])
t_csv_read = time.perf_counter() - t0

t0 = time.perf_counter()
df_pq = pd.read_parquet('data_snappy.parquet')
t_pq_read = time.perf_counter() - t0
df_pq_subset = pd.read_parquet('data_snappy.parquet', columns=['id', 'department', 'salary'])

print("=== ЗАДАЧА 4: Parquet ===")
print(df_parquet_sizes)
print(f"\nВремя чтения CSV: {t_csv_read:.5f} сек | Parquet (snappy): {t_pq_read:.5f} сек")
print("Выборочные столбцы (column pruning), первые 3 строки:")
print(df_pq_subset.head(3))
print("\nСохранение типов данных в Parquet:")
print(df_pq.dtypes)


# ЗАДАЧА 5
df_agg = df.groupby('department', as_index=False).agg(
    emp_count=('id', 'count'),
    avg_salary=('salary', 'mean'),
    max_age=('age', 'max')
)

df.to_hdf('storage_fixed.h5', key='employees', mode='w', format='fixed')
df_agg.to_hdf('storage_fixed.h5', key='dept_stats', mode='a', format='fixed')
df_agg_from_h5 = pd.read_hdf('storage_fixed.h5', key='dept_stats')
df.to_hdf('storage_table.h5', key='employees', mode='w', format='table', data_columns=['department', 'salary'])
df_h5_query = pd.read_hdf('storage_table.h5', key='employees', where="department == 'IT' and salary > 200000")

print(" ЗАДАЧА 5: HDF5")
print("Прочитанный по ключу 'dept_stats' DataFrame:")
print(df_agg_from_h5)
print(f"\nНайдено записей по запросу where (IT и salary > 200000): {len(df_h5_query)}")
print(df_h5_query[['id', 'name', 'department', 'salary']].head())
print(f"Размеры файлов: CSV = {size_no_idx} байт | HDF5 (fixed) = {os.path.getsize('storage_fixed.h5')} байт | HDF5 (table) = {os.path.getsize('storage_table.h5')} байт")


# ЗАДАЧА 6

def benchmark_format(name, write_fn, read_fn, filepath):
    t0 = time.perf_counter()
    write_fn()
    write_time = time.perf_counter() - t0

    t0 = time.perf_counter()
    _ = read_fn()
    read_time = time.perf_counter() - t0

    size_kb = round(os.path.getsize(filepath) / 1024, 2)
    return {
        'Формат': name,
        'Размер (КБ)': size_kb,
        'Запись (сек)': round(write_time, 5),
        'Чтение (сек)': round(read_time, 5)
    }

results = [
    benchmark_format(
        'CSV (index=False)',
        lambda: df.to_csv('bench.csv', index=False),
        lambda: pd.read_csv('bench.csv', parse_dates=['hiredate']),
        'bench.csv'
    ),
    benchmark_format(
        'JSON (records)',
        lambda: df.to_json('bench.json', orient='records'),
        lambda: pd.read_json('bench.json', orient='records'),
        'bench.json'
    ),
    benchmark_format(
        'Parquet (snappy)',
        lambda: df.to_parquet('bench.parquet', compression='snappy', index=False),
        lambda: pd.read_parquet('bench.parquet'),
        'bench.parquet'
    ),
    benchmark_format(
        'HDF5 (fixed)',
        lambda: df.to_hdf('bench.h5', key='data', mode='w', format='fixed'),
        lambda: pd.read_hdf('bench.h5', key='data'),
        'bench.h5'
    )

]

df_report = pd.DataFrame(results)

print(" ЗАДАЧА 6: Итоговое сравнение форматов")
print(df_report)
