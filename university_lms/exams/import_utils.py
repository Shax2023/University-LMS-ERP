import json
from .models import Question, Answer


def import_questions(test, file) -> int:
    name = file.name.lower()
    count = 0

    if name.endswith('.json'):
        data = json.loads(file.read())
        for item in data:
            q = Question.objects.create(
                test=test,
                text=item['text'],
                question_type=item.get('type', 'multiple_choice'),
                points=item.get('points', 1),
            )
            for ans in item.get('answers', []):
                Answer.objects.create(
                    question=q,
                    text=ans['text'],
                    is_correct=ans.get('is_correct', False),
                )
            count += 1

    elif name.endswith('.xlsx') or name.endswith('.xls'):
        import pandas as pd
        df = pd.read_excel(file)
        for _, row in df.iterrows():
            q = Question.objects.create(
                test=test,
                text=str(row.get('question', '')),
                question_type='multiple_choice',
                points=int(row.get('points', 1)),
            )
            for i in range(1, 6):
                ans_text = str(row.get(f'answer{i}', '')).strip()
                if ans_text and ans_text != 'nan':
                    is_correct = str(row.get('correct', '1')) == str(i)
                    Answer.objects.create(question=q, text=ans_text, is_correct=is_correct, order=i)
            count += 1

    elif name.endswith('.docx'):
        from docx import Document
        doc = Document(file)
        current_q = None
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            if text.startswith('Q:') or text.startswith('?'):
                q_text = text.lstrip('Q:?').strip()
                current_q = Question.objects.create(test=test, text=q_text, question_type='multiple_choice', points=1)
                count += 1
            elif text.startswith('+') and current_q:
                Answer.objects.create(question=current_q, text=text[1:].strip(), is_correct=True)
            elif text.startswith('-') and current_q:
                Answer.objects.create(question=current_q, text=text[1:].strip(), is_correct=False)

    elif name.endswith('.pdf'):
        import pdfplumber
        with pdfplumber.open(file) as pdf:
            lines = []
            for page in pdf.pages:
                lines.extend((page.extract_text() or '').split('\n'))
        current_q = None
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if line.startswith('Q:') or line[0].isdigit() and '.' in line[:4]:
                q_text = line.split('.', 1)[-1].strip() if '.' in line[:4] else line[2:].strip()
                current_q = Question.objects.create(test=test, text=q_text, question_type='multiple_choice', points=1)
                count += 1
            elif line.startswith('*') and current_q:
                Answer.objects.create(question=current_q, text=line[1:].strip(), is_correct=True)
            elif line.startswith(('A)', 'B)', 'C)', 'D)')) and current_q:
                Answer.objects.create(question=current_q, text=line[2:].strip(), is_correct=False)

    return count
