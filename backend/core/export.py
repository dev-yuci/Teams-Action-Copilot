from io import BytesIO, StringIO
from typing import List, Dict, Optional
import csv
from datetime import datetime

from docx import Document
from docx.shared import Inches, RGBColor, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.shared import OxmlElement, qn
from docx.oxml.ns import nsdecls
from docx.oxml import parse_xml

def filter_actions_by_options(actions: List[Dict], options: Dict) -> List[Dict]:
    """Filter actions based on export options"""
    filtered = actions.copy()
    
    # Priority filter
    if options.get('priorities') and options['priorities'] != ['all']:
        filtered = [a for a in filtered if a.get('priority', 'Medium') in options['priorities']]
    
    # Time range filter
    if options.get('time_range'):
        start_time = options['time_range'].get('start')
        end_time = options['time_range'].get('end')
        if start_time or end_time:
            filtered = filter_by_time_range(filtered, start_time, end_time)
    
    # Confidence filter
    if options.get('min_confidence'):
        min_conf = float(options['min_confidence'])
        filtered = [a for a in filtered if a.get('confidence', 0.5) >= min_conf]
    
    # Owner filter
    if options.get('owners') and options['owners'] != ['all']:
        filtered = [a for a in filtered if a.get('owner', '') in options['owners'] or not a.get('owner')]
    
    # Limit results
    if options.get('max_items'):
        filtered = filtered[:int(options['max_items'])]
    
    return filtered

def filter_by_time_range(items: List[Dict], start_time: Optional[str], end_time: Optional[str]) -> List[Dict]:
    """Filter items by time range (HH:MM format)"""
    if not start_time and not end_time:
        return items
    
    def time_to_minutes(time_str: str) -> int:
        if not time_str or ':' not in time_str:
            return -1
        try:
            parts = time_str.split(':')
            return int(parts[0]) * 60 + int(parts[1])
        except:
            return -1
    
    start_minutes = time_to_minutes(start_time) if start_time else 0
    end_minutes = time_to_minutes(end_time) if end_time else 24 * 60
    
    filtered = []
    for item in items:
        item_time = time_to_minutes(item.get('ts', ''))
        if item_time == -1:  # Include items without timestamp if no strict time filter
            if not start_time and not end_time:
                filtered.append(item)
        elif start_minutes <= item_time <= end_minutes:
            filtered.append(item)
    
    return filtered

def set_table_style(table, header_color='4472C4', alt_row_color='F2F2F2'):
    """Apply professional styling to tables"""
    # Style header row
    header_row = table.rows[0]
    for cell in header_row.cells:
        # Set background color
        shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{header_color}"/>')
        cell._tc.get_or_add_tcPr().append(shading_elm)
        
        # Set text color to white and bold
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.bold = True
                run.font.size = Pt(11)
        
        # Center align text
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    
    # Style data rows with alternating colors
    for i, row in enumerate(table.rows[1:], 1):
        if i % 2 == 0:  # Every other row
            for cell in row.cells:
                shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{alt_row_color}"/>')
                cell._tc.get_or_add_tcPr().append(shading_elm)
        
        # Style all data cells
        for cell in row.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(10)
    
    # Set table alignment and borders
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

def add_colored_heading(doc, text, level=1, color='2F5597'):
    """Add a colored heading with custom styling"""
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.color.rgb = RGBColor.from_string(color)
        run.font.bold = True
        if level == 1:
            run.font.size = Pt(18)
        elif level == 2:
            run.font.size = Pt(14)
        else:
            run.font.size = Pt(12)
    return heading

def add_info_box(doc, title, content, bg_color='E8F4FD', border_color='4472C4'):
    """Add an information box with colored background"""
    # Create a table for the info box
    info_table = doc.add_table(rows=1, cols=1)
    cell = info_table.cell(0, 0)
    
    # Set background color
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)
    
    # Add title without emoji
    title_p = cell.paragraphs[0]
    title_run = title_p.add_run(f"■ {title}")
    title_run.font.bold = True
    title_run.font.size = Pt(12)
    title_run.font.color.rgb = RGBColor.from_string(border_color)
    
    # Add content
    content_p = cell.add_paragraph(content)
    content_p.style.font.size = Pt(10)
    
    # Set table width and borders
    info_table.autofit = False
    for row in info_table.rows:
        for cell in row.cells:
            cell.width = Inches(6.0)
    
    return info_table

def get_priority_symbol_and_color(priority):
    """Get Word-compatible symbol and color for priority levels"""
    priority_map = {
        'High': ('●', 'FF4444', 'FFEBEE'),
        'Medium': ('◐', 'FF9800', 'FFF3E0'), 
        'Low': ('○', '4CAF50', 'E8F5E8')
    }
    return priority_map.get(priority, ('◯', '9E9E9E', 'F5F5F5'))

def export_docx(summary: List[str], decisions: List[Dict], actions: List[Dict], 
                analytics: Optional[Dict] = None, export_options: Optional[Dict] = None) -> bytes:
    """Enhanced DOCX export with beautiful formatting and professional layout"""
    doc = Document()
    
    # Set document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.25)
    
    # Document title with custom styling (using Word-compatible symbols)
    title = doc.add_heading('', level=0)
    title_run = title.add_run('Teams Meeting Analysis Report')
    title_run.font.size = Pt(20)
    title_run.font.color.rgb = RGBColor(47, 85, 151)  # Professional blue
    title_run.font.bold = True
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add metadata in a professional info box
    metadata_content = f"Generated: {datetime.now().strftime('%B %d, %Y at %H:%M')}"
    if export_options:
        filters_applied = []
        if export_options.get('priorities') and export_options['priorities'] != ['all']:
            filters_applied.append(f"● Priorities: {', '.join(export_options['priorities'])}")
        if export_options.get('time_range'):
            tr = export_options['time_range']
            if tr.get('start') or tr.get('end'):
                filters_applied.append(f"◐ Time: {tr.get('start', '00:00')} - {tr.get('end', '23:59')}")
        if export_options.get('min_confidence'):
            filters_applied.append(f"★ Min Confidence: {float(export_options['min_confidence'])*100:.0f}%")
        if export_options.get('max_items'):
            filters_applied.append(f"■ Limited to: {export_options['max_items']} items")
        
        if filters_applied:
            metadata_content += "\n\nApplied Filters:\n" + "\n".join(filters_applied)
    
    add_info_box(doc, "Report Information", metadata_content)
    doc.add_paragraph()  # Spacer
    
    # Analytics Summary with beautiful formatting
    if analytics:
        add_colored_heading(doc, 'Executive Summary', level=2, color='2E7D32')
        
        # Create a more structured summary table
        summary_table = doc.add_table(rows=4, cols=4)
        summary_table.style = 'Table Grid'
        
        # Define summary stats with Word-compatible symbols and colors
        stats_data = [
            ('■', 'Action Items', str(len(actions)), '1976D2'),
            ('▲', 'Decisions', str(len(decisions)), '7B1FA2'),
            ('●', 'High Priority', str(len([a for a in actions if a.get('priority') == 'High'])), 'D32F2F'),
            ('♦', 'Assignees', str(analytics.get('workload_analysis', {}).get('total_assignees', 0)), '388E3C'),
            ('★', 'Success Rate', f"{analytics.get('quality_metrics', {}).get('success_rate', 0)}%", 'F57C00'),
            ('◆', 'AI Confidence', f"{analytics.get('confidence_scores', {}).get('actions', 0)*100:.0f}%", '5E35B1'),
            ('▼', 'Flagged Items', str(len([a for a in actions if a.get('flagged', False)])), 'FF9800'),
            ('♠', 'Quality Score', f"{analytics.get('quality_metrics', {}).get('items_per_line', 0):.1f}%", '00796B')
        ]
        
        # Fill the summary table
        for i, (icon, label, value, color) in enumerate(stats_data):
            row_idx = i // 2
            col_idx = (i % 2) * 2
            
            # Icon cell
            icon_cell = summary_table.cell(row_idx, col_idx)
            icon_cell.text = icon
            icon_cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            icon_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            
            # Content cell
            content_cell = summary_table.cell(row_idx, col_idx + 1)
            content_p = content_cell.paragraphs[0]
            
            # Add label
            label_run = content_p.add_run(f"{label}\n")
            label_run.font.size = Pt(9)
            label_run.font.color.rgb = RGBColor(100, 100, 100)
            
            # Add value
            value_run = content_p.add_run(value)
            value_run.font.size = Pt(14)
            value_run.font.bold = True
            value_run.font.color.rgb = RGBColor.from_string(color)
        
        # Style the summary table
        set_table_style(summary_table, '4472C4', 'F8F9FA')
        
        # Set column widths
        for i, width in enumerate([0.5, 1.5, 0.5, 1.5]):
            for row in summary_table.rows:
                row.cells[i].width = Inches(width)
        
        doc.add_paragraph()  # Spacer
    
    # Filter actions based on options
    if export_options:
        actions = filter_actions_by_options(actions, export_options)
        decisions = filter_actions_by_options(decisions, export_options)  # Apply same filters to decisions
    
    # Decisions Section with enhanced formatting
    if decisions:
        add_colored_heading(doc, 'Key Decisions Made', level=2, color='7B1FA2')
        
        # Create decisions table
        decisions_table = doc.add_table(rows=1, cols=4)
        decisions_table.style = 'Table Grid'
        
        # Headers with Word-compatible symbols
        headers = ['#', 'Decision', 'Stakeholders', 'Details']
        header_row = decisions_table.rows[0]
        for i, header in enumerate(headers):
            header_row.cells[i].text = header
        
        # Add decision rows
        for i, decision in enumerate(decisions, 1):
            row = decisions_table.add_row()
            
            # Decision number with circle background
            num_cell = row.cells[0]
            num_cell.text = str(i)
            num_cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Decision text
            decision_cell = row.cells[1]
            decision_text = decision.get('text', '')[:150] + ('...' if len(decision.get('text', '')) > 150 else '')
            decision_cell.text = decision_text
            
            # Stakeholders
            stakeholders_cell = row.cells[2]
            stakeholders = decision.get('stakeholders', [])
            stakeholders_cell.text = ', '.join(stakeholders) if stakeholders else 'Not specified'
            
            # Details with Word-compatible symbols
            details_cell = row.cells[3]
            details_parts = []
            if decision.get('ts'):
                details_parts.append(f"Time: {decision['ts']}")
            if decision.get('confidence'):
                conf = decision['confidence'] * 100
                conf_symbol = '●' if conf >= 80 else '◐' if conf >= 60 else '○'
                details_parts.append(f"Conf: {conf_symbol} {conf:.0f}%")
            
            details_cell.text = '\n'.join(details_parts) if details_parts else 'No details'
        
        # Style decisions table
        set_table_style(decisions_table, '7B1FA2', 'F3E5F5')
        
        # Set column widths
        col_widths = [0.5, 3.0, 1.5, 1.5]
        for i, width in enumerate(col_widths):
            for row in decisions_table.rows:
                row.cells[i].width = Inches(width)
        
        doc.add_paragraph()  # Spacer
    
    # Action Items Section with beautiful priority-based formatting
    if actions:
        add_colored_heading(doc, 'Action Items Breakdown', level=2, color='1976D2')
        
        # Group by priority for better organization
        priority_groups = {'High': [], 'Medium': [], 'Low': []}
        for action in actions:
            priority = action.get('priority', 'Medium')
            if priority in priority_groups:
                priority_groups[priority].append(action)
        
        for priority, items in priority_groups.items():
            if not items:
                continue
            
            # Get priority styling
            symbol, color, bg_color = get_priority_symbol_and_color(priority)
            
            # Priority subsection with colored background
            priority_heading = doc.add_heading('', level=3)
            priority_run = priority_heading.add_run(f'{symbol} {priority} Priority Tasks ({len(items)} items)')
            priority_run.font.color.rgb = RGBColor.from_string(color)
            priority_run.font.bold = True
            priority_run.font.size = Pt(13)
            
            # Create enhanced table for this priority group
            table = doc.add_table(rows=1, cols=6)
            table.style = 'Table Grid'
            table.autofit = False
            
            # Headers with Word-compatible format
            headers = ['#', 'Task Description', 'Owner', 'Due Date', 'Time', 'Confidence']
            header_row = table.rows[0]
            for i, header in enumerate(headers):
                header_row.cells[i].text = header
            
            # Add action rows with enhanced formatting
            for idx, action in enumerate(items, 1):
                row = table.add_row()
                
                # Row number
                row.cells[0].text = str(idx)
                row.cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                
                # Task description with truncation
                task_text = action.get('text', '')
                if len(task_text) > 120:
                    task_text = task_text[:117] + '...'
                row.cells[1].text = task_text
                
                # Owner with clear formatting
                owner = action.get('owner', 'Unassigned')
                row.cells[2].text = owner if owner != 'Unassigned' else 'Unassigned'
                
                # Due date with clear formatting
                due = action.get('due', 'Not set')
                row.cells[3].text = due if due != 'Not set' else 'Not set'
                
                # Time with clear formatting
                time_val = action.get('ts', 'N/A')
                row.cells[4].text = time_val if time_val != 'N/A' else 'N/A'
                
                # Confidence with Word-compatible indicators
                confidence = action.get('confidence', 0.5)
                conf_percentage = confidence * 100
                
                if conf_percentage >= 90:
                    conf_display = f"● {conf_percentage:.0f}% Excellent"
                elif conf_percentage >= 75:
                    conf_display = f"◐ {conf_percentage:.0f}% Good"
                elif conf_percentage >= 60:
                    conf_display = f"◑ {conf_percentage:.0f}% Fair"
                else:
                    conf_display = f"○ {conf_percentage:.0f}% Low"
                
                row.cells[5].text = conf_display
            
            # Apply priority-specific styling
            set_table_style(table, color, bg_color)
            
            # Set column widths for better readability
            col_widths = [0.4, 2.8, 1.0, 1.0, 0.8, 1.2]
            for i, width in enumerate(col_widths):
                for row in table.rows:
                    row.cells[i].width = Inches(width)
            
            # Add spacing between priority groups
            doc.add_paragraph()
    
    # Professional footer with branding
    doc.add_paragraph()  # Spacer
    
    # Add a separator line
    separator_p = doc.add_paragraph()
    separator_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    separator_run = separator_p.add_run('─' * 60)
    separator_run.font.color.rgb = RGBColor(200, 200, 200)
    
    # Footer with professional styling
    footer_table = doc.add_table(rows=1, cols=1)
    footer_cell = footer_table.cell(0, 0)
    
    # Set footer background
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8F9FA"/>')
    footer_cell._tc.get_or_add_tcPr().append(shading_elm)
    
    footer_p = footer_cell.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Main footer text
    main_text = footer_p.add_run('■ Generated by Teams Action Copilot')
    main_text.font.size = Pt(12)
    main_text.font.bold = True
    main_text.font.color.rgb = RGBColor(47, 85, 151)
    
    footer_p.add_run('\n')
    
    # Subtitle
    subtitle = footer_p.add_run('★ AI-Enhanced Meeting Analysis & Action Item Extraction')
    subtitle.font.size = Pt(10)
    subtitle.font.italic = True
    subtitle.font.color.rgb = RGBColor(100, 100, 100)
    
    footer_p.add_run('\n')
    
    # Timestamp
    timestamp = footer_p.add_run(f'Report generated on {datetime.now().strftime("%B %d, %Y at %H:%M:%S")}')
    timestamp.font.size = Pt(8)
    timestamp.font.color.rgb = RGBColor(150, 150, 150)
    
    # Set footer table width
    footer_table.autofit = False
    footer_cell.width = Inches(6.5)
    
    # Save document with enhanced formatting
    bio = BytesIO()
    doc.save(bio)
    bio.seek(0)
    return bio.getvalue()


def export_csv(actions: List[Dict], export_options: Optional[Dict] = None) -> bytes:
    """Enhanced CSV export with filtering options"""
    
    # Filter actions based on options
    if export_options:
        actions = filter_actions_by_options(actions, export_options)
    
    sio = StringIO()
    w = csv.writer(sio)
    
    # Enhanced headers
    headers = ['Title', 'AssignedTo', 'DueDate', 'Priority', 'Timestamp', 'Confidence', 
               'Evidence', 'AllAssignees', 'AllDates', 'ExportedOn']
    w.writerow(headers)
    
    export_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    for a in actions:
        # Handle lists for additional fields
        all_assignees = ', '.join(a.get('all_assignees', []))
        all_dates = ', '.join(a.get('all_dates', []))
        confidence = f"{a.get('confidence', 0.5)*100:.0f}%"
        
        w.writerow([
            a.get('text', ''),
            a.get('owner', 'N/A'),
            a.get('due', 'N/A'),
            a.get('priority', 'Medium'),
            a.get('ts', ''),
            confidence,
            a.get('evidence', ''),
            all_assignees,
            all_dates,
            export_time
        ])
    
    return sio.getvalue().encode('utf-8')

def get_available_export_options(actions: List[Dict], decisions: List[Dict]) -> Dict:
    """Get available options for export filtering"""
    # Get unique priorities
    priorities = set()
    for item in actions + decisions:
        priorities.add(item.get('priority', 'Medium'))
    
    # Get unique owners
    owners = set()
    for item in actions:
        if item.get('owner'):
            owners.add(item.get('owner'))
    
    # Get time range
    times = []
    for item in actions + decisions:
        if item.get('ts'):
            times.append(item['ts'])
    
    # Get confidence range
    confidences = []
    for item in actions + decisions:
        if item.get('confidence'):
            confidences.append(item['confidence'])
    
    return {
        'priorities': sorted(list(priorities)),
        'owners': sorted(list(owners)),
        'time_range': {
            'earliest': min(times) if times else '00:00',
            'latest': max(times) if times else '23:59'
        },
        'confidence_range': {
            'min': min(confidences) if confidences else 0.0,
            'max': max(confidences) if confidences else 1.0
        },
        'total_actions': len(actions),
        'total_decisions': len(decisions)
    }
