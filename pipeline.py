import pandas as pd
# from datetime import datetime
import sys



print(f"Running script for date {sys.argv[1]}")
df = pd.DataFrame({"a":[1,2,3],"b":[4,5,6]})

# day = datetime.now().date()

df.to_parquet(f"./output_day_{sys.argv[1]}.parquet")