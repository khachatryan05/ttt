import pandas as pd
pd.set_option('display.max_columns', None)
data = pd.read_csv('titanic.csv')
new_data = data.dropna()
print(data.describe())
ml = data[data.Sex== 'male']
print((data.Sex == 'male').sum())
print((data.Pclass == 1).sum())