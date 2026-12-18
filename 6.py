import pandas as pd
pd.set_option('display.max_columns', None)
data = pd.read_csv('titanic.csv')
data['FamilySize'] = data['SibSp'] + data['Parch'] + 1
print(data.loc[888, 'FamilySize'])