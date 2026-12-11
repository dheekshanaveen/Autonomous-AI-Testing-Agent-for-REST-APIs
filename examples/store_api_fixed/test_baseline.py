import tempfile
import os
import unittest
import server

class HappyPath(unittest.TestCase):
    def setUp(self):
        self.previous = os.getcwd()
        self.temp = tempfile.TemporaryDirectory()
        os.chdir(self.temp.name)
        server.initialize()

    def tearDown(self):
        os.chdir(self.previous)
        self.temp.cleanup()

    def test_create_and_read_own_purchase(self):
        status, purchase = server.create_purchase('customer-1', {'item': 'Keyboard', 'total': 12000})
        self.assertEqual(status, 201)
        status, actual = server.read_purchase('customer-1', purchase['id'])
        self.assertEqual(status, 200)
        self.assertEqual(actual, purchase)

    def test_reject_invalid_total(self):
        self.assertEqual(server.create_purchase('customer-1', {'item': 'Keyboard', 'total': -1})[0], 422)

if __name__ == '__main__':
    unittest.main()
