import azure.functions as func
from azure.identity import ManagedIdentityCredential, AzureCliCredential

import logging
import os
import struct
import pandas as pd
import pyodbc
import phonenumbers as pn
from dotenv import load_dotenv
import json
 
load_dotenv()

class DataMatcher:
    """
    Class for processing & matching data.
    """

    def __init__(self, database, input_data):
        self.database = database
        self.input_data = input_data
    
    def check_input_data(self):
        """
        Method to check if the input data is valid.
        """

        required_fields = ['FirstName', 'LastName', 'Street', 'HouseNumber', 'PostalCode', 'City', 'Country', 'Mail', 'Telephone']
        
        for field in required_fields:
            if field not in self.input_data or not self.input_data[field]:
                return False, field
        
        return True, None

    def check_full_match(self):
        """
        Method to check if every entry of the input data is a full match with the database.
        --> Customer exists 100%
        """
        print("Testing full match...")
        match = (
            (self.database['FirstName'] == self.input_data['FirstName']) &
            (self.database['LastName'] == self.input_data['LastName']) &
            (self.database['Street'] == self.input_data['Street']) &
            (self.database['HouseNumber'] == self.input_data['HouseNumber']) &
            (self.database['PostalCode'] == self.input_data['PostalCode']) &
            (self.database['City'] == self.input_data['City']) &
            (self.database['Country'] == self.input_data['Country']) &
            (self.database['Mail'] == self.input_data['Mail']) &
            (self.database['Telephone'] == self.input_data['Telephone'])
        )

        if match.any():
            matched_row = self.database[match].iloc[0]
            return matched_row['ID']
        else:
            return None

    def check_first_last_mail_tel_match(self):
        """
        Method to check if there is a partial match of first name, last name, mail & telephone.
        --> Customer exists with very high probability
        """

        match = (
            (self.database['FirstName'] == self.input_data['FirstName']) &
            (self.database['LastName'] == self.input_data['LastName']) &
            (self.database['Mail'] == self.input_data['Mail']) &
            (self.database['Telephone'] == self.input_data['Telephone'])
        )

        if match.any():
            matched_row = self.database[match].iloc[0]
            return matched_row['ID']
        else:
            return None

    def check_mail_tel_match(self):
        """
        Method to check if there is a partial match of mail & telephone.
        --> Customer exists with high probability
        """

        match = (
            (self.database['Mail'] == self.input_data['Mail']) &
            (self.database['Telephone'] == self.input_data['Telephone'])
        )

        if match.any():
            matched_row = self.database[match].iloc[0]
            return matched_row['ID']
        else:
            return None

    def check_first_last_address(self):
        """
        Method to check if there is a partial match of first_name, last_name & address.
        --> Customer exists with high probability
        """

        match = (
            (self.database['FirstName'] == self.input_data['FirstName']) &
            (self.database['LastName'] == self.input_data['LastName']) &
            (self.database['Street'] == self.input_data['Street']) &
            (self.database['HouseNumber'] == self.input_data['HouseNumber']) &
            (self.database['PostalCode'] == self.input_data['PostalCode']) &
            (self.database['City'] == self.input_data['City']) &
            (self.database['Country'] == self.input_data['Country'])
        )

        if match.any():
            matched_row = self.database[match].iloc[0]
            return matched_row['ID']
        else:
            return None

    def check_first_last_tel(self):
        """
        Method to check if there is a partial match of first_name, last_name & telephone.
        --> Customer exists with medium probability
        """

        match = (
            (self.database['FirstName'] == self.input_data['FirstName']) &
            (self.database['LastName'] == self.input_data['LastName']) &
            (self.database['Telephone'] == self.input_data['Telephone'])
        )

        if match.any():
            matched_row = self.database[match].iloc[0]
            return matched_row['ID']
        else:
            return None


class DatabaseClient:
    def __init__(self):
        self.server = os.getenv("SQL_SERVER")
        self.database = os.getenv("SQL_DATABASE")
        self.credential = self._get_credential()
        self.conn_string = self._build_conn_string()

    def _get_credential(self):
        """method, which retrive the credentials for the acces to the storage account
        Raises:
            Exception: No access to the credentials
        Returns:
            dict: credential-object from the azure-identity framework
        """

        try:
            if not os.getenv('MANAGED_IDENTITY_CLIENT_ID'):
                raise Exception('Missing MANAGED_IDENTITY_CLIENT_ID')
            return ManagedIdentityCredential(client_id=os.getenv('MANAGED_IDENTITY_CLIENT_ID'))
        except Exception as e:
            logging.warning(f"Falling back to AzureCliCredential: {e}")
            return AzureCliCredential()

    def _build_conn_string(self):
        """
        Method to build the connection string for the database.
        """

        return f'Driver={{ODBC Driver 18 for SQL Server}};Server=tcp:{self.server},1433;Database={self.database};Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30'

    def _get_conn(self):
        """
        Method to build the database connection.
        """

        token = self.credential.get_token("https://database.windows.net/.default").token.encode("UTF-16-LE")
        token_struct = struct.pack(f'<I{len(token)}s', len(token), token)
        return pyodbc.connect(self.conn_string, attrs_before={1256: token_struct})

    def load_database(self):
        """
        Method to load the database into a dataframe.
        """

        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM dbo.Customers")
            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()
            return pd.DataFrame.from_records(rows, columns=columns)

    def insert_customer(self, customer_data):
        """
        method to insert new customer and return the generated Customer ID.
        """
        
        conn = self._get_conn()

        customer_id = None
        try:
            cursor = conn.cursor()

            query = """
              INSERT INTO dbo.Customers (
                FirstName,
                LastName,
                Street,
                HouseNumber,
                PostalCode,
                City,
                Country,
                Mail,
                Telephone)
              OUTPUT INSERTED.ID
              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """

            cursor.execute(query,
              customer_data['FirstName'],
              customer_data['LastName'],
              customer_data['Street'],
              customer_data['HouseNumber'],
              customer_data['PostalCode'],
              customer_data['City'],
              customer_data['Country'],
              customer_data['Mail'],
              customer_data['Telephone']
            )
            customer_id = cursor.fetchone()[0]
            conn.commit()
        except Exception as e:
            print(f"Error while trying to insert customer data: {e}")
        finally:
            conn.close()
        
        return customer_id

    def get_customer_by_id(self, customer_id: int):
      """
      Method to get a customer by ID.
      """
      conn = self._get_conn()
      with conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM dbo.Customers WHERE ID = ?", customer_id)
        row = cursor.fetchone()
        
        if row:
          customer = { column[0]: row[i] for i, column in enumerate(cursor.description) }
          return customer
        else:
          raise ValueError(f"Customer with ID {customer_id} not found.")
        
    def get_customers(self):
      """Get all customers from the database.

      Returns:
        List[dict]: List of customers
      """
      customers = []
      conn = self._get_conn()
      with conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM dbo.Customers")
        
        for row in cursor.fetchall():
          customer = {column[0]: row[i] for i, column in enumerate(cursor.description)}
          customers.append(customer)
      return customers 


class DataNormalizer:
    def __init__(self, input_data):
        self.input_data = input_data


    def _normalize_telephone(self, telephone_number):
        """
        Helper method to normalize the telephone number.
        """
        telephone_number_str = str(telephone_number)
        try:
            number_converted = pn.parse(telephone_number_str, "DE")
            number_formatted = pn.format_number(number_converted, pn.PhoneNumberFormat.E164)
        except pn.NumberParseException as e:
            return False, str(e)
        return True, number_formatted


    def normalize_input(self):
        """
        Normalizes input data fields and validates telephone number.
        """
        for key, value in self.input_data.items():
            if key == 'Mail':
                self.input_data[key] = str(value).lower().strip()
            else:
                self.input_data[key] = str(value).strip().capitalize()

        is_valid, result = self._normalize_telephone(self.input_data.get('Telephone'))

        if not is_valid:
            return False, result
        else:
            self.input_data['Telephone'] = result
            return True, self.input_data


app = func.FunctionApp()


@app.route(route="matching", auth_level=func.AuthLevel.ANONYMOUS)
def matching(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')

    try:
        data = req.get_json()
    except ValueError:
        return func.HttpResponse('Invalid JSON', status_code=400)

    if data:
        db_client = DatabaseClient()
        database = db_client.load_database()

        normalizer = DataNormalizer(data)
        normalizer_is_valid, data = normalizer.normalize_input()

        if normalizer_is_valid is False:
            body = {
                "new_customer" : False,
                "data": {
                    "message": data,
                    "customer_id": None
                }
            }

            return func.HttpResponse(
                json.dumps(body),
                mimetype="application/json",
                status_code=400
            )

        processor = DataMatcher(database, data)
        
        input_is_valid, missing_field = processor.check_input_data()
        if input_is_valid is False:
            body = {
                "new_customer" : False,
                "data": {
                    "message": f"Input data is not complete",
                    "missing_field": missing_field,
                    "customer_id": None
                }
            }

            return func.HttpResponse(
                json.dumps(body),
                mimetype="application/json",
                status_code=400
            )


        customer_id = processor.check_full_match()
        if customer_id:
            body = {
                "new_customer" : False,
                "data": {
                    "message": "Full match found. Customer already exists in database.",
                    "customer_id": int(customer_id)
                }
            }

            return func.HttpResponse(
                json.dumps(body),
                mimetype="application/json",
                status_code=200
            )

        customer_id = processor.check_first_last_mail_tel_match()
        if customer_id:
            body = {
                "new_customer" : False,
                "data": {
                    "message": "Partial Match Case 1 found. Customer already exists in database.",
                    "customer_id": int(customer_id)
                }
            }

            return func.HttpResponse(
                json.dumps(body),
                mimetype="application/json",
                status_code=200
            )

        customer_id = processor.check_mail_tel_match()
        if customer_id:
            body = {
                "new_customer" : False,
                "data": {
                    "message": "Partial Match Case 2 found. Customer already exists in database.",
                    "customer_id": int(customer_id)
                }
            }

            return func.HttpResponse(
                json.dumps(body),
                mimetype="application/json",
                status_code=200
            )

        customer_id = processor.check_first_last_address()
        if customer_id:
            body = {
                "new_customer" : False,
                "data": {
                    "message": "Partial Match Case 3 found. Customer already exists in database.",
                    "customer_id": int(customer_id)
                }
            }

            return func.HttpResponse(
                json.dumps(body),
                mimetype="application/json",
                status_code=200
            )

        customer_id = processor.check_first_last_tel()
        if customer_id:
            body = {
                "new_customer" : False,
                "data": {
                    "message": "Partial Match Case 4 found. Customer already exists in database.",
                    "customer_id": int(customer_id)
                }
            }

            return func.HttpResponse(
                json.dumps(body),
                mimetype="application/json",
                status_code=200
            )

        try:
            customer_id = db_client.insert_customer(data)
            body = {
                "new_customer" : True,
                "data": {
                    "message": "No match found, new customer data has been successfully saved to the database.",
                    "customer_id": int(customer_id)
                }
            }

            return func.HttpResponse(
                json.dumps(body),
                mimetype="application/json",
                status_code=200
            )

        except Exception as e:
            body = {
                "new_customer" : True,
                "data": {
                    "message": f"Error while inserting data into database: {e}",
                    "customer_id": None
                }
            }

            return func.HttpResponse(
                json.dumps(body),
                mimetype="application/json",
                status_code=500
            )

    else:
        body = {
            "new_customer" : False,
            "data": {
                "message": f"No data provided in the request.",
                "customer_id": None
            }
        }
                
        return func.HttpResponse(
            json.dumps(body),
            mimetype="application/json",
            status_code=500
        )
      
@app.route(route="customers", methods=[func.HttpMethod.GET], auth_level=func.AuthLevel.ANONYMOUS)
def get_customers(req: func.HttpRequest) -> func.HttpResponse:
  """
  HTTP trigger to get all customers from the database.
  """
  
  logging.info('GET /customers request.')
    
  db_client = DatabaseClient()
  try:
    customers = db_client.get_customers()
    return func.HttpResponse(
      body=json.dumps(customers),
      status_code=200,
      mimetype="application/json"
    )
  except Exception as e:
    return func.HttpResponse(
      f"Error while retrieving customers: {e}", status_code=500
    )

@app.route(route="customer/{customer_id:int}", methods=[func.HttpMethod.GET], auth_level=func.AuthLevel.ANONYMOUS)
def get_customer_by_id(req: func.HttpRequest) -> func.HttpResponse:
  """HTTP trigger to get a customer by his ID."""

  logging.info('GET /customer/{customer_id} request.')
  
  customer_id = req.route_params.get("customer_id")
  db_client = DatabaseClient()
  try:
    customer = db_client.get_customer_by_id(customer_id)
    return func.HttpResponse(
      body=json.dumps(customer),
      status_code=200,
      mimetype="application/json"
    )
  except ValueError as e:
    return func.HttpResponse(
      str(e), status_code=404
    )
  except Exception as e:
    return func.HttpResponse(
      f"Error while retrieving customer: {e}", status_code=500
    )