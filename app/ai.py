import json
import re
import urllib.error
import urllib.request


class AIError(Exception):
    pass


SYSTEM_PROMPT = '''你是一名严谨的校园招聘简历匹配顾问。你只能依据用户提供的岗位 JD 和简历内容分析，不得虚构简历中不存在的经历、证书或数据。
请输出 JSON 对象，不要输出 Markdown 代码块或额外解释。字段如下：
{
  "score": 0到100的整数匹配分,
  "summary": "150字以内总体判断",
  "strengths": ["与岗位匹配的优势，3到5条"],
  "gaps": ["简历与JD之间的缺口，2到4条"],
  "suggestions": ["可执行的简历修改建议，3到5条，需说明应突出哪段经历"],
  "interview_questions": ["根据岗位和简历预测的面试问题，4到6条"],
  "action_plan": ["未来7天的投递与准备动作，3到5条"]
}
所有数组元素均为字符串。评分要考虑技能、项目经历、业务理解和可迁移能力，避免只按关键词数量打分。'''


def _extract_json(text):
    text = text.strip()
    fence = re.search(r'```(?:json)?\s*(.*?)\s*```', text, re.S)
    if fence:
        text = fence.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find('{')
        end = text.rfind('}')
        if start >= 0 and end > start:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                pass
    raise AIError('AI 返回内容不是有效 JSON，请重试或更换模型。')


def _request(config, messages):
    base_url = config.get('base_url', '').rstrip('/')
    api_key = config.get('api_key', '')
    model = config.get('model', '')
    if not base_url:
        raise AIError('尚未配置 AI 服务地址，请先到“设置”页填写。')
    if not model:
        raise AIError('尚未配置模型名称，请先到“设置”页填写。')
    if not api_key and 'localhost' not in base_url and '127.0.0.1' not in base_url:
        raise AIError('尚未配置 API Key，请先到“设置”页填写。本地 Ollama 服务可留空 Key。')

    payload = json.dumps({
        'model': model,
        'messages': messages,
        'temperature': 0.3,
    }).encode('utf-8')
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    request = urllib.request.Request(
        f'{base_url}/chat/completions',
        data=payload,
        headers=headers,
        method='POST',
    )
    try:
        with urllib.request.urlopen(request, timeout=int(config.get('timeout', 45))) as response:
            body = json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as exc:
        detail = ''
        try:
            err_body = json.loads(exc.read().decode('utf-8'))
            detail = err_body.get('error', {}).get('message', '') or str(err_body)[:300]
        except Exception:
            detail = str(exc)
        raise AIError(f'AI 服务请求失败（HTTP {exc.code}）：{detail}') from exc
    except urllib.error.URLError as exc:
        raise AIError(f'无法连接 AI 服务，请检查网络、接口地址或本地模型服务。原因：{exc.reason}') from exc
    except TimeoutError as exc:
        raise AIError('AI 响应超时，请稍后重试，或在设置中延长超时时间。') from exc
    except Exception as exc:
        raise AIError(f'AI 调用出现未知错误：{exc}') from exc

    try:
        return body['choices'][0]['message']['content']
    except (KeyError, IndexError, TypeError) as exc:
        raise AIError('AI 服务返回结构异常，请更换兼容 OpenAI Chat Completions 的模型服务。') from exc


def analyze_match(config, job, resume):
    user_prompt = f'''岗位名称：{job['title']}
公司：{job['company']}
工作地点：{job['location']}
薪资：{job['salary']}

岗位 JD：
{job['jd_text']}

简历名称：{resume['name']}
求职方向：{resume['target_direction']}
简历正文：
{resume['content']}

请严格按系统要求输出 JSON。'''
    content = _request(config, [
        {'role': 'system', 'content': SYSTEM_PROMPT},
        {'role': 'user', 'content': user_prompt},
    ])
    data = _extract_json(content)
    return normalize_report(data, content)


def test_connection(config):
    content = _request(config, [
        {'role': 'user', 'content': '只回复两个字：正常'},
    ])
    return content[:50]


def normalize_report(data, raw):
    def as_list(value):
        if isinstance(value, list):
            return [str(x).strip() for x in value if str(x).strip()]
        if isinstance(value, str) and value.strip():
            return [value.strip()]
        return []

    try:
        score = int(float(data.get('score', 0)))
    except (TypeError, ValueError):
        score = 0
    score = max(0, min(100, score))
    return {
        'score': score,
        'summary': str(data.get('summary', '')).strip() or '模型未返回总体判断。',
        'strengths': as_list(data.get('strengths')),
        'gaps': as_list(data.get('gaps')),
        'suggestions': as_list(data.get('suggestions')),
        'interview_questions': as_list(data.get('interview_questions')),
        'action_plan': as_list(data.get('action_plan')),
        'raw_response': raw,
    }


def format_report(report):
    labels = [
        ('summary', '总体判断'),
        ('strengths', '匹配优势'),
        ('gaps', '能力缺口'),
        ('suggestions', '简历修改建议'),
        ('interview_questions', '面试预测问题'),
        ('action_plan', '7天行动清单'),
    ]
    lines = [f"匹配评分：{report.get('score', 0)} / 100", '']
    for key, label in labels:
        value = report.get(key, '')
        lines.append(f'【{label}】')
        if isinstance(value, list):
            if value:
                lines.extend(f'{i}. {item}' for i, item in enumerate(value, 1))
            else:
                lines.append('模型未返回该部分内容。')
        else:
            lines.append(value or '模型未返回该部分内容。')
        lines.append('')
    return '\n'.join(lines).strip()
