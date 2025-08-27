import json
import csv
import requests
from datetime import datetime
import re

def get_nested(obj, path, default=''):
    for key in path:
        if isinstance(obj, dict) and key in obj:
            obj = obj[key]
        elif isinstance(obj, list) and isinstance(key, int) and 0 <= key < len(obj):
            obj = obj[key]
        else:
            return default
    return obj if obj is not None else default

def clean_html(text):
    if not text: return ""
    return re.sub(r'\s+', ' ', re.sub('<.*?>', '', text)).strip()

def extract_courses(data):
    courses = []
    path = ['result', 'pageContext', 'globalContext', 'trainings', 'coursesEN', 'entities']
    course_data = get_nested(data, path, [])
    
    print(f"✅ Found {len(course_data)} courses")
    
    csv_cols = ['title', 'url', 'description', 'includes_labs', 'instructor_led', 'type', 'skill_level', 'cost_type', 'target_role']
    
    for i, c in enumerate(course_data):
        if not c: continue
        if i % 20 == 0: print(f"📚 Processing {i+1}/{len(course_data)}")
        
        try:
            url_path = get_nested(c, ['entityUrl', 'path'])
            desc = get_nested(c, ['body', 'processed'])
            
            course = {
                'id': c.get('id', ''),
                'title': c.get('title', ''),
                'url': f"https://www.databricks.com{url_path}" if url_path else '',
                'price': float(c.get('price', '0.00')) if c.get('price') else 0.0,
                'duration_seconds': c.get('duration', 0),
                'duration_hours': round(c.get('duration', 0) / 3600, 2) if c.get('duration') else 0,
                'description': clean_html(desc),
                'includes_labs': c.get('includesLabs', False),
                'instructor_led': c.get('instructorLed', False),
                'type': get_nested(c, ['type', 0, 'entity', 'name']) if c.get('type') and len(c.get('type', [])) > 0 else '',
                'skill_level': get_nested(c, ['skillLevel', 'entity', 'name']),
                'cost_type': get_nested(c, ['cost', 'entity', 'name']),
                'target_role': get_nested(c, ['role', 'entity', 'name']),
                'session_count': len(c.get('sessions', [])),
                'upcoming_sessions': [get_nested(s, ['entity', 'startDate', 'value']) for s in c.get('sessions', []) if get_nested(s, ['entity', 'startDate', 'value'])],
                'extracted_at': datetime.now().isoformat()
            }
            courses.append(course)
        except:
            continue
    
    with open("databricks_courses.json", 'w', encoding='utf-8') as f:
        json.dump(courses, f, indent=2, ensure_ascii=False)
    
    with open("databricks_courses.csv", 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=csv_cols)
        writer.writeheader()
        for course in courses:
            writer.writerow({col: course.get(col, '') for col in csv_cols})
    
    print(f"✅ Saved {len(courses)} courses to JSON and CSV")
    
    types = {}
    levels = {}
    costs = {}
    for c in courses:
        types[c.get('type', 'Unknown')] = types.get(c.get('type', 'Unknown'), 0) + 1
        levels[c.get('skill_level', 'Unknown')] = levels.get(c.get('skill_level', 'Unknown'), 0) + 1
        costs[c.get('cost_type', 'Unknown')] = costs.get(c.get('cost_type', 'Unknown'), 0) + 1
    
    print(f"\n📊 Summary: {len(courses)} courses")
    print("Types:", dict(sorted(types.items())))
    print("Levels:", dict(sorted(levels.items())))
    print("Costs:", dict(sorted(costs.items())))
    
    if courses:
        s = courses[0]
        print(f"\n🎯 Sample: {s.get('title', 'N/A')} | {s.get('type', 'N/A')} | {s.get('duration_hours', 0)}h")
    
    return courses

def main():
    url = "https://www.databricks.com/trainings-assets/page-data/training/catalog/page-data.json"
    print("🚀 Starting extraction...")
    
    try:
        data = requests.get(url).json()
        print("✅ Data fetched")
        extract_courses(data)
        print("🎉 Complete!")
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    return 0

if __name__ == "__main__":
    exit(main())
