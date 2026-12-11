import tempfile,unittest
from pathlib import Path
from storage import Repository,AccessDenied,ValidationError
from models import StockError
from tour import inventory,lesson
class ProfessionalUpgradeTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.path=Path(self.temp.name)/'test.sqlite';self.db=Repository(self.path);self.staff=self.db.login('staff','1234')
 def test_credentials_repair(self):
  with self.db.connect() as c:c.execute("UPDATE accounts SET hash='obsolete' WHERE username='admin'")
  self.assertEqual(Repository(self.path).login(' ADMIN ',' 1234 ')['role'],'admin')
  with self.assertRaises(AccessDenied):self.db.login('staff','wrong')
 def test_recipe_deduction_and_supply(self):
  before=self.db.inventory(self.staff)['ingredients'][0]['stock'];order=self.db.place_order({'lines':[{'id':'L1','qty':2}],'payment':'counter'});self.assertEqual(self.db.inventory(self.staff)['ingredients'][0]['stock'],before-2);self.assertEqual(self.db.public_catalog()['items'][0]['stock'],48)
  for action in ('PAY','PREPARING','READY','COLLECTED'):self.db.staff_update(self.staff,order['tickets'][0]['id'],action)
  self.assertEqual(self.db.order(order['token'])['status'],'COLLECTED');self.assertEqual(self.db.inventory(self.staff)['ingredients'][0]['stock'],before-2)
  po=self.db.order_supply(self.staff,'I1',100);self.db.receive_supply(self.staff,po['id']);self.assertEqual(self.db.inventory(self.staff)['ingredients'][0]['stock'],before+98)
  with self.assertRaises(ValidationError):self.db.receive_supply(self.staff,po['id'])
 def test_ingredient_shortage_rolls_back(self):
  with self.db.connect() as c:c.execute("UPDATE ingredients SET stock=0 WHERE id='I1'")
  with self.assertRaises(StockError):self.db.place_order({'lines':[{'id':'L1','qty':1}]})
  self.assertEqual(self.db.public_catalog()['items'][0]['stock'],50);self.assertEqual(self.db.staff_orders(self.staff),[])
 def test_inventory_permission(self):
  with self.assertRaises(AccessDenied):self.db.inventory({'role':'member'})
 def test_source_mapping(self):
  self.assertEqual(len(inventory()),25)
  for n in range(1,11):
   l=lesson(n);self.assertTrue(l['classes']);self.assertTrue(l['sources'])
   for src in l['sources']:self.assertTrue(src['code']);self.assertGreaterEqual(src['end'],src['start'])
