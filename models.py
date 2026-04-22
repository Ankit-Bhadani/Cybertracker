from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

db = SQLAlchemy()


class Skill(db.Model):
    """A cybersecurity skill/topic to learn."""
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    theory = db.Column(db.Text, nullable=False)  # Stored as JSON string
    order = db.Column(db.Integer, nullable=False)  # Determines unlock sequence
    
    # Relationships
    labs = db.relationship('Lab', backref='skill', lazy=True)
    
    @property
    def is_unlocked(self):
        """A skill is unlocked if all previous skills are completed."""
        if self.order == 1:
            return True
        previous = Skill.query.filter(Skill.order < self.order).all()
        return all(s.is_completed for s in previous)
    
    @property
    def is_completed(self):
        """A skill is completed when all its labs are done."""
        if not self.labs:
            return False
        return all(lab.completed for lab in self.labs)
    
    @property
    def progress_percent(self):
        """Calculate completion percentage for this skill."""
        if not self.labs:
            return 0
        completed = sum(1 for lab in self.labs if lab.completed)
        return int((completed / len(self.labs)) * 100)


class Lab(db.Model):
    """A hands-on lab exercise linked to a skill."""
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    platform = db.Column(db.String(50), nullable=False)  # TryHackMe, HackTheBox, etc.
    url = db.Column(db.String(255), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)  # Easy, Medium, Hard
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    skill_id = db.Column(db.Integer, db.ForeignKey('skill.id'), nullable=False)


class UserProgress(db.Model):
    """Tracks overall user progress and streaks."""
    
    id = db.Column(db.Integer, primary_key=True)
    current_streak = db.Column(db.Integer, default=0)
    longest_streak = db.Column(db.Integer, default=0)
    last_activity_date = db.Column(db.Date, nullable=True)
    total_labs_completed = db.Column(db.Integer, default=0)
    
    @classmethod
    def get_or_create(cls):
        """Get the singleton progress record or create it."""
        progress = cls.query.first()
        if not progress:
            progress = cls()
            db.session.add(progress)
            db.session.commit()
        return progress
    
    def record_activity(self):
        """Update streak based on activity."""
        today = date.today()
        
        if self.last_activity_date is None:
            # First activity ever
            self.current_streak = 1
        elif self.last_activity_date == today:
            # Already recorded today, no change
            pass
        elif (today - self.last_activity_date).days == 1:
            # Consecutive day - extend streak
            self.current_streak += 1
        elif (today - self.last_activity_date).days > 1:
            # Streak broken - reset
            self.current_streak = 1
        
        self.last_activity_date = today
        
        if self.current_streak > self.longest_streak:
            self.longest_streak = self.current_streak
        
        db.session.commit()
