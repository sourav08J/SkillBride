from app.extensions import db
from app.models import User, Skill, UserSkill, Availability, ExchangeRequest, Exchange, Conversation
from app.matching import score_pair

def user(name,email):
    u=User(name=name,email=email,college='Campus',department='CS',academic_year='2nd year');u.set_password('strong-password-123');db.session.add(u);db.session.flush();return u

def test_mutual_matching_reads_saved_skills(app):
    with app.app_context():
        a=user('A','a@example.edu');b=user('B','b@example.edu');java=Skill(name='Java');python=Skill(name='Python');db.session.add_all([java,python]);db.session.flush()
        db.session.add_all([UserSkill(user_id=a.id,skill_id=java.id,direction='teach',proficiency=5),UserSkill(user_id=a.id,skill_id=python.id,direction='learn',proficiency=3),UserSkill(user_id=b.id,skill_id=python.id,direction='teach',proficiency=4),UserSkill(user_id=b.id,skill_id=java.id,direction='learn',proficiency=3),Availability(user_id=a.id,weekday=1,start_hour=12),Availability(user_id=b.id,weekday=1,start_hour=12)]);db.session.commit()
        assert score_pair(a,b)==88

def test_registration_login_and_profile(client):
    r=client.post('/register',data={'name':'Student','email':'s@example.edu','password':'long-password-1','college':'Campus','department':'CS','academic_year':'1st year'},follow_redirects=True)
    assert r.status_code==200 and b'Build your profile' in r.data
    assert client.get('/api/me').json['email']=='s@example.edu'
    client.post('/logout')
    assert client.post('/login',data={'email':'s@example.edu','password':'long-password-1'}).status_code==302

def test_skill_request_accept_creates_chat(client,app):
    with app.app_context():
        a=user('Alice','alice@example.edu');b=user('Bob','bob@example.edu');j=Skill(name='Java');p=Skill(name='Python');db.session.add_all([j,p]);db.session.flush()
        db.session.add_all([UserSkill(user_id=a.id,skill_id=j.id,direction='teach'),UserSkill(user_id=a.id,skill_id=p.id,direction='learn'),UserSkill(user_id=b.id,skill_id=p.id,direction='teach'),UserSkill(user_id=b.id,skill_id=j.id,direction='learn')]);db.session.commit();a_id=a.id;b_id=b.id;j_id=j.id;p_id=p.id
    client.post('/login',data={'email':'alice@example.edu','password':'strong-password-123'})
    r=client.post('/api/requests',json={'user_id':b_id,'teach_skill_id':j_id,'learn_skill_id':p_id});assert r.status_code==201
    client.post('/logout');client.post('/login',data={'email':'bob@example.edu','password':'strong-password-123'})
    assert client.post('/api/requests/1/accept').status_code==200
    with app.app_context(): assert Exchange.query.count()==1 and Conversation.query.count()==1

def test_rejects_nonmutual_exchange(client,app):
    with app.app_context():
        u=user('A','a@x.edu');v=user('B','b@x.edu');s=Skill(name='SQL');db.session.add(s);db.session.flush();db.session.add(UserSkill(user_id=u.id,skill_id=s.id,direction='teach'));db.session.commit();vid=v.id;sid=s.id
    client.post('/login',data={'email':'a@x.edu','password':'strong-password-123'})
    assert client.post('/api/requests',json={'user_id':vid,'teach_skill_id':sid,'learn_skill_id':sid}).status_code==400


def test_one_sided_skill_overlap_is_not_a_partner_match(app):
    with app.app_context():
        from app.matching import mutual_skill_pair
        a=user('A','oneway-a@example.edu');b=user('B','oneway-b@example.edu');python=Skill(name='Python');db.session.add(python);db.session.flush()
        db.session.add_all([UserSkill(user_id=a.id,skill_id=python.id,direction='teach'),UserSkill(user_id=b.id,skill_id=python.id,direction='learn')]);db.session.commit()
        assert score_pair(a,b) is None
        assert mutual_skill_pair(a,b) is None

def test_discovery_explains_exact_two_way_trade(client,app):
    with app.app_context():
        a=user('A','discover-a@example.edu');b=user('B','discover-b@example.edu');java=Skill(name='Java');python=Skill(name='Python');db.session.add_all([java,python]);db.session.flush()
        db.session.add_all([UserSkill(user_id=a.id,skill_id=java.id,direction='teach'),UserSkill(user_id=a.id,skill_id=python.id,direction='learn'),UserSkill(user_id=b.id,skill_id=python.id,direction='teach'),UserSkill(user_id=b.id,skill_id=java.id,direction='learn')]);db.session.commit()
    client.post('/login',data={'email':'discover-a@example.edu','password':'strong-password-123'})
    discover=client.get('/discover');dashboard=client.get('/dashboard')
    assert discover.status_code==200 and b'YOU TEACH' in discover.data and b'Java' in discover.data and b'Python' in discover.data
    assert dashboard.status_code==200 and b'Your top matches' in dashboard.data
