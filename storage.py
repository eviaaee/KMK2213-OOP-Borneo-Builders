"""SQLite persistence: records are rows, not extra Python UML classes."""
from pathlib import Path
import sqlite3,json,hashlib,secrets,datetime, re
from decimal import Decimal
from models import HawkerError, StockError, MenuItem, Customer, CardPayment, QRPayment, EWalletPayment, DiningTable, OrderStatus, TableStatus

class ValidationError(HawkerError): pass
class AccessDenied(HawkerError): pass

class LoyaltyPolicy:
 @staticmethod
 def points_for(total_sen): return (total_sen // 1500) * 10
ROOT=Path(__file__).resolve().parent

def digest(password,salt):return hashlib.pbkdf2_hmac('sha256',password.encode(),salt.encode(),120000).hex()
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
class ClosingConnection(sqlite3.Connection):
 """Commit or roll back on context exit, then always close the connection."""
 def __exit__(self, exc_type, exc_value, traceback):
  try:
   return super().__exit__(exc_type, exc_value, traceback)
  finally:
   self.close()

class Repository:
 def __init__(self,path=None):
  self.path=Path(path or ROOT/'data'/'126laksa.sqlite3');self.path.parent.mkdir(parents=True,exist_ok=True)
  self._init_schema()
 def connect(self):
  c=sqlite3.connect(self.path,timeout=12,factory=ClosingConnection)
  try:
   c.row_factory=sqlite3.Row
   c.execute('PRAGMA foreign_keys=ON')
   return c
  except BaseException:
   c.close()
   raise
 def _init_schema(self):
  with self.connect() as c:
   c.executescript('''CREATE TABLE IF NOT EXISTS stalls(id TEXT PRIMARY KEY,name TEXT,description TEXT,category TEXT);
   CREATE TABLE IF NOT EXISTS menu(id TEXT PRIMARY KEY,stall_id TEXT REFERENCES stalls(id),name TEXT,price_sen INTEGER,image TEXT,stock INTEGER,tag TEXT,description TEXT);
   CREATE TABLE IF NOT EXISTS accounts(username TEXT PRIMARY KEY,role TEXT,stall_id TEXT,salt TEXT,hash TEXT);
   CREATE TABLE IF NOT EXISTS members(id TEXT PRIMARY KEY,name TEXT,points INTEGER DEFAULT 0,total_sen INTEGER DEFAULT 0);
   CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT,reference TEXT UNIQUE,token TEXT UNIQUE,member_id TEXT,mode TEXT,table_number INTEGER,subtotal_sen INTEGER,fee_sen INTEGER,total_sen INTEGER,payment_mode TEXT,payment_status TEXT,status TEXT,created_at TEXT);
   CREATE TABLE IF NOT EXISTS order_lines(id INTEGER PRIMARY KEY,order_id INTEGER REFERENCES orders(id),stall_id TEXT,item_id TEXT,name TEXT,quantity INTEGER,price_sen INTEGER);
   CREATE TABLE IF NOT EXISTS queue_tickets(id INTEGER PRIMARY KEY,order_id INTEGER REFERENCES orders(id),stall_id TEXT,number INTEGER,status TEXT,UNIQUE(order_id,stall_id));
   CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,order_id INTEGER,stall_id TEXT,event TEXT,at TEXT);
   CREATE TABLE IF NOT EXISTS member_accounts(username TEXT PRIMARY KEY, member_id TEXT UNIQUE REFERENCES members(id),salt TEXT,hash TEXT);
   CREATE TABLE IF NOT EXISTS vouchers(code TEXT PRIMARY KEY,member_id TEXT REFERENCES members(id),points INTEGER,value_sen INTEGER,created_at TEXT,expires_at TEXT,used_order_id INTEGER);
   CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY AUTOINCREMENT,category TEXT,rating INTEGER,message TEXT,created_at TEXT,member_id TEXT);
   CREATE TABLE IF NOT EXISTS stall_discounts(stall_id TEXT PRIMARY KEY REFERENCES stalls(id),percent INTEGER DEFAULT 0,description TEXT DEFAULT '',active INTEGER DEFAULT 0);
   CREATE TABLE IF NOT EXISTS photo_credits(item_id TEXT PRIMARY KEY,credit TEXT);''')
   c.execute('CREATE TABLE IF NOT EXISTS dining_tables(table_number INTEGER PRIMARY KEY, seats INTEGER NOT NULL, order_id INTEGER REFERENCES orders(id))')
   c.executemany('INSERT OR IGNORE INTO dining_tables(table_number,seats) VALUES (?,4)', [(n,) for n in range(1,81)])
   for column,ddl in [('discount_sen','INTEGER DEFAULT 0'),('voucher_code','TEXT')]:
    if column not in [x['name'] for x in c.execute('PRAGMA table_info(orders)')]:c.execute(f'ALTER TABLE orders ADD COLUMN {column} {ddl}')
   if not c.execute('SELECT 1 FROM stalls LIMIT 1').fetchone():
    catalog=json.loads((ROOT/'catalog.json').read_text(encoding='utf-8'))
    for s in catalog['stalls']:
     c.execute('INSERT INTO stalls VALUES(?,?,?,?)',(s['stall_id'],s['stall_name'],s['owner_name'],'Laksa'))
    for x in catalog['items']:
     item=MenuItem.from_dict(x)
     c.execute('INSERT INTO menu VALUES(?,?,?,?,?,?,?,?)',(item.item_id,x['stall_id'],item.item_name,int(item.price*100),x['image'],50 if item.available else 0,item.category,item.description))
   for username,role,stall_id in [('admin','admin',None),('staff','stall','S01')]+[(f"stall{r['id']}",'stall',r['id']) for r in c.execute('SELECT id FROM stalls')]:
    old=c.execute('SELECT * FROM accounts WHERE username=?',(username,)).fetchone()
    if not old or old['hash']!=digest('1234',old['salt']) or old['role']!=role or old['stall_id']!=stall_id:
     salt=secrets.token_hex(12)
     c.execute('INSERT OR REPLACE INTO accounts VALUES (?,?,?,?,?)',(username,role,stall_id,salt,digest('1234',salt)))
   c.executescript("""CREATE TABLE IF NOT EXISTS ingredients(id TEXT PRIMARY KEY,stall_id TEXT,name TEXT,stock INTEGER,reorder_level INTEGER,supplier TEXT);
   CREATE TABLE IF NOT EXISTS recipes(item_id TEXT,ingredient_id TEXT,units INTEGER,PRIMARY KEY(item_id,ingredient_id));
   CREATE TABLE IF NOT EXISTS supply_orders(id INTEGER PRIMARY KEY AUTOINCREMENT,ingredient_id TEXT,quantity INTEGER,status TEXT,created_at TEXT,received_at TEXT,staff TEXT);
   CREATE TABLE IF NOT EXISTS ingredient_events(id INTEGER PRIMARY KEY,ingredient_id TEXT,change_qty INTEGER,balance INTEGER,reference TEXT,at TEXT);""")
   for iid,name,stock in [('I1','Rice vermicelli',450),('I2','Laksa broth',450),('I3','Shredded chicken',450),('I4','Prawns',450),('I5','Bean sprouts',450),('I6','Eggs',120)]:
    c.execute('INSERT OR IGNORE INTO ingredients VALUES (?,?,?,?,?,?)',(iid,'S01',name,stock,120,'Lot 180 Food Supplies'))
   for n in range(1,7):
    for j in range(1,7):
     units=(n-1)%3+1 if j in (1,2,3,4) else (2 if j==6 and n>=4 else 1)
     c.execute('INSERT OR IGNORE INTO recipes VALUES (?,?,?)',(f'L{n}',f'I{j}',units))
 def public_catalog(self):
  with self.connect() as c:
   stalls=[dict(x) for x in c.execute('SELECT * FROM stalls ORDER BY id')]
   items=[dict(x) for x in c.execute('SELECT * FROM menu ORDER BY id')]
   for item in items:
    capacity=c.execute('SELECT MIN(i.stock/r.units) FROM recipes r JOIN ingredients i ON i.id=r.ingredient_id WHERE r.item_id=?',(item['id'],)).fetchone()[0]
    item['ingredient_capacity']=capacity if capacity is not None else item['stock']
   photo_manifest={x['item_id']:x for x in json.loads((ROOT/'catalog.json').read_text(encoding='utf-8'))['items']}
   for item in items:
    match=photo_manifest.get(item['id'],{})
    item['image']=match.get('image',item['image'])
    item['photo_url']=match.get('photo_url','')
    if (ROOT/'static'/'photos'/f"custom_{item['id']}.jpg").is_file():
     item['image']=f"custom_{item['id']}.jpg"
     item['photo_url']=''
   with self.connect() as c:
    discounts=[dict(x) for x in c.execute('SELECT * FROM stall_discounts WHERE active=1 AND percent>0')]
   return {'stalls':stalls,'items':items,'discounts':discounts}
 def login(self,username,password):
  username=username.strip();password=password.strip()
  with self.connect() as c:
   a=c.execute('SELECT * FROM accounts WHERE lower(username)=lower(?)',(username,)).fetchone()
   if not a or not secrets.compare_digest(digest(password,a['salt']),a['hash']):raise AccessDenied('Incorrect credentials')
   return {'username':a['username'],'role':a['role'],'stall_id':a['stall_id']}
 def member(self,member_id):
  with self.connect() as c:
   row=c.execute('SELECT * FROM members WHERE id=?',(member_id,)).fetchone()
   return dict(row) if row else None
 def create_member(self,name,username=None,password=None):
  if not name.strip() or len(name)>70:raise ValidationError('Enter a name (1–70 characters)')
  if not username or not re.fullmatch(r'[a-zA-Z0-9_]{4,30}',username):raise ValidationError('Username must be 4–30 letters, numbers or underscores')
  if not password or len(password)<8:raise ValidationError('Password must contain at least 8 characters')
  with self.connect() as c:
   if c.execute('SELECT 1 FROM member_accounts WHERE username=?',(username,)).fetchone():raise ValidationError('Username already taken')
   mid='SC'+str(c.execute('SELECT COALESCE(MAX(CAST(SUBSTR(id,3) AS INTEGER)),200000)+1 FROM members').fetchone()[0]).zfill(6)
   salt=secrets.token_hex(12)
   c.execute('INSERT INTO members(id,name) VALUES (?,?)',(mid,name.strip()))
   c.execute('INSERT INTO member_accounts VALUES(?,?,?,?)',(username,mid,salt,digest(password,salt)))
  return self.member(mid)
 def member_login(self,username,password):
  with self.connect() as c:
   a=c.execute('SELECT * FROM member_accounts WHERE username=?',(username,)).fetchone()
   if not a or not secrets.compare_digest(digest(password,a['salt']),a['hash']):raise AccessDenied('Incorrect member username or password')
   return {'role':'member','username':a['username'],'member_id':a['member_id']}
 def member_dashboard(self,account):
  with self.connect() as c:
   m=c.execute('SELECT * FROM members WHERE id=?',(account['member_id'],)).fetchone()
   vouchers=[dict(x) for x in c.execute('SELECT * FROM vouchers WHERE member_id=? ORDER BY created_at DESC',(account['member_id'],))]
   orders=[dict(x) for x in c.execute('SELECT id,reference,created_at,total_sen,discount_sen,status,payment_status FROM orders WHERE member_id=? ORDER BY id DESC LIMIT 100',(account['member_id'],))]
   return {'member':dict(m),'vouchers':vouchers,'orders':orders,'username':account['username']}
 def redeem(self,account,tier):
  tiers={200:1000,300:2500,500:5000}
  if tier not in tiers:raise ValidationError('Choose 200, 300 or 500 points')
  with self.connect() as c:
   c.execute('BEGIN IMMEDIATE')
   member=c.execute('SELECT points FROM members WHERE id=?',(account['member_id'],)).fetchone()
   if member['points']<tier:raise ValidationError('Insufficient points')
   c.execute('UPDATE members SET points=points-? WHERE id=?',(tier,account['member_id']))
   code='LAKSA-'+secrets.token_hex(5).upper()
   created=datetime.datetime.now().astimezone();expires=created+datetime.timedelta(days=30)
   c.execute('INSERT INTO vouchers(code,member_id,points,value_sen,created_at,expires_at) VALUES(?,?,?,?,?,?)',(code,account['member_id'],tier,tiers[tier],created.isoformat(timespec='seconds'),expires.isoformat(timespec='seconds')))
  return {'code':code,'value_sen':tiers[tier],'expires_at':expires.isoformat(timespec='seconds')}
 def feedback(self,category,rating,message,member_id=None):
  if category not in ('Food quality','Service','Queue time','Website','New idea','Other'):raise ValidationError('Choose feedback category')
  if not isinstance(rating,int) or not 1<=rating<=5:raise ValidationError('Rating must be 1–5')
  if not 5<=len(message.strip())<=1200:raise ValidationError('Feedback must have 5–1200 characters')
  with self.connect() as c:
   c.execute('INSERT INTO feedback(category,rating,message,created_at,member_id) VALUES(?,?,?,?,?)',(category,rating,message.strip(),now(),member_id))
  return {'ok':True,'message':'Thanks for helping us improve!'}
 def feedback_list(self,account):
  if account['role']!='admin':raise AccessDenied('Administrator only')
  with self.connect() as c:return [dict(x) for x in c.execute('SELECT id,category,rating,message,created_at FROM feedback ORDER BY id DESC LIMIT 100')]
 def set_discount(self,account,stall_id,percent,description):
  if account['role']!='admin' and account['stall_id']!=stall_id:raise AccessDenied('Not your stall')
  if not isinstance(percent,int) or not 0<=percent<=50:raise ValidationError('Discount must be 0–50%')
  with self.connect() as c:
   c.execute('INSERT INTO stall_discounts(stall_id,percent,description,active) VALUES(?,?,?,?) ON CONFLICT(stall_id) DO UPDATE SET percent=excluded.percent,description=excluded.description,active=excluded.active',(stall_id,percent,str(description)[:100],int(percent>0)))
  return {'ok':True}
 def finance(self,account,day):
  try:datetime.date.fromisoformat(day)
  except ValueError:raise ValidationError('Invalid date')
  with self.connect() as c:
   clause=' AND l.stall_id=?' if account['role']=='stall' else ''
   rows=[dict(x) for x in c.execute('SELECT o.reference,o.created_at,o.payment_status,o.mode,l.stall_id,l.name,l.quantity,l.price_sen FROM orders o JOIN order_lines l ON l.order_id=o.id WHERE substr(o.created_at,1,10)=?'+clause+' ORDER BY o.id,l.id',[day]+([account['stall_id']] if clause else []))]
   return rows
 def receipt(self,account,order_id):
  with self.connect() as c:
   o=c.execute('SELECT * FROM orders WHERE id=?',(order_id,)).fetchone()
   if not o:raise ValidationError('Receipt not found')
   if account['role']=='member' and o['member_id']!=account['member_id']:raise AccessDenied('Not your receipt')
   if account['role']=='stall' and not c.execute('SELECT 1 FROM order_lines WHERE order_id=? AND stall_id=?',(order_id,account['stall_id'])).fetchone():raise AccessDenied('Not your stall receipt')
   lines=[dict(x) for x in c.execute('SELECT * FROM order_lines WHERE order_id=?'+(' AND stall_id=?' if account['role']=='stall' else ''),([order_id,account['stall_id']] if account['role']=='stall' else [order_id]))]
   return dict(o),lines
 def place_order(self,payload):
  lines=payload.get('lines',[])
  if not isinstance(lines,list) or not 1<=len(lines)<=50:raise ValidationError('Choose 1–50 menu lines')
  quantities={}
  for l in lines:
   try:i=str(l['id']);q=l['qty'];assert type(q) is int
   except (KeyError,TypeError,ValueError,AssertionError):raise ValidationError('Invalid menu item or quantity')
   if q<1 or q>20:raise ValidationError('Each item quantity must be 1–20')
   quantities[i]=quantities.get(i,0)+q
  if any(q>20 for q in quantities.values()):raise ValidationError('Maximum 20 per menu item')
  mode=payload.get('mode','pickup');table=payload.get('table')
  if mode not in ('pickup','table'):raise ValidationError('Select self-collection or table delivery')
  if mode=='table':
   try:table=int(table)
   except (TypeError,ValueError):raise ValidationError('Enter table number 1–80')
   if not 1<=table<=80:raise ValidationError('Enter table number 1–80')
  else:table=None
  payment=payload.get('payment','counter')
  if payment not in ('counter','demo_qr','demo_card','demo_wallet'):raise ValidationError('Invalid payment method')
  member_id=str(payload.get('member_id') or '').strip().upper() or None
  voucher_code=str(payload.get('voucher_code') or '').strip().upper() or None
  with self.connect() as c:
   c.execute('BEGIN IMMEDIATE')
   if member_id and not c.execute('SELECT 1 FROM members WHERE id=?',(member_id,)).fetchone():raise ValidationError('Member ID not found')
   found={}
   for i,q in quantities.items():
    x=c.execute('SELECT * FROM menu WHERE id=?',(i,)).fetchone()
    if not x:raise ValidationError(f'Unknown menu item {i}')
    if x['stock']<q:raise StockError(f'{x["name"]}: only {x["stock"]} left')
    found[i]=x
   requirements={}
   for i,q in quantities.items():
    for recipe in c.execute('SELECT * FROM recipes WHERE item_id=?',(i,)):
     key=recipe['ingredient_id'];requirements[key]=requirements.get(key,0)+q*recipe['units']
   for key,qty in requirements.items():
    ing=c.execute('SELECT * FROM ingredients WHERE id=?',(key,)).fetchone()
    if ing['stock']<qty:raise StockError(f"Insufficient ingredient stock: {ing['name']}")
   customer=Customer(member_id or 'GUEST','Guest','')
   dining_table=None
   if table:
    row=c.execute('SELECT * FROM dining_tables WHERE table_number=?',(table,)).fetchone()
    dining_table=DiningTable(table,row['seats'])
    if row['order_id'] is not None:dining_table.status=TableStatus.OCCUPIED
    dining_table.assign_table(payload.get('party_size',1))
   order=customer.place_order(dining_table)
   for i,q in quantities.items():
    x=found[i]
    order.add_item(MenuItem(i,x['name'],x['description'],Decimal(x['price_sen'])/100,x['tag'],x['stock']>0),q)
   order.confirm()
   subtotal=int(order.calculate_total()*100);fee=100 if mode=='table' else 0
   discounts={r['stall_id']:r['percent'] for r in c.execute('SELECT stall_id,percent FROM stall_discounts WHERE active=1')}
   stall_discount=sum((found[i]['price_sen']*q*discounts.get(found[i]['stall_id'],0))//100 for i,q in quantities.items())
   voucher_discount=0
   if voucher_code:
    v=c.execute('SELECT * FROM vouchers WHERE code=?',(voucher_code,)).fetchone()
    if not member_id or not v or v['member_id']!=member_id or v['used_order_id'] is not None or datetime.datetime.fromisoformat(v['expires_at'])<=datetime.datetime.now().astimezone():raise ValidationError('Voucher invalid, expired, used or not owned by member')
    voucher_discount=min(v['value_sen'],subtotal-stall_discount)
   discount=stall_discount+voucher_discount;total=max(0,subtotal+fee-discount)
   ref='126-'+datetime.datetime.now().strftime('%y%m%d')+'-'+secrets.token_hex(3).upper();token=secrets.token_urlsafe(24)
   paid=payment!='counter'
   if paid and total>0:
    amount=Decimal(total)/100
    processor={'demo_card':lambda:CardPayment(ref,amount,'1234'),'demo_qr':lambda:QRPayment(ref,amount,ref),'demo_wallet':lambda:EWalletPayment(ref,amount,'Local Wallet')}[payment]()
    paid=processor.process_payment()
    if not paid: raise ValidationError('Payment could not be recorded')
   status='QUEUED' if paid else 'AWAITING_PAYMENT'
   cur=c.execute('INSERT INTO orders(reference,token,member_id,mode,table_number,subtotal_sen,fee_sen,total_sen,payment_mode,payment_status,status,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',(ref,token,member_id,mode,table,subtotal,fee,total,payment,'SIMULATED_PAID' if paid else 'COUNTER_PENDING',status,now()))
   oid=cur.lastrowid;stalls=set()
   for key,qty in requirements.items():
    c.execute('UPDATE ingredients SET stock=stock-? WHERE id=?',(qty,key))
    balance=c.execute('SELECT stock FROM ingredients WHERE id=?',(key,)).fetchone()[0]
    c.execute('INSERT INTO ingredient_events(ingredient_id,change_qty,balance,reference,at) VALUES (?,?,?,?,?)',(key,-qty,balance,ref,now()))
   if table:c.execute('UPDATE dining_tables SET order_id=? WHERE table_number=?',(oid,table))
   c.execute('UPDATE orders SET discount_sen=?,voucher_code=? WHERE id=?',(discount,voucher_code,oid))
   if voucher_code:c.execute('UPDATE vouchers SET used_order_id=? WHERE code=?',(oid,voucher_code))
   for i,q in quantities.items():
    x=found[i];stalls.add(x['stall_id'])
    c.execute('INSERT INTO order_lines(order_id,stall_id,item_id,name,quantity,price_sen) VALUES (?,?,?,?,?,?)',(oid,x['stall_id'],i,x['name'],q,x['price_sen']))
    c.execute('UPDATE menu SET stock=stock-? WHERE id=?',(q,i))
   for sid in sorted(stalls):
    number=c.execute('SELECT COALESCE(MAX(number),0)+1 FROM queue_tickets WHERE stall_id=?',(sid,)).fetchone()[0]
    c.execute('INSERT INTO queue_tickets(order_id,stall_id,number,status) VALUES (?,?,?,?)',(oid,sid,number,status))
    c.execute('INSERT INTO events(order_id,stall_id,event,at) VALUES (?,?,?,?)',(oid,sid,status,now()))
   if paid and member_id:c.execute('UPDATE members SET points=points+?,total_sen=total_sen+? WHERE id=?',(LoyaltyPolicy.points_for(total),total,member_id))
  return self.order(token)
 def list_tables(self):
  with self.connect() as c:
   return [{'table_number':r['table_number'],'seats':r['seats'],'status':'OCCUPIED' if r['order_id'] is not None else 'AVAILABLE'} for r in c.execute('SELECT * FROM dining_tables ORDER BY table_number')]
 def release_table(self,account,table):
  if account.get('role')!='admin':raise AccessDenied('Administrator only')
  with self.connect() as c:
   c.execute('BEGIN IMMEDIATE')
   row=c.execute('SELECT * FROM dining_tables WHERE table_number=?',(table,)).fetchone()
   if not row or row['order_id'] is None:raise ValidationError('Table is not occupied')
   order=c.execute('SELECT status FROM orders WHERE id=?',(row['order_id'],)).fetchone()
   if order['status']!='COLLECTED':raise ValidationError('Complete the order before releasing its table')
   model=DiningTable(table,row['seats']);model.status=TableStatus.OCCUPIED;model.release_table()
   if model.status==TableStatus.AVAILABLE:c.execute('UPDATE dining_tables SET order_id=NULL WHERE table_number=?',(table,))
  return {'ok':True}
 def order(self,token):
  with self.connect() as c:
   o=c.execute('SELECT * FROM orders WHERE token=?',(token,)).fetchone()
   if not o:return None
   result=dict(o)
   result['lines']=[dict(x) for x in c.execute('SELECT * FROM order_lines WHERE order_id=?',(o['id'],))]
   result['events']=[dict(x) for x in c.execute('SELECT event,at FROM events WHERE order_id=? ORDER BY id',(o['id'],))]
   result['tickets']=[dict(x) for x in c.execute('SELECT q.*,s.name AS stall_name FROM queue_tickets q JOIN stalls s ON s.id=q.stall_id WHERE q.order_id=?',(o['id'],))]
   return result
 def staff_orders(self,account):
  if account['role'] not in ('admin','stall'):raise AccessDenied('Staff access only')
  with self.connect() as c:
   args=[];cond=''
   if account['role']=='stall':cond='WHERE q.stall_id=?';args=[account['stall_id']]
   tickets=[dict(x) for x in c.execute('SELECT q.*,o.reference,o.token,o.payment_status,o.mode,o.table_number,o.created_at,o.total_sen,s.name stall_name FROM queue_tickets q JOIN orders o ON o.id=q.order_id JOIN stalls s ON s.id=q.stall_id '+cond+' ORDER BY q.id DESC LIMIT 100',args)]
   for t in tickets:t['lines']=[dict(x) for x in c.execute('SELECT name,quantity FROM order_lines WHERE order_id=? AND stall_id=?',(t['order_id'],t['stall_id']))]
   return tickets
 def staff_update(self,account,ticket_id,action):
  if account['role'] not in ('admin','stall'):raise AccessDenied('Staff access only')
  with self.connect() as c:
   c.execute('BEGIN IMMEDIATE')
   t=c.execute('SELECT q.*,o.member_id,o.total_sen,o.payment_status FROM queue_tickets q JOIN orders o ON o.id=q.order_id WHERE q.id=?',(ticket_id,)).fetchone()
   if not t:raise ValidationError('Queue ticket not found')
   if account['role']!='admin' and t['stall_id']!=account['stall_id']:raise AccessDenied('This ticket belongs to another stall')
   allowed={'AWAITING_PAYMENT':['PAY'],'QUEUED':['PREPARING'],'PREPARING':['READY'],'READY':['COLLECTED']}
   if action not in allowed.get(t['status'],[]):raise ValidationError(f'Cannot perform {action} from {t["status"]}')
   next_state={'PAY':'QUEUED','PREPARING':'PREPARING','READY':'READY','COLLECTED':'COLLECTED'}[action]
   if action=='PAY':
    c.execute("UPDATE orders SET payment_status='COUNTER_DEMO_PAID' WHERE id=?",(t['order_id'],))
    if t['member_id'] and t['payment_status']=='COUNTER_PENDING':c.execute('UPDATE members SET points=points+?,total_sen=total_sen+? WHERE id=?',(LoyaltyPolicy.points_for(t['total_sen']),t['total_sen'],t['member_id']))
   c.execute('UPDATE queue_tickets SET status=? WHERE id=?',(next_state,ticket_id))
   c.execute('INSERT INTO events(order_id,stall_id,event,at) VALUES(?,?,?,?)',(t['order_id'],t['stall_id'],next_state,now()))
   allstatus=[x[0] for x in c.execute('SELECT status FROM queue_tickets WHERE order_id=?',(t['order_id'],))]
   overall='COLLECTED' if all(x=='COLLECTED' for x in allstatus) else 'READY' if all(x in ('READY','COLLECTED') for x in allstatus) else 'PREPARING' if any(x in ('PREPARING','READY','COLLECTED') for x in allstatus) else 'QUEUED' if all(x!='AWAITING_PAYMENT' for x in allstatus) else 'AWAITING_PAYMENT'
   c.execute('UPDATE orders SET status=? WHERE id=?',(overall,t['order_id']))
  return {'status':next_state,'order_status':overall}
 def update_menu(self,account,item_id,price_sen=None,stock=None):
  if account['role'] not in ('admin','stall'):raise AccessDenied('Staff access only')
  with self.connect() as c:
   item=c.execute('SELECT * FROM menu WHERE id=?',(item_id,)).fetchone()
   if not item:raise ValidationError('Menu item not found')
   if account['role']!='admin' and item['stall_id']!=account['stall_id']:raise AccessDenied('Not your stall')
   if price_sen is not None:
    if not isinstance(price_sen,int) or not 1<=price_sen<=100000:raise ValidationError('Invalid price')
    c.execute('UPDATE menu SET price_sen=? WHERE id=?',(price_sen,item_id))
   if stock is not None:
    if not isinstance(stock,int) or not 0<=stock<=9999:raise ValidationError('Invalid stock')
    c.execute('UPDATE menu SET stock=? WHERE id=?',(stock,item_id))
 def set_photo(self,account,item_id,credit):
  if account['role'] not in ('admin','stall'):raise AccessDenied('Staff access only')
  with self.connect() as c:
   item=c.execute('SELECT stall_id FROM menu WHERE id=?',(item_id,)).fetchone()
   if not item:raise ValidationError('Menu item not found')
   if account['role']!='admin' and item['stall_id']!=account['stall_id']:raise AccessDenied('Not your stall')
   c.execute('INSERT INTO photo_credits VALUES (?,?) ON CONFLICT(item_id) DO UPDATE SET credit=excluded.credit',(item_id,credit))

 def inventory(self,account):
  if account['role'] not in ('admin','stall'):raise AccessDenied('Staff only')
  with self.connect() as c:
   ingredients=[dict(x) for x in c.execute('SELECT * FROM ingredients ORDER BY id') if account['role']=='admin' or x['stall_id']==account['stall_id']]
   ids={x['id'] for x in ingredients}
   for ing in ingredients:
    ing['recipes']=[dict(r) for r in c.execute('SELECT m.name,r.units FROM recipes r JOIN menu m ON m.id=r.item_id WHERE r.ingredient_id=?',(ing['id'],))]
   return {'ingredients':ingredients,'supplies':[dict(r) for r in c.execute('SELECT s.*,i.name,i.supplier FROM supply_orders s JOIN ingredients i ON i.id=s.ingredient_id ORDER BY s.id DESC') if r['ingredient_id'] in ids],'events':[dict(r) for r in c.execute('SELECT e.*,i.name FROM ingredient_events e JOIN ingredients i ON i.id=e.ingredient_id ORDER BY e.id DESC') if r['ingredient_id'] in ids][:100]}
 def order_supply(self,account,ingredient_id,quantity):
  if type(quantity) is not int or not 1<=quantity<=100000:raise ValidationError('Enter a positive whole quantity up to 100000')
  permitted={x['id'] for x in self.inventory(account)['ingredients']}
  if ingredient_id not in permitted:raise AccessDenied('Ingredient not assigned to this account')
  with self.connect() as c:
   cur=c.execute('INSERT INTO supply_orders(ingredient_id,quantity,status,created_at,staff) VALUES (?,?,?,?,?)',(ingredient_id,quantity,'ORDERED',now(),account['username']))
   return {'id':cur.lastrowid}
 def receive_supply(self,account,order_id):
  permitted={x['id'] for x in self.inventory(account)['ingredients']}
  with self.connect() as c:
   c.execute('BEGIN IMMEDIATE')
   row=c.execute('SELECT * FROM supply_orders WHERE id=?',(order_id,)).fetchone()
   if not row or row['ingredient_id'] not in permitted:raise AccessDenied('Supply order not assigned to this account')
   if row['status']!='ORDERED':raise ValidationError('Supplies already received')
   key=row['ingredient_id'];qty=row['quantity']
   c.execute('UPDATE ingredients SET stock=stock+? WHERE id=?',(qty,key))
   c.execute('UPDATE supply_orders SET status=?,received_at=? WHERE id=?',('RECEIVED',now(),order_id))
   balance=c.execute('SELECT stock FROM ingredients WHERE id=?',(key,)).fetchone()[0]
   c.execute('INSERT INTO ingredient_events(ingredient_id,change_qty,balance,reference,at) VALUES (?,?,?,?,?)',(key,qty,balance,f'PO-{order_id:05d}',now()))
   return {'ok':True}
 def voucher_view(self,code):
  with self.connect() as c:
   row=c.execute('SELECT code,value_sen,points,expires_at,used_order_id FROM vouchers WHERE code=?',(code,)).fetchone()
   if not row:raise ValidationError('Voucher not found')
   result=dict(row);result['status']='Used' if row['used_order_id'] else 'Expired' if datetime.datetime.fromisoformat(row['expires_at'])<=datetime.datetime.now().astimezone() else 'Active'
   result.pop('used_order_id');return result
