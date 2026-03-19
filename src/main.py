import polars as pl
import pyodbc

#print(pyodbc.drivers())

conn_str=(
    r'DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};'
    r'DBQ=C:/Users/Public/LBNL/WINDOW7.8/w7 Pre-Version-7.8.71.mdb;'
)

with pyodbc.connect(conn_str) as conn:
    cursor = conn.cursor()

    #list all tables
    for row in cursor.tables():
        print(f"Table name: {row.table_name}")

    #select all glazing systems
    cursor.execute('SELECT * FROM glzSys')
    print(cursor.description) #returns other information about field such as constraints and datatype
    columns = [column[0] for column in cursor.description]

    rows=[]
    for row in cursor.fetchall():
        print(row)
        rows.append(list(row))

df=pl.DataFrame(rows,schema=columns)

#test filtering data in polars; notice sql like syntax in which polars objects represent parts of the database schema
df_filtered = df.filter(
    pl.col("UvalCenterWinter").is_not_null() & (pl.col("ID") > 50)
)
print(df)
print(df_filtered)

#select only specific columns from results
u_values_by_id = df.select([pl.col("ID"),pl.col("UvalCenterWinter")])
print(u_values_by_id)


print(df.select(pl.col("ID").sum()).item()) #test aggregating

# test group by aggregating; the operations happen in this order ->
# we add a column to df called ids_by_tens which has the value of ID // 10 * 10
# we apply the group_by function to this new dataframe which returns a GroupedDataFrame object, which will be the precursor to aggregations
# we call .agg function on our grouped dataframe and we dictate which aggregation function we want to apply per group and the name of field
# the original groupby column and our aliased aggregate column is returned
df_by_tens=df.with_columns([
    (pl.col("ID") // 10 * 10).alias("ids_by_tens")
    ]).group_by("ids_by_tens").agg([
    pl.col("UvalCenterWinter").mean().alias("mean_u_value")
])

sorted_df_by_tens=df_by_tens.sort(pl.col("ids_by_tens"))

print(df_by_tens)
print(sorted_df_by_tens)
