from run import app
from app.extensions import db
from app.models import Skill, SkillCategory
import click

@app.cli.command('seed')
def seed():
    """Add starter skill categories and skills (never creates sample users)."""
    for name in ['Technology','Design','Languages','Business','Creative']:
        category=SkillCategory.query.filter_by(name=name).first() or SkillCategory(name=name)
        db.session.add(category); db.session.flush()
        for item in {'Technology':['Python','Java','Web Development','Data Analysis','SQL'],'Design':['UI/UX Design','Graphic Design','Figma'],'Languages':['English','Spanish','Japanese'],'Business':['Public Speaking','Marketing','Excel'],'Creative':['Photography','Video Editing','Guitar']}[name]:
            if not Skill.query.filter_by(name=item).first(): db.session.add(Skill(name=item,category=category))
    db.session.commit(); click.echo('Starter skill catalog seeded.')
