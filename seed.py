"""
Seed script - loads plan.json into the database.
Run this once after creating the database.
"""

import json
from app import create_app
from models import db, Skill, Lab


def seed_database():
    """Load skills and labs from plan.json into the database."""
    
    app = create_app()
    
    with app.app_context():
        # Clear existing data
        Lab.query.delete()
        Skill.query.delete()
        db.session.commit()
        
        # Load plan.json
        with open('plan.json', 'r') as f:
            data = json.load(f)
        
        # Insert skills and labs
        for skill_data in data['skills']:
            skill = Skill(
                name=skill_data['name'],
                description=skill_data['description'],
                theory=json.dumps(skill_data['theory']),  # Store theory as JSON string
                order=skill_data['order']
            )
            db.session.add(skill)
            db.session.flush()  # Get the skill ID
            
            # Add labs for this skill
            for lab_data in skill_data['labs']:
                lab = Lab(
                    name=lab_data['name'],
                    platform=lab_data['platform'],
                    url=lab_data['url'],
                    difficulty=lab_data['difficulty'],
                    skill_id=skill.id
                )
                db.session.add(lab)
        
        db.session.commit()
        
        # Summary
        skill_count = Skill.query.count()
        lab_count = Lab.query.count()
        print(f"✓ Seeded {skill_count} skills and {lab_count} labs")


if __name__ == '__main__':
    seed_database()
