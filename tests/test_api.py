from fastapi.testclient import TestClient
from main import app


def test_endpoints():
    with TestClient(app) as c:
        base = '/api/v1/tasks'
        valid = {'title': 'Новая задача', 'is_important': True, 'is_urgent': False}
        cases = [('GET','/',200,None), ('GET',base,200,None), ('GET','/api/v1/stats',200,None),
                 ('GET',base+'/quadrant/Q1',200,None), ('GET',base+'/quadrant/Q7',400,None),
                 ('GET',base+'/status/pending',200,None), ('GET',base+'/status/unknown',404,None),
                 ('GET',base+'/search?q=проект',200,None), ('GET',base+'/search?q=a',422,None),
                 ('GET',base+'/search?q=zzzz',404,None), ('GET',base+'/1',200,None),
                 ('GET',base+'/999',404,None), ('GET',base+'/abc',422,None)]
        for title in ['', 'a', 'a'*101]:
            cases.append(('POST',base,422,{**valid,'title':title}))
        cases += [('POST',base,422,{**valid,'is_important':'invalid'}), ('POST',base,422,{}),
                  ('POST',base,201,valid), ('POST',base,201,{**valid,'title':'Вторая задача','extra':1}),
                  ('GET',base+'/5',200,None), ('PUT',base+'/5',200,{'is_urgent':True}),
                  ('PUT',base+'/5',422,{'title':'x'}), ('PUT',base+'/999',404,{'title':'Новая'}),
                  ('PATCH',base+'/5/complete',200,None), ('PATCH',base+'/999/complete',404,None),
                  ('DELETE',base+'/5',204,None), ('DELETE',base+'/999',404,None), ('GET',base+'/5',404,None)]
        for method,path,expected,body in cases:
            r=c.request(method,path,json=body) if body is not None else c.request(method,path)
            print(method,path,r.status_code)
            assert r.status_code==expected, r.text
            if method=='PUT' and expected==200: assert r.json()['quadrant']=='Q1'
            if method=='PATCH' and expected==200: assert r.json()['completed_at']
            if expected==204: assert not r.content
