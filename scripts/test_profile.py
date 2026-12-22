import profile as p
from unittest.mock import patch
import tempfile, unittest

class ProfileTests(unittest.TestCase):
    now=p.datetime(2026,12,22,8,0,tzinfo=p.timezone.utc)
    def test_streaks(self):
        self.assertEqual(p.streak([0,1,4,1,0,2]),(1,3))
        self.assertEqual(p.streak([0]*364),(0,0))
    def test_snapshot(self):
        days=[dict(date=str(self.now.date()-p.timedelta(days=i)),contributionCount=int(i<3)) for i in range(365)]
        def repo(name,again):
            return {'repositories':{'nodes':[dict(name=name,stargazerCount=2,languages=dict(edges=[dict(node=dict(name='A&B'),size=100)]))],'pageInfo':dict(hasNextPage=again,endCursor='more')}}
        results=[dict(followers=dict(totalCount=15),contributionsCollection=dict(contributionYears=[2024,2025],contributionCalendar=dict(weeks=[dict(contributionDays=days)]))),dict(y2024=dict(totalCommitContributions=4),y2025=dict(totalCommitContributions=1),y2026=dict(totalCommitContributions=3)),repo(p.USER,True),repo('app',False)]
        with patch.object(p,'gql',side_effect=results):
            data=p.collect(self.now)
        self.assertEqual((data['commits'],data['repos'],data['stars'],data['languages']),(8,2,4,{'A&B':100}))
        with tempfile.TemporaryDirectory() as td,patch.object(p,'OUT',p.Path(td)/'test.svg'):
            p.save(data,self.now)
            before=p.OUT.read_bytes()
            p.save(data,self.now+p.timedelta(minutes=15))
            self.assertEqual(before,p.OUT.read_bytes())
            with self.assertRaises(KeyError): p.save({},self.now)
            self.assertEqual(before,p.OUT.read_bytes())
            data['stars']+=1
            p.save(data,self.now)
            self.assertNotEqual(before,p.OUT.read_bytes())
if __name__=='__main__': unittest.main()
