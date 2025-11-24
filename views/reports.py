"""
Reports blueprint for financial reports and data export
"""
from flask import Blueprint, render_template, current_app, make_response, jsonify
from flask_login import login_required, current_user
import json
import os

from models import db

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')

@reports_bp.route('/')
@login_required
def reports():
    """Financial reports and analytics page"""
    try:
        # Get monthly and yearly summaries
        monthly_data = current_app.chart_generator.get_monthly_summary(current_user.id)
        yearly_data = current_app.chart_generator.get_yearly_summary(current_user.id)
        category_breakdown = current_app.chart_generator.get_category_breakdown(current_user.id)
        
        # Generate Matplotlib charts for reports
        matplotlib_yearly_chart = current_app.matplotlib_charts.generate_yearly_comparison_chart(current_user.id)
        matplotlib_spending_pattern = current_app.matplotlib_charts.generate_spending_pattern_chart(current_user.id)
        
        return render_template('reports.html',
                             monthly_data=json.dumps(monthly_data),
                             yearly_data=json.dumps(yearly_data),
                             category_breakdown=json.dumps(category_breakdown),
                             matplotlib_yearly_chart=matplotlib_yearly_chart,
                             matplotlib_spending_pattern=matplotlib_spending_pattern)
        
    except Exception as e:
        current_app.logger.error(f'Reports error: {str(e)}')
        return render_template('reports.html', error="Unable to generate reports")

@reports_bp.route('/export')
@login_required
def export_data():
    """Export user's financial data to CSV"""
    try:
        # Export user's data to CSV
        export_path = current_app.exporter.export_to_csv(current_user.id)
        
        if not export_path or not os.path.exists(export_path):
            return jsonify({'error': 'Error exporting data'}), 500
        
        with open(export_path, 'rb') as f:
            response = make_response(f.read())
            response.headers['Content-Type'] = 'text/csv'
            response.headers['Content-Disposition'] = f'attachment; filename=financial_data_{current_user.username}.csv'
        
        # Clean up temporary file
        try:
            os.remove(export_path)
        except OSError:
            pass  # File cleanup failed, but export succeeded
        
        current_app.logger.info(f'Data exported for user: {current_user.username}')
        return response
        
    except Exception as e:
        current_app.logger.error(f'Export error: {str(e)}')
        return jsonify({'error': 'Export failed'}), 500
