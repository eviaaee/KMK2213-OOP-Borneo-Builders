import pytest
from storage import Repository, AccessDenied, ValidationError
from models import TableError

def test_table_lifecycle(tmp_path):
    path=tmp_path/'test.sqlite3'
    db=Repository(path)
    payload={'lines':[{'id':'L1','qty':1}], 'mode':'table','table':12,'payment':'demo_qr'}
    order=db.place_order(payload)
    db=Repository(path)
    assert db.list_tables()[11]['status']=='OCCUPIED'
    with pytest.raises(TableError): db.place_order(payload)
    with pytest.raises(AccessDenied): db.release_table({'role':'member'},12)
    admin={'role':'admin'}
    with pytest.raises(ValidationError): db.release_table(admin,12)
    for action in ['PREPARING','READY','COLLECTED']: db.staff_update(admin,order['tickets'][0]['id'],action)
    db.release_table(admin,12)
    assert Repository(path).list_tables()[11]['status']=='AVAILABLE'
    db.place_order(payload)

def test_failed_checkout_does_not_occupy(tmp_path):
    db=Repository(tmp_path/'test.sqlite3')
    with pytest.raises(ValidationError): db.place_order({'lines':[{'id':'L1','qty':1}], 'mode':'table','table':1,'voucher_code':'BAD'})
    assert db.list_tables()[0]['status']=='AVAILABLE'
