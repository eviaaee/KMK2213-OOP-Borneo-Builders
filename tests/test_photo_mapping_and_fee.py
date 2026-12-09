import unittest, json, tempfile
from pathlib import Path
from PIL import Image
from storage import Repository
ROOT=Path(__file__).resolve().parents[1]
class PhotoFeeTests(unittest.TestCase):
 def test_one_ringgit(self):
  with tempfile.TemporaryDirectory() as d:
   db=Repository(Path(d)/'test.sqlite3')
   for mode,fee in [('pickup',0),('table',100)]:
    order=db.place_order({'lines':[{'id':'L1','qty':1}],'mode':mode,'table':12})
    self.assertEqual(order['fee_sen'],fee)
 def test_each_menu_has_unique_filename(self):
  items=json.loads((ROOT/'catalog.json').read_text())['items']
  self.assertEqual(len(items),6)
  self.assertEqual(len({x['image'] for x in items}),6)
  for item in items:
   with Image.open(ROOT/'static/photos'/item['image']) as photo:photo.verify()
 def test_laksa_categories_and_portions(self):
  items=json.loads((ROOT/'catalog.json').read_text())['items']
  self.assertEqual({x['category'] for x in items},{'Standard Laksa','Laksa Pattaya'})
  for category in ('Standard Laksa','Laksa Pattaya'):
   self.assertEqual({x['item_name'] for x in items if x['category']==category},{f'{category} ({size})' for size in ('Normal','Medium','Big')})
