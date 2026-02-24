import pyodbc
from azure.identity import ManagedIdentityCredential, AzureCliCredential
import logging
import os
import struct

connection_string = 'Driver={ODBC Driver 18 for SQL Server};Server=tcp:serveralbsigcintellic.database.windows.net,1433;Database=DatabaseAlbsigCintellic;Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30'

def get_credential() -> dict:
    """function, which retrive the credentials for the acces to the storage account
    Raises:
        Exception: No access to the credentials
    Returns:
        dict: credential-object from the azure-identity framework
    """

    credential = {}
    try:
        if not os.getenv('MANAGED_IDENTITY_CLIENT_ID'): raise Exception('The environment variable "MANAGED_IDENTITY_CLIENT_ID" is not set up or is empty.')
        credential = ManagedIdentityCredential(client_id=os.getenv('MANAGED_IDENTITY_CLIENT_ID')) 

        # get secret of middlewarespeicherkonto
        logging.info('Retrive credential for ManagedIdentityCredential')
    except Exception as e:
        logging.error(str(e))
        credential = AzureCliCredential() 
        # get secret of middlewarespeicherkonto
        logging.info('Retrive credential for AzureCliCredential')
    # return secret
    return credential

def get_conn():
    credential = get_credential()
    token_bytes = credential.get_token("https://database.windows.net/.default").token.encode("UTF-16-LE")
    token_struct = struct.pack(f'<I{len(token_bytes)}s', len(token_bytes), token_bytes)
    SQL_COPT_SS_ACCESS_TOKEN = 1256  # This connection option is defined by microsoft in msodbcsql.h
    conn = pyodbc.connect(connection_string, attrs_before={SQL_COPT_SS_ACCESS_TOKEN: token_struct})
    return conn

query = "INSERT INTO dbo.Customers (FirstName, LastName) VALUES ('Vorname', 'Nachname');" 
conn = get_conn()
cursor = conn.cursor()
cursor.execute(query)
conn.commit()
conn.close()