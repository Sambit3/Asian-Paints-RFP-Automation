import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from jinja2 import Template
from typing import Optional

class EmailService:
    def __init__(self):
        self.smtp_host = os.getenv('SMTP_HOST', 'smtp.mailtrap.io')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_user = os.getenv('SMTP_USER', 'your_mailtrap_user')
        self.smtp_password = os.getenv('SMTP_PASSWORD', 'your_mailtrap_password')
        self.from_email = os.getenv('FROM_EMAIL', 'noreply@rfpcenter.com')
        self.from_name = 'RFP Management Center'

    def send_email(self, to_email: str, subject: str, html_body: str, text_body: str = None):
        """Send email via SMTP"""
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email

            if text_body:
                msg.attach(MIMEText(text_body, 'plain'))
            msg.attach(MIMEText(html_body, 'html'))

            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.sendmail(self.from_email, [to_email], msg.as_string())
            
            print(f"✉️  Email sent to {to_email}")
            return True
        except Exception as e:
            print(f"❌ Error sending email: {str(e)}")
            return False

    def get_email_template(self, template_name: str) -> Template:
        """Get Jinja2 template for email"""
        templates = {
            'proposal_submitted': '''
<!DOCTYPE html>
<html>
  <head>
    <style>
      body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; }
      .header { background: linear-gradient(135deg, #310E5F 0%, #4a1a8a 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; }
      .content { padding: 20px; background: #f9f9f9; }
      .footer { background: #f0f0f0; padding: 15px; text-align: center; font-size: 12px; color: #666; }
      .button { background: #310E5F; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; display: inline-block; }
      .info-box { background: white; padding: 15px; border-left: 4px solid #FDBA3D; margin: 15px 0; }
    </style>
  </head>
  <body>
    <div class="header">
      <h1>✅ Proposal Submitted</h1>
    </div>
    <div class="content">
      <p>Hi {{ user_name }},</p>
      <p>Your proposal <strong>{{ rfp_title }}</strong> has been successfully submitted.</p>
      <div class="info-box">
        <p><strong>RFP ID:</strong> {{ rfp_id }}</p>
        <p><strong>Submitted At:</strong> {{ submitted_at }}</p>
        <p><strong>Estimated Value:</strong> {{ estimated_value }}</p>
      </div>
      <p>You can track the status of your proposal in the RFP Center dashboard.</p>
      <p><a href="{{ dashboard_url }}" class="button">View Dashboard →</a></p>
      <p>Best regards,<br>RFP Management Team</p>
    </div>
    <div class="footer">
      <p>© 2025 Asian Paints RFP Management System. All rights reserved.</p>
    </div>
  </body>
</html>
            ''',
            'rejection_notice': '''
<!DOCTYPE html>
<html>
  <head>
    <style>
      body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; }
      .header { background: linear-gradient(135deg, #d32f2f 0%, #f03f35 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; }
      .content { padding: 20px; background: #f9f9f9; }
      .footer { background: #f0f0f0; padding: 15px; text-align: center; font-size: 12px; color: #666; }
      .reason-box { background: #fff3e0; padding: 15px; border-left: 4px solid #f57c00; margin: 15px 0; border-radius: 4px; }
      .comment-box { background: white; padding: 15px; border: 1px solid #ddd; margin: 15px 0; border-radius: 4px; }
    </style>
  </head>
  <body>
    <div class="header">
      <h1>⚠️ RFP Rejected</h1>
    </div>
    <div class="content">
      <p>Hi {{ user_name }},</p>
      <p>Unfortunately, your RFP <strong>{{ rfp_title }}</strong> has been rejected at this time.</p>
      <div class="reason-box">
        <p><strong>Reason:</strong> {{ reason_label }}</p>
        <p><small>{{ reason_description }}</small></p>
      </div>
      {% if comment %}
      <div class="comment-box">
        <p><strong>Additional Feedback:</strong></p>
        <p>{{ comment }}</p>
      </div>
      {% endif %}
      <p>Rejected by: <strong>{{ rejected_by }}</strong> on {{ rejected_at }}</p>
      <p>If you have questions, please contact the RFP team.</p>
    </div>
    <div class="footer">
      <p>© 2025 Asian Paints RFP Management System. All rights reserved.</p>
    </div>
  </body>
</html>
            ''',
            'approval_notification': '''
<!DOCTYPE html>
<html>
  <head>
    <style>
      body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; }
      .header { background: linear-gradient(135deg, #2e7d32 0%, #4caf50 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; }
      .content { padding: 20px; background: #f9f9f9; }
      .footer { background: #f0f0f0; padding: 15px; text-align: center; font-size: 12px; color: #666; }
      .button { background: #2e7d32; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; display: inline-block; }
      .timeline { margin: 20px 0; padding: 15px; background: white; border-left: 4px solid #4caf50; }
    </style>
  </head>
  <body>
    <div class="header">
      <h1>✅ RFP Approved</h1>
    </div>
    <div class="content">
      <p>Hi {{ user_name }},</p>
      <p>Great news! Your RFP <strong>{{ rfp_title }}</strong> has been approved and is moving to the next stage.</p>
      <div class="timeline">
        <p><strong>Status:</strong> {{ new_status }}</p>
        <p><strong>Approved by:</strong> {{ approved_by }}</p>
        <p><strong>Approval Date:</strong> {{ approval_date }}</p>
      </div>
      <p>Next steps will be communicated soon. You can track progress in your dashboard.</p>
      <p><a href="{{ dashboard_url }}" class="button">View Details →</a></p>
    </div>
    <div class="footer">
      <p>© 2025 Asian Paints RFP Management System. All rights reserved.</p>
    </div>
  </body>
</html>
            ''',
            'deadline_reminder': '''
<!DOCTYPE html>
<html>
  <head>
    <style>
      body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; }
      .header { background: linear-gradient(135deg, #ff9800 0%, #ffa726 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; }
      .content { padding: 20px; background: #f9f9f9; }
      .footer { background: #f0f0f0; padding: 15px; text-align: center; font-size: 12px; color: #666; }
      .alert-box { background: #fff3e0; padding: 15px; border-left: 4px solid #ff9800; margin: 15px 0; border-radius: 4px; }
      .button { background: #ff9800; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; display: inline-block; }
    </style>
  </head>
  <body>
    <div class="header">
      <h1>⏱️ Submission Deadline Reminder</h1>
    </div>
    <div class="content">
      <p>Hi {{ user_name }},</p>
      <p>This is a reminder that the submission deadline for <strong>{{ rfp_title }}</strong> is approaching.</p>
      <div class="alert-box">
        <p><strong>Deadline:</strong> {{ deadline }}</p>
        <p><strong>Time Remaining:</strong> {{ hours_remaining }} hours</p>
        <p><strong>Current Status:</strong> {{ status }}</p>
      </div>
      <p>Please ensure your submission is complete before the deadline.</p>
      <p><a href="{{ dashboard_url }}" class="button">Complete Submission →</a></p>
    </div>
    <div class="footer">
      <p>© 2025 Asian Paints RFP Management System. All rights reserved.</p>
    </div>
  </body>
</html>
            '''
        }
        return Template(templates.get(template_name, ''))

    def send_proposal_submitted(self, to_email: str, rfp_title: str, rfp_id: int, user_name: str):
        """Send proposal submission notification"""
        template = self.get_email_template('proposal_submitted')
        html = template.render(
            user_name=user_name,
            rfp_title=rfp_title,
            rfp_id=rfp_id,
            submitted_at=datetime.utcnow().strftime('%B %d, %Y at %I:%M %p UTC'),
            estimated_value='₹ Calculating...',
            dashboard_url='https://rfpcenter.com/dashboard'
        )
        return self.send_email(to_email, f'✅ Proposal Submitted: {rfp_title}', html)

    def send_rejection_notice(self, to_email: str, rfp_title: str, reason: str, 
                            rejected_by: str, comment: str = None, user_name: str = 'User'):
        """Send rejection notification"""
        reason_labels = {
            'technical_mismatch': 'Technical Mismatch',
            'pricing_out_of_range': 'Pricing Out of Range',
            'timeline_conflict': 'Timeline Conflict',
            'capacity_unavailable': 'Capacity Unavailable',
            'quality_concerns': 'Quality Concerns',
            'other': 'Other Reason'
        }
        
        template = self.get_email_template('rejection_notice')
        html = template.render(
            user_name=user_name,
            rfp_title=rfp_title,
            reason_label=reason_labels.get(reason, reason),
            reason_description=reason,
            comment=comment,
            rejected_by=rejected_by,
            rejected_at=datetime.utcnow().strftime('%B %d, %Y at %I:%M %p UTC')
        )
        return self.send_email(to_email, f'⚠️ RFP Rejected: {rfp_title}', html)

    def send_approval_notification(self, to_email: str, rfp_title: str, 
                                  approved_by: str, user_name: str = 'User'):
        """Send approval notification"""
        template = self.get_email_template('approval_notification')
        html = template.render(
            user_name=user_name,
            rfp_title=rfp_title,
            new_status='In Progress',
            approved_by=approved_by,
            approval_date=datetime.utcnow().strftime('%B %d, %Y at %I:%M %p UTC'),
            dashboard_url='https://rfpcenter.com/dashboard'
        )
        return self.send_email(to_email, f'✅ RFP Approved: {rfp_title}', html)

    def send_deadline_reminder(self, to_email: str, rfp_title: str, deadline: datetime, 
                              status: str, user_name: str = 'User'):
        """Send deadline reminder"""
        from datetime import datetime as dt
        now = dt.utcnow()
        hours_left = int((deadline - now).total_seconds() / 3600)
        
        template = self.get_email_template('deadline_reminder')
        html = template.render(
            user_name=user_name,
            rfp_title=rfp_title,
            deadline=deadline.strftime('%B %d, %Y at %I:%M %p UTC'),
            hours_remaining=max(0, hours_left),
            status=status,
            dashboard_url='https://rfpcenter.com/dashboard'
        )
        return self.send_email(to_email, f'⏱️ Deadline Reminder: {rfp_title}', html)


# Background task functions
def send_rejection_email_task(rfp_id: int, rejected_by_id: int, reason: str, comment: str = None):
    """Background task for sending rejection email"""
    from database import SessionLocal
    from models import RFP, User
    
    db = SessionLocal()
    try:
        rfp = db.query(RFP).filter(RFP.id == rfp_id).first()
        rejected_user = db.query(User).filter(User.id == rejected_by_id).first()
        
        if rfp and rejected_user:
            email_service = EmailService()
            email_service.send_rejection_notice(
                to_email=rfp.uploaded_by_user.email if rfp.uploaded_by_user else 'admin@rfpcenter.com',
                rfp_title=rfp.title,
                reason=reason,
                rejected_by=rejected_user.full_name,
                comment=comment,
                user_name=rfp.uploaded_by_user.full_name if rfp.uploaded_by_user else 'User'
            )
    finally:
        db.close()