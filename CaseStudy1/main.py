import pandas as pd # pyright: ignore[reportMissingModuleSource]
import matplotlib.pyplot as plt # pyright: ignore[reportMissingModuleSource]
import openpyxl # pyright: ignore[reportMissingModuleSource]


class caseStudy_one:
    def __init__(self):
        self.df = pd.read_csv('data/data.csv', encoding='latin1')
        cd = self.data_cleaning(self.df)
        self.trends_data(cd)
        self.rfm = self.rfm_data(cd)

    def data_cleaning(self, df):
        print("Duplicate rows before cleaning:", df.duplicated().sum())
        print("Missing Field rows before cleaning:\n", df.isnull().sum())

        # Data cleaning procedure. Cleans the data for every duplicates,
        # Missing fields for customer, unitPrice, and Quantity. Fill 
        # missing descriptions with unknown. Theen.. prints it
        cd = df.drop_duplicates()
        cd = cd.dropna(subset=['CustomerID'])
        cd['Descrition'] = cd['Description'].fillna('Unknown')
        cd = cd[cd['UnitPrice'] > 0]
        cd = cd[cd['Quantity'] > 0]
        cd = cd[~cd['InvoiceNo'].str.startswith('C')]
        
        print("\n====================================\n")
        
        print("Duplicate rows after cleaning:", cd.duplicated().sum())
        print("Missing Field rows after cleaning:\n", cd.isnull().sum())
        print("Rows after cleaning:", len(cd))
        
        return cd

    def trends_data(self, df):
        # Creates a new column, then calculates total 
        # sale by row using the quantity and unit price
        df['Sales'] = df['Quantity'] * df['UnitPrice']
        
        # Formats date to a readable format
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
        df['Year'] = df['InvoiceDate'].dt.year
        df['Month'] = df['InvoiceDate'].dt.month
        df['YearMonth'] = df['InvoiceDate'].dt.to_period('M')

        # Groups the total sales based total sales for each month
        monthly_sales = df.groupby('YearMonth')['Sales'].sum()
        
        monthly_sales.plot(kind='line', figsize=(10,5))
        plt.title("Monthly Sales Trend")
        plt.xlabel("Month")
        plt.ylabel("Total Sales")
        plt.grid(True)
        plt.show()
        plt.pause(0.001)
        
    # Gets the RFM Data (Recency, Frequency, Monetary)
    def rfm_data(self, df):
        def recency(df):
            # Gets their last purchase date then minus it by 
            # the current date, then there we get the recency 
            # (pag di mo pa ire naintindihan, ay nako ka talaga Ace)
            df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

            last_date = df['InvoiceDate'].max() + pd.Timedelta(days=1) 
            last_purchase = df.groupby('CustomerID')['InvoiceDate'].max().reset_index()
            
            last_purchase['Recency'] = (last_date - last_purchase['InvoiceDate']).dt.days
            
            return last_purchase
            
        def frequency(df):
            # Same shit, group them by CustomerID saka InvoiceDate, then counts every unique invoice
            purchase_frequency = df.groupby('CustomerID')['InvoiceDate'].nunique().reset_index()
            purchase_frequency.columns = ['CustomerID', 'Frequency']

            return purchase_frequency
        
        def monetary(df):
            # Same shit again, but this time, you get the total sales naman
            monetary = df.groupby('CustomerID')['Sales'].sum().reset_index()
            monetary.columns = ['CustomerID', 'Monetary']
            
            return monetary
            
        # Then merges them into one table, save them in excel format
        rfm = recency(df).merge(frequency(df),on='CustomerID')
        rfm = recency(df).merge(monetary(df),on='CustomerID')
        rfm.to_excel('output/RFM_Report.xlsx', index=False)
        print(rfm)
        
        return rfm


caseStudy_one()
