from copy import deepcopy
from experiments import put


def extend(pair):
    base=dict(version='tree/1',parents=[0,0],delays=[2,2],duration=3,
              plans=dict(action=dict(capacity=2,defer=0),alternative=dict(capacity=1,defer=1),
                         inaction=dict(capacity=1,defer=0)))

    def job(call,start,end):
        return dict(call=call,resource='link' if call.startswith('e') else 'pool',units=1,start=start,end=end)

    first=job('e1',0,2)
    second=job('e2',0,2)
    one=job('p1',2,5)
    two=job('p2',2,5)

    def result(events,a,b,wait=0):
        return dict(ledger=events,arrivals=dict(p1=a,p2=b),waits=dict(e1=0,e2=0,p1=0,p2=wait))

    output=dict(action=result([first,second,one,two],5,5),
                alternative=result([second,two,job('e1',6,8),job('p1',8,11)],11,5),
                inaction=result([first,second,one,job('p2',5,8)],5,8,3))
    put(pair,'tree/competition',base,output)
    put(pair,'tree/reordered',dict(base,plans=dict(reversed(base['plans'].items()))),output)
    for k,v,reason in [('duration',0,'duration'),('parents',[0,2],'parent'),('delays',[0,1],'delay'),
                       ('parents',[0],'tree size'),('defer',3,'pool'),('capacity',0,'pool'),
                       ('arrival',42,'fields')]:
        invalid=deepcopy(base)
        target=invalid['plans']['action'] if k in ('defer','capacity') else invalid
        target[k]=v
        put(pair,'tree/'+k+'/'+reason,invalid,reason)
