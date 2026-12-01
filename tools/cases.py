CASES = [
 ('01','GET','/',{},200,None), ('02','GET','/tasks',{},200,None),
 *[(f'03_{q}','GET','/tasks/quadrant/{quadrant}',{'quadrant':q},200,None) for q in ('Q1','Q2','Q3','Q4')],
 ('03_error','GET','/tasks/quadrant/{quadrant}',{'quadrant':'Q7'},400,None),
 *[(f'04_{i}','GET','/tasks/{task_id}',{'task_id':str(i)},200,None) for i in range(1,5)],
 ('04_error','GET','/tasks/{task_id}',{'task_id':'999'},404,None),
 ('05','GET','/tasks/stats',{},200,None),
 *[(f'06_{s}','GET','/tasks/status/{status}',{'status':s},200,None) for s in ('completed','pending')],
 ('06_error','GET','/tasks/status/{status}',{'status':'unknown'},404,None),
 *[(f'07_{i}','GET','/tasks/search',{'q':q},200,None) for i,q in enumerate(('проект','сериал','лекция'),1)],
 ('07_error','GET','/tasks/search',{'q':'a'},422,None),
 ('08_post_valid','POST','/tasks',{},200,{'title':'Новая задача','is_important':True,'is_urgent':False}),
 ('09_post_invalid','POST','/tasks',{},422,{'title':'','is_important':'yes','wrong_field':123}),
]
