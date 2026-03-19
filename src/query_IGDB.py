import pyodbc
import polars as pl

#print(pyodbc.drivers())

conn_str=(
    r'DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};'
    r'DBQ=C:/Users/Public/LBNL/WINDOW7.8/w7 Pre-Version-7.8.71.mdb;'
)


def execute_query_retrieve_results(sql_query:str,connection_string:str)->pl.DataFrame:
    with pyodbc.connect(conn_str) as conn:
        cursor = conn.cursor()
        cursor.execute(sql_query)

        columns=[column[0] for column in cursor.description]
        results=[]
        for row in cursor.fetchall():
            results.append(list(row))
        return pl.DataFrame(results, schema=columns)


#user created glazing table:GlzSys
#gaps associated with user created glazing systems:GapList
#glass assoicated with user created glazing systems:GlassList
#IGDB:Glass


# execute_query_retrieve_results('SELECT TOP 5 * FROM Glass',conn_str)
keywords_or=[]
keywords_and=["Clear"]
manufacturers=["Guardian"]

#construct query string
query_string=(
   "SELECT TOP 50 * "
   "FROM Glass "
   " WHERE"
)
if len(keywords_and)+len(keywords_or)>0:
    if len(keywords_or)>0:
        query_string+="("+" ".join([f" (Name LIKE '%{keyword}%' OR ProductName LIKE '%{keyword}%') OR" for keyword in keywords_or])[:-3]+")"
    if len(keywords_and)>0:
        if len(keywords_or)>0:
            query_string+=" AND "
        query_string+="("+" ".join([f" (Name LIKE '%{keyword}%' OR ProductName LIKE '%{keyword}%') AND" for keyword in keywords_and])[:-4]+")"
    if len(manufacturers)>0:
        query_string+=" AND ("+" ".join([f" Manufacturer LIKE '%{manufacturer}%' OR" for manufacturer in manufacturers])[:-3]+")"
else:
    raise ValueError("No keywords provided")
print(query_string)

df = execute_query_retrieve_results(sql_query=query_string,connection_string=conn_str)

print(df)

df_cols=df.select(["ID","Name","ProductName","Manufacturer","Thickness"])

#configuration for printing
pl.Config.set_tbl_rows(-1) #displays all rows on print
pl.Config.set_fmt_str_lengths(500) #set so all cell contents are displayed
print(df_cols)