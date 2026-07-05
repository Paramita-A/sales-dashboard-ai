import google.generativeai as genai
from django.conf import settings


def _get_model():
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel('gemini-1.5-flash')


def ask_about_data(question: str, ai_context: str) -> dict:
    """
    Send a natural-language question about the dataset to Gemini.

    Returns:
        {'answer': str, 'error': None}  on success
        {'answer': None, 'error': str}  on failure
    """
    model = _get_model()

    if model is None:
        return {
            'answer': None,
            'error': (
                'Gemini API key is not configured. '
                'Add GEMINI_API_KEY to your .env file. '
                'Get a free key at https://aistudio.google.com/app/apikey'
            )
        }

    prompt = f"""You are a data analyst assistant. A user has uploaded a sales dataset.
Here is a statistical summary of the dataset:

{ai_context}

The user is asking: "{question}"

Give a clear, concise answer based strictly on the data summary above.
- Use specific numbers from the summary when relevant.
- If the question cannot be answered from the available data, say so clearly.
- Keep the answer to 3-5 sentences maximum.
- Do not make up data that isn't in the summary.
"""

    try:
        response = model.generate_content(prompt)
        answer = response.text.strip()
        return {'answer': answer, 'error': None}

    except Exception as e:
        error_msg = str(e)
        # Give a friendlier message for common API errors
        if 'API_KEY_INVALID' in error_msg or '400' in error_msg:
            return {'answer': None, 'error': 'Invalid Gemini API key. Please check your .env file.'}
        if 'quota' in error_msg.lower() or '429' in error_msg:
            return {'answer': None, 'error': 'API rate limit reached. Please wait a minute and try again.'}
        return {'answer': None, 'error': f'AI service error: {error_msg}'}


def get_auto_insights(ai_context: str) -> dict:
    """
    Automatically generate 3 business insights from the dataset
    without the user asking anything — shown on the dashboard by default.
    """
    model = _get_model()
    if model is None:
        return {'insights': [], 'error': None}  # silently skip if no key

    prompt = f"""You are a data analyst. Here is a summary of a sales dataset:

{ai_context}

Generate exactly 3 short, actionable business insights from this data.
Format your response as exactly 3 lines, each starting with a bullet point (•).
Each insight should be one sentence and reference specific numbers.
Do not number them, do not add headings.
"""

    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()
        insights = [
            line.strip().lstrip('•').strip()
            for line in raw.split('\n')
            if line.strip().startswith('•')
        ]
        return {'insights': insights[:3], 'error': None}
    except Exception:
        return {'insights': [], 'error': None}  # fail silently for auto insights
