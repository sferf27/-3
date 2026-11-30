import pandas as pd
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
# ЗАДАЧА 7
df = pd.read_csv('orders.csv')

df1 = df.copy()
df1['client_clean'] = df1['client'].str.strip().str.title()
df1['city_clean'] = df1['city'].str.strip().str.title()
df1['category_clean'] = df1['category'].str.strip().str.lower()
df1['product_clean'] = df1['product'].str.strip().str.upper()
df1['revenue'] = (df1['qty'] * df1['price'] * (1 - df1['discount'])).round(2)

print(" ЗАДАЧА 7: df1 ")
print(df1[['order_id', 'client_clean', 'city_clean', 'category_clean', 'product_clean', 'revenue']])

# ЗАДАЧА 8
df2 = df1.copy()
df2['revenue_rank'] = df2['revenue'].rank(ascending=False, method='dense').astype(int)
df2 = df2.sort_values(by=['revenue', 'order_date'], ascending=[False, True])

print(" ЗАДАЧА 8: df2 ")
print(df2[['order_id', 'order_date', 'revenue', 'revenue_rank']])

# ЗАДАЧА 9
df3 = df2.copy()
df3['order_date'] = pd.to_datetime(df3['order_date'])
df3['order_year'] = df3['order_date'].dt.year
df3['order_month'] = df3['order_date'].dt.month
df3['order_quarter'] = df3['order_date'].dt.quarter
df3['order_weekday'] = df3['order_date'].dt.day_name()
df3['is_weekend'] = df3['order_date'].dt.day_of_week >= 5
df3['delivery_date'] = df3['order_date'] + pd.to_timedelta(df3['delivery_days'], unit='D')
df3['days_to_month_end'] = df3['order_date'].dt.days_in_month - df3['order_date'].dt.day

print(" ЗАДАЧА 9: df3 ")
print(df3[['order_id', 'order_date', 'order_year', 'order_month', 'order_quarter',
           'order_weekday', 'is_weekend', 'delivery_date', 'days_to_month_end']])

# ЗАДАЧА 10
df4 = df3.copy()
dup_cols = ['client_clean', 'order_date', 'product_clean']

df4['duplicate_group_flag'] = df4.groupby(dup_cols)['order_id'].transform('count') > 1

df4 = (
    df4.sort_values(by='revenue', ascending=False)
       .drop_duplicates(subset=dup_cols, keep='first')
       .sort_values(by='order_id', ascending=True)
)

print(" ЗАДАЧА 10: df4 ")
print(df4[['order_id', 'client_clean', 'order_date', 'product_clean', 'revenue', 'duplicate_group_flag']])

# ЗАДАЧА 11
df5 = df4.copy()
df5['revenue_segment'] = pd.cut(
    df5['revenue'],
    bins=[0, 1000, 5000, 20000, float('inf')],
    labels=['low', 'medium', 'high', 'vip'],
    right=False
)

status_map = {
    'new': 'новый',
    'paid': 'оплачен',
    'shipped': 'отправлен',
    'cancelled': 'отменён',
    'returned': 'возврат'
}
df5['status_ru'] = df5['status'].map(status_map)
df5['promo_used'] = df5['promo_code'] != 'NO_PROMO'

print(" ЗАДАЧА 11: df5 ")
print(df5[['order_id', 'revenue', 'revenue_segment', 'status', 'status_ru', 'promo_code', 'promo_used']])

# ЗАДАЧА 12
df6 = df5.copy()

def assign_priority(row):
    if row['status'] in ['cancelled', 'returned']:
        return 'archive'
    elif row['revenue'] >= 20000 and row['delivery_days'] <= 3:
        return 'A'
    elif row['revenue'] >= 5000:
        return 'B'
    else:
        return 'C'

df6['priority'] = df6.apply(assign_priority, axis=1)
df6['manager_email'] = df6['manager'].str.strip().str.lower().str.replace(r'\s+', '.', regex=True) + '@shop.ru'
df6['final_comment'] = df6['client_clean'] + ': ' + df6['priority'] + ', ' + df6['revenue_segment'].astype(str)
df6.to_csv('orders_final.csv', index=False)

print("ЗАДАЧА 12: df6 ")
print(df6[['order_id', 'client_clean', 'priority', 'manager_email', 'final_comment']])
