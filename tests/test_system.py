import unittest,tempfile,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from models import *
from storage import Repository, ValidationError, AccessDenied
class SystemTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.db=Repository(pathlib.Path(self.tmp.name)/'test.sqlite3')
 def tearDown(self):self.tmp.cleanup()
 def test_catalog(self):
  x=self.db.public_catalog();self.assertEqual((len(x['stalls']),len(x['items'])),(1,6))
 def test_menu_encapsulation(self):
  x=MenuItem('L1','Laksa','Classic',9,'Laksa')
  with self.assertRaises(HawkerError):x.update_price(-50)
 def test_basket(self):
  b=Customer('C1','Tester','').place_order();b.add_item(MenuItem('L1','Laksa','Classic',9,'Laksa'),2);self.assertEqual(b.calculate_total(),18)
 def test_fulfillment(self):
  self.assertEqual(self.db.place_order({"lines":[{"id":"L1","qty":1}]})["fee_sen"],0);self.assertEqual(self.db.place_order({"lines":[{"id":"L1","qty":1}],"mode":"table","table":12})["fee_sen"],100)
  with self.assertRaises(ValidationError):self.db.place_order({"lines":[{"id":"L1","qty":1}],"mode":"table","table":88})
 def test_payment_polymorphism(self):
  for payment in (CardPayment('P1',10,'1234'),QRPayment('P2',10,'QR1'),EWalletPayment('P3',10,'Wallet')):self.assertTrue(payment.process_payment())
 def test_login(self):
  self.assertEqual(self.db.login('stallS01','1234')['stall_id'],'S01')
  with self.assertRaises(AccessDenied):self.db.login('stallS01','bad')
 def test_single_stall_queue(self):
  o=self.db.place_order({'lines':[{'id':'L1','qty':2},{'id':'L2','qty':1}],'mode':'pickup','payment':'demo_qr'})
  self.assertEqual(len(o['tickets']),1);self.assertEqual(o['status'],'QUEUED')
  self.assertEqual(len(o['lines']),2)
 def test_counter_sequence(self):
  o=self.db.place_order({'lines':[{'id':'L1','qty':1}],'mode':'table','table':12,'payment':'counter'})
  self.assertEqual(o['status'],'AWAITING_PAYMENT');t=o['tickets'][0]
  with self.assertRaises(ValidationError):self.db.staff_update(self.db.login('stallS01','1234'),t['id'],'READY')
  staff=self.db.login('stallS01','1234')
  for a in ('PAY','PREPARING','READY','COLLECTED'):self.db.staff_update(staff,t['id'],a)
  self.assertEqual(self.db.order(o['token'])['status'],'COLLECTED')
 def test_isolation(self):
  o=self.db.place_order({'lines':[{'id':'L1','qty':1}],'payment':'demo_card'})
  with self.assertRaises(AccessDenied):self.db.staff_update({'role':'stall','stall_id':'OTHER'},o['tickets'][0]['id'],'PREPARING')
 def test_stock(self):
  with self.assertRaises(ValidationError):self.db.place_order({'lines':[{'id':'L1','qty':21}]})
 def test_member_points(self):
  member=self.db.create_member('Student Tester','student_tester','Testing123!');self.db.place_order({'lines':[{'id':'L1','qty':2}],'member_id':member['id'],'payment':'demo_card'})
  self.assertEqual(self.db.member(member['id'])['points'],10)
 def test_private_menu(self):
  with self.assertRaises(AccessDenied):self.db.update_menu({'role':'stall','stall_id':'OTHER'},'L1',price_sen=700)
 def test_payment_fee(self):
  o=self.db.place_order({'lines':[{'id':'L1','qty':1}],'mode':'table','table':5,'payment':'demo_qr'});self.assertEqual(o['total_sen'],1000)
if __name__=='__main__':unittest.main()
