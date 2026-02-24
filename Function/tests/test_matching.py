import unittest
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from function_app import DataMatcher, DatabaseClient


class AlgoTest(unittest.TestCase):

    def setUp(self):
        db_client = DatabaseClient()
        self.database = db_client.load_database()

        self.test_data = {
            "FirstName": "Anna",
            "LastName": "Muster",
            "Street": "Hauptstraße",
            "HouseNumber": "12a",
            "PostalCode": "10115",
            "City": "Berlin",
            "Country": "Deutschland",
            "Mail": "anna.muster@example.com",
            "Telephone": "+49301234567#"
        }


    def test_check_full_match(self):
        processor = DataMatcher(self.database, self.test_data)
        customer_id = processor.check_full_match()
        self.assertIsNotNone(customer_id) 

    def test_check_first_last_mail_tel_match(self):
        processor = DataMatcher(self.database, self.test_data)
        customer_id = processor.check_first_last_mail_tel_match()
        self.assertIsNotNone(customer_id)

    def test_check_mail_tel_match(self):
        processor = DataMatcher(self.database, self.test_data)
        customer_id = processor.check_mail_tel_match()
        self.assertIsNotNone(customer_id)

    def test_check_first_last_address(self):
        processor = DataMatcher(self.database, self.test_data)
        customer_id = processor.check_first_last_address()
        self.assertIsNotNone(customer_id)

    def test_check_first_last_tel(self):
        processor = DataMatcher(self.database, self.test_data)
        customer_id = processor.check_first_last_tel()
        self.assertIsNotNone(customer_id)


if __name__ == '__main__':
    unittest.main()
