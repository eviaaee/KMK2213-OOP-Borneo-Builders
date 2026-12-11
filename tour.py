"""Source-linked OOP lessons; reads only approved local application files."""
import ast
from pathlib import Path
ROOT=Path(__file__).resolve().parent
LESSONS=[
('Classes and objects','A class is a blueprint; an object is one instance.','MenuItem, DiningTable, Stall, HawkerHub, Customer, OrderItem and Order represent the restaurant. Checkout creates Customer, MenuItem and Order instances; Stall and HawkerHub are used in the learning examples.',['MenuItem','DiningTable','Stall','HawkerHub','Customer','OrderItem','Order'],[('models.py','Customer.place_order'),('storage.py','Repository.place_order')],'menu'),
('Constructors and state','A constructor initialises attributes for a new object.','A table starts with its number, seats and availability; an order starts with its customer, table and items.',['MenuItem','DiningTable','Order'],[('models.py','DiningTable.__init__'),('models.py','Order.__init__')],'cart'),
('Encapsulation','Properties and methods validate access to internal attributes.','MenuItem rejects invalid prices and OrderItem protects its quantity.',['MenuItem','DiningTable','OrderItem','Order'],[('models.py','MenuItem.price'),('models.py','OrderItem.quantity')],'staff'),
('Abstraction','An abstract class specifies required behaviour.','Payment defines the interface shared by QR, card and wallet payment implementations.',['Payment','DigitalPayment'],[('models.py','Payment')],'cart'),
('Inheritance','Child classes reuse and extend parent classes.','CardPayment derives from Payment; QRPayment and EWalletPayment derive from DigitalPayment.',['Payment','DigitalPayment','CardPayment','QRPayment','EWalletPayment'],[('models.py','DigitalPayment'),('models.py','QRPayment')],'cart'),
('Polymorphism','Different objects implement the same method in different ways.','Checkout selects a payment object and calls process_payment through a shared interface.',['CardPayment','QRPayment','EWalletPayment','Payment'],[('models.py','CardPayment.process_payment'),('models.py','QRPayment.process_payment'),('models.py','EWalletPayment.process_payment'),('storage.py','Repository.place_order')],'cart'),
('Class and static methods','Class methods receive cls; static methods require no instance.','MenuItem.from_dict creates catalogue objects, format_price formats amounts, and LoyaltyPolicy computes points.',['MenuItem','LoyaltyPolicy'],[('models.py','MenuItem.from_dict'),('models.py','MenuItem.format_price'),('storage.py','LoyaltyPolicy.points_for')],'rewards'),
('Exception handling','Exceptions report invalid operations and protect state.','Stock shortages, invalid tables and denied staff actions are rejected. Database transactions roll back on failure.',['HawkerError','StockError','TableError','PaymentError','ValidationError','AccessDenied','ClosingConnection','Repository','Handler'],[('models.py','DiningTable.assign_table'),('storage.py','Repository.receive_supply'),('main.py','Handler.do_POST')],'staff'),
('GUI and system mapping','The interface translates actions into backend calls and visible results.','Staff buttons call the update endpoint; the shared database drives the customer tracking and ingredient inventory.',['Handler','Repository','Order'],[('main.py','Handler.route'),('storage.py','Repository.staff_update'),('static/app.js','refreshStaff'),('static/app.js','refreshOrder')],'orders'),
('Code organisation','Separate modules have distinct responsibilities.','models.py contains domain classes, storage.py persists records, main.py serves the API, tour.py reads source, static files render the interface.',['Handler','Repository','ClosingConnection','LoyaltyPolicy'],[('main.py','launch'),('storage.py','Repository.connect')],'help')]
def source(file,symbol):
    text=(ROOT/file).read_text(encoding='utf-8');lines=text.splitlines()
    if file.endswith('.js'):
        import re
        start=next(i for i,l in enumerate(lines) if re.match(r'(?:async )?function '+re.escape(symbol)+r'\(',l));end=next(i for i in range(start+1,len(lines)) if lines[i]=='}')+1
        return dict(file=file,symbol=symbol,start=start+1,end=end,code='\n'.join(lines[start:end]))
    tree=ast.parse(text);parts=symbol.split('.');nodes=tree.body
    for part in parts:
        matches=[n for n in nodes if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==part]
        node=matches[-1];nodes=node.body
    start=min([node.lineno]+[n.lineno for n in getattr(node,'decorator_list',[]) ]);end=node.end_lineno
    return dict(file=file,symbol=symbol,start=start,end=end,code='\n'.join(lines[start-1:end]))
def inventory():
    return [dict(name=n.name,file=f,line=n.lineno) for f in ('models.py','storage.py','main.py') for n in ast.walk(ast.parse((ROOT/f).read_text())) if isinstance(n,ast.ClassDef)]
def lesson(index):
    title,meaning,application,classes,refs,page=LESSONS[index-1];return dict(id=index,title=title,meaning=meaning,application=application,classes=classes,sources=[source(*r) for r in refs],page=page)
