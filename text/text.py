import pandas as pd
from pandas.core import series

# data = [123, 234, 456,200,202]
#
# series = pd.Series(data)
# # , index=["a", "b", "c"]
# print(series.iloc[0])
# print(series[series > 200])


calories = {"Day 1":1750, "Day 2": 2100,"Day 3":1700}
series = pd.Series(calories)

print(series)
series.iloc[0] += 100

print("--------------------------------------")
print("比较大小")
print(series[series < 2000])


print("--------------------------------------")
print("遍历")
for i in range(1,4):
    print(series.loc[f"Day {i}"])

print("--------------------------------------")
character = {
    "Name": ["Alice", "Bob", "Lily"],
    "Age": [30, 25, 22]
}

df = pd.DataFrame(character, index=["A", "B", "C"])

#Add column
df["Job"] = ["Engineer", "Doctor", "Student"]

#Add row
new_row = pd.DataFrame([{"Name": "David", "Age": 35, "Job": "Teacher"}])
# , index=["D"]
df = pd.concat([df, new_row])
print(df.loc["A"])
print("--------------------------------------")
print(df)



#df = pd.read_json()
#df = pd.read_csv()
#默认前后5行
#df[["", "", ""]].to_string()打印全部数据
# df["col"]
# 取 一列（Series）
# df[["col"]]
# 取 子表（DataFrame）
# df[["A","B"]]
# 取 多列子表



