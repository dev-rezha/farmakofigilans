import pandas as pd

# Baca file Excel
df = pd.read_excel('real_data_tweet_2025_fixed.xlsx')

print('Kolom:', list(df.columns))
print('\nShape:', df.shape)
print('\nPreview:')
print(df.head())
print('\nTypes:')
print(df.dtypes)