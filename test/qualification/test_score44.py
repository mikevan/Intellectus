import unittest
if __package__:
    from .score44 import decision, metrics, forecast, baseline, read, V, expected
else:
    from score44 import decision, metrics, forecast, baseline, read, V, expected


class Controls(unittest.TestCase):
    def test_deadlines(self):
        self.assertEqual([forecast(x)['p'] for x in (10,11,16,17)],[1,0,0,0])
        self.assertEqual(forecast(16)['arrival'],16)
        self.assertIsNone(forecast(17)['arrival'])
        with self.assertRaises(ValueError):
            forecast(True)

    def test_competition(self):
        q=dict(parents=[0,0],delays=[5,5],duration=4,
               plans={key:dict(capacity=1,defer=0) for key in ('action','alternative','inaction')})
        self.assertEqual(baseline(q,q['plans']['action']),{'p1':9,'p2':9})
        actual=expected(q)['options']['action']['outcomes']
        self.assertEqual([actual[p]['arrival'] for p in ('p1','p2')],[9,13])
        self.assertFalse(actual['p2']['served'])

    def test_errors(self):
        rows=[dict(family='x',actual=a,predicted=b,p=p,event=y,loss=(p-y)**2)
              for a,b,p,y in [(None,7,1,0),(9,None,0,1),(6,8,1,1),(None,None,0,0)]]
        m=metrics(rows,rows)
        self.assertEqual(m['invented_arrivals'],.5)
        self.assertEqual(m['missed_arrivals'],.5)
        self.assertEqual(m['brier'],.5)
        self.assertEqual(m['calibrated_brier'],.25)
        self.assertEqual(m['arrival_mae_ticks'],2)
        self.assertEqual(m['interval_coverage'],0)
        self.assertEqual(m['calibration_error'],.5)
        self.assertIsNone(m['bins'][2]['mean'])

    def test_thresholds(self):
        cfg=read(V/'limits.json')
        m=dict(cfg['forecast_max'],interval_coverage=.85,actual_families=100,absent_families=50)
        r=dict(simulation=m,ci99=[.021,.04],strata={s:dict(families=100) for s in cfg['strata']})
        self.assertEqual(decision(r,cfg),'numeric limits met')
        r['ci99']=[.02,.04]
        self.assertEqual(decision(r,cfg),'inconclusive')
        r['ci99']=[.01,.02]
        self.assertEqual(decision(r,cfg),'fail')
        r['ci99']=[.03,.05]
        m['invented_arrivals']=None
        self.assertEqual(decision(r,cfg),'inconclusive')
        m['brier']=.150001
        self.assertEqual(decision(r,cfg),'fail')


if __name__=='__main__':
    unittest.main(verbosity=2)
