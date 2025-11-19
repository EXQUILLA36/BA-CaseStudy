import pandas as pd # pyright: ignore[reportMissingModuleSource]
import matplotlib.pyplot as plt # pyright: ignore[reportMissingModuleSource]
import openpyxl # pyright: ignore[reportMissingModuleSource]


class caseStudy_one:
    def __init__(self):
        self.df = pd.read_csv('data/data.csv', encoding='latin1')
        cd = self.data_cleaning(self.df)
        self.trends_data(cd)
        rfm = self.rfm_data(cd)
        self.clv_data(rfm)
        self.customer_segmentation(rfm)

    def data_cleaning(self, df):
        print("Duplicate rows before cleaning:", df.duplicated().sum())
        print("Missing Field rows before cleaning:\n", df.isnull().sum())

        # Data cleaning procedure. Cleans the data for every duplicates,
        # Missing fields for customer, unitPrice, and Quantity. Fill 
        # missing descriptions with unknown. Theen.. prints it
        cd = df.drop_duplicates()
        cd = cd.dropna(subset=['CustomerID'])
        cd['Description'] = cd['Description'].fillna('Unknown')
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
            df = df.copy()
            df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

            last_date = df['InvoiceDate'].max() + pd.Timedelta(days=1) 
            last_purchase = df.groupby('CustomerID')['InvoiceDate'].max().reset_index()
            
            last_purchase['Recency'] = (last_date - last_purchase['InvoiceDate']).dt.days
            
            plt.figure(figsize=(7,5))
            plt.hist(last_purchase['Recency'], bins=30)
            plt.title("Recency Distribution")
            plt.xlabel("Recency (Days)")
            plt.ylabel("Number of Customers")
            plt.show()
            
            return last_purchase
            
        def frequency(df):
            # Same shit, group them by CustomerID saka InvoiceDate, then counts every unique invoice
            purchase_frequency = df.groupby('CustomerID')['InvoiceNo'].nunique().reset_index()
            purchase_frequency.columns = ['CustomerID', 'Frequency']
            
            plt.figure(figsize=(7,5))
            plt.hist(purchase_frequency['Frequency'], bins=20)
            plt.title("Frequency Distribution")
            plt.xlabel("Purchase Frequency")
            plt.ylabel("Number of Customers")
            plt.show()


            return purchase_frequency
        
        def monetary(df):
            # Same shit again, but this time, you get the total sales naman
            df = df.copy()
            df['TotalPrice'] = df['Quantity'] * df['UnitPrice']
            monetary = df.groupby('CustomerID')['TotalPrice'].sum().reset_index()
            monetary.columns = ['CustomerID', 'Monetary']
            
            plt.figure(figsize=(7,5))
            plt.hist(monetary['Monetary'], bins=30)
            plt.title("Monetary Distribution")
            plt.xlabel("Total Spend")
            plt.ylabel("Number of Customers")
            plt.show()

            
            return monetary
            
        # Then merges them into one table, save them in excel format
        rfm = recency(df)
        rfm = rfm.merge(frequency(df), on='CustomerID')
        rfm = rfm.merge(monetary(df), on='CustomerID')
        rfm.to_excel('output/RFM_Report.xlsx', index=False)
        print(rfm)
        
        return rfm
    
    # Gets the CLV (Customer Lifetime Value) data
    def clv_data(self, rfm):
        # This calculate the Customer Lifetime Value (CLV) for each
        # customer based on the RFM (Recency, Frequency, Monetary) analysis
        rfm['AOV'] = rfm['Monetary'] / rfm['Frequency']
        rfm['CLV'] = rfm['AOV'] * rfm['Frequency'] * 1
        
        top_clv = rfm.sort_values('CLV', ascending=False).head(10)

        plt.figure(figsize=(10,5))
        plt.bar(top_clv['CustomerID'].astype(str), top_clv['CLV'])
        plt.title("Top 10 Customers by CLV")
        plt.xlabel("Customer ID")
        plt.ylabel("CLV")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()
        
        rfm[['CustomerID', 'AOV', 'CLV']].to_excel('output/CLV_Report.xlsx', index=False)
    
    def customer_segmentation(self, rfm):
        # Score each RFM component
        # 1. Score each RFM component safely
        rfm['R_score'] = pd.qcut(rfm['Recency'], 5, labels=[5,4,3,2,1], duplicates='drop').astype(int)
        rfm['F_score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
        rfm['M_score'] = pd.qcut(rfm['Monetary'].rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)

        # 2. Combine into RFM score
        rfm['RFM_Score'] = rfm['R_score'] + rfm['F_score'] + rfm['M_score']

        # 3. Then segment
        def segment_customer(row):
            if row['RFM_Score'] >= 13:
                return "Best Customers"
            elif row['RFM_Score'] >= 10:
                return "Loyal Customers"
            elif row['RFM_Score'] >= 7:
                return "Promising"
            elif row['RFM_Score'] >= 4:
                return "At Risk"
            else:
                return "Lost Customers"

        rfm['Segment'] = rfm.apply(segment_customer, axis=1)

        # Export to Excel
        rfm.to_excel('output/Customer_Segmentation.xlsx', index=False)

        # Visualization
        seg_counts = rfm['Segment'].value_counts()

        plt.figure(figsize=(10,5))
        plt.bar(seg_counts.index, seg_counts.values)
        plt.title("Customer Segmentation Distribution")
        plt.xlabel("Segment")
        plt.ylabel("Number of Customers")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

        return rfm


caseStudy_one()
