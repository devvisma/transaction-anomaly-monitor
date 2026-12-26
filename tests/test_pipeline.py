import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','src'))
from pipeline import generate,score
def test_alerts():
 df=score(generate(2000)); assert df.alert.sum()>0; assert df.risk_score.max()<=100
def test_injected_caught():
 df=score(generate()); a=df[df.txn_id.str.startswith('ANOM')]; assert a.alert.mean()>0.8
