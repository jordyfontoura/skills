"""Gera métricas estruturais e gráfico de cobertura, sem inferir eficácia ou execução."""
import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]


def main():
    cases = json.loads((ROOT / 'evals/cases.json').read_text(encoding='utf-8'))
    skills = list((ROOT / 'skills').glob('*/*/SKILL.md'))
    splits = Counter(case['split'] for case in cases)
    modes = Counter(case['mode'] for case in cases)
    data = {'generated_at': datetime.now(timezone.utc).isoformat(),
            'revision': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
            'skill_count': len(skills), 'case_count': len(cases), 'splits': dict(splits),
            'modes': dict(modes), 'variants': 3, 'planned_runs_at_three_trials': len(cases) * 3 * 3,
            'behavioral_matrix_status': 'pending',
            'sources': ['skills/*/*/SKILL.md', 'evals/cases.json'],
            'limits': 'Contagens estruturais, não resultados de execução nem ganho comportamental.'}
    (ROOT / 'docs/data/project-metrics.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    rows = [('Desenvolvimento', splits['development']), ('Reserva', splits['holdout']),
            ('Com artefatos observáveis', modes['observed']), ('Questionários', modes['questionnaire'])]
    content = []
    for index, (label, count) in enumerate(rows):
        y = 115 + index * 48
        content.append(f'<text x="24" y="{y}" fill="#d4d4d8">{label}</text><rect x="290" y="{y-17}" width="{count/max(1,len(cases))*330}" height="22" fill="#a1a1aa"/><text x="650" y="{y}" fill="#fafafa">{count}</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 350" role="img" aria-labelledby="title desc">
<title id="title">Cobertura planejada das avaliações</title><desc id="desc">{len(skills)} skills e {len(cases)} casos. Desenvolvimento e reserva dividem os casos; artefatos e questionários mostram outra divisão dos mesmos casos. Matriz real pendente.</desc>
<rect width="720" height="350" rx="16" fill="#09090b"/>
<g font-family="system-ui, sans-serif" font-size="18"><text x="24" y="40" fill="#fafafa" font-size="24">{len(skills)} skills · {len(cases)} cenários de avaliação</text>
<text x="24" y="70" fill="#a1a1aa">Duas divisões dos mesmos casos · escala de 0 a {len(cases)}</text>
{''.join(content)}<text x="24" y="330" fill="#a1a1aa">Cobertura planejada. Execuções reais ainda pendentes.</text></g></svg>'''
    (ROOT / 'docs/assets/eval-coverage.svg').write_text(svg, encoding='utf-8', newline='\n')
    print(json.dumps(data, ensure_ascii=False))


if __name__ == '__main__':
    main()
