from flask import Blueprint, render_template, redirect, url_for, flash, request
from models import db, Skill, Lab, UserProgress
from datetime import datetime
import json

main = Blueprint('main', __name__)


@main.route('/')
def dashboard():
    """Main dashboard showing current progress and next actions."""

    print([
        (lab.name, lab.completed)
        for lab in Lab.query.all()
    ])
    
    skills = Skill.query.order_by(Skill.order).all()
    progress = UserProgress.get_or_create()
    
    # Find current skill (first incomplete unlocked skill)
    current_skill = None
    for skill in skills:
        if skill.is_unlocked and not skill.is_completed:
            current_skill = skill
            break
    
    # Calculate overall stats
    total_skills = len(skills)
    completed_skills = sum(1 for s in skills if s.is_completed)
    
    all_labs = Lab.query.all()
    total_labs = len(all_labs)
    completed_labs = sum(1 for lab in all_labs if lab.completed)
    
    overall_progress = int((completed_skills / total_skills) * 100) if total_skills > 0 else 0
    
    return render_template('dashboard.html',
                           skills=skills,
                           current_skill=current_skill,
                           progress=progress,
                           total_skills=total_skills,
                           completed_skills=completed_skills,
                           total_labs=total_labs,
                           completed_labs=completed_labs,
                           overall_progress=overall_progress)


@main.route('/skill/<int:skill_id>')
def skill_detail(skill_id):
    """View a specific skill with its theory and labs."""
    
    skill = Skill.query.get_or_404(skill_id)
    
    # Check if skill is unlocked
    if not skill.is_unlocked:
        flash('Complete previous skills first to unlock this one!', 'warning')
        return redirect(url_for('main.dashboard'))
    
    # Parse theory from JSON string
    theory_points = json.loads(skill.theory)
    
    return render_template('skill.html', skill=skill, theory_points=theory_points)


@main.route('/lab/<int:lab_id>/complete', methods=['POST'])
def complete_lab(lab_id):
    """Mark a lab as completed (manual confirmation)."""
    
    lab = Lab.query.get_or_404(lab_id)
    
    # Check if parent skill is unlocked
    if not lab.skill.is_unlocked:
        flash('This lab is not available yet.', 'warning')
        return redirect(url_for('main.dashboard'))
    
    if not lab.completed:
        lab.completed = True
        lab.completed_at = datetime.utcnow()
        
        # Update progress
        progress = UserProgress.get_or_create()
        progress.total_labs_completed += 1
        progress.record_activity()
        
        db.session.commit()
        
        flash(f'🎉 Completed: {lab.name}!', 'success')
        
        # Check if skill is now complete
        if lab.skill.is_completed:
            flash(f'🏆 Skill mastered: {lab.skill.name}!', 'success')
    
    return redirect(url_for('main.skill_detail', skill_id=lab.skill_id))


@main.route('/lab/<int:lab_id>/uncomplete', methods=['POST'])
def uncomplete_lab(lab_id):
    """Mark a lab as incomplete (undo completion)."""
    
    lab = Lab.query.get_or_404(lab_id)
    
    if lab.completed:
        lab.completed = False
        lab.completed_at = None
        
        progress = UserProgress.get_or_create()
        progress.total_labs_completed = max(0, progress.total_labs_completed - 1)
        
        db.session.commit()
        
        flash(f'Lab marked as incomplete: {lab.name}', 'info')
    
    return redirect(url_for('main.skill_detail', skill_id=lab.skill_id))


@main.route('/progress')
def progress_page():
    """Detailed progress and statistics page."""
    
    skills = Skill.query.order_by(Skill.order).all()
    progress = UserProgress.get_or_create()
    
    # Recent completions
    recent_labs = Lab.query.filter(Lab.completed == True)\
                          .order_by(Lab.completed_at.desc())\
                          .limit(5).all()
    
    # Stats
    total_skills = len(skills)
    completed_skills = sum(1 for s in skills if s.is_completed)
    
    all_labs = Lab.query.all()
    total_labs = len(all_labs)
    completed_labs = sum(1 for lab in all_labs if lab.completed)
    
    return render_template('progress.html',
                           skills=skills,
                           progress=progress,
                           recent_labs=recent_labs,
                           total_skills=total_skills,
                           completed_skills=completed_skills,
                           total_labs=total_labs,
                           completed_labs=completed_labs)
