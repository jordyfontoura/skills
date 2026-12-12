import { readFileSync } from 'node:fs';
import type { PolicyV2 } from './policy.js';

export type Agent = 'codex' | 'claude-code';
export type Role = 'representative';
export interface Skill { name: string; group: string; description: string; related: string[]; knowledge: string[] }
export interface Knowledge { path: string; title: string; skills: string[] }
export interface Source { repository: string; sha: string; version: string; dirty: boolean; contentHash: string }
export interface Payload { schemaVersion: number; source: Source; skills: Skill[]; knowledge: Knowledge[]; roles: Role[]; files: Record<string, string>; modelTemplate: PolicyV2 }
export const payload: Payload = JSON.parse(readFileSync(new URL('../payload.json', import.meta.url), 'utf8'));
if (payload.schemaVersion !== 2) throw new Error('Versão de catálogo não suportada.');

export const scenarios = [
  { value: 'approval', label: 'Avaliar a abordagem antes de alterar', skills: ['propor', 'entrevistar'] },
  { value: 'product', label: 'Criar um produto do zero', skills: ['conceber', 'prototipar', 'pesquisar', 'escrever-objetivo'] },
  { value: 'quality', label: 'Avaliar e melhorar com críticos independentes', skills: ['criticar', 'subir-regua', 'delegar'] },
  { value: 'absence', label: 'Deixar o trabalho seguir enquanto você está ausente', skills: ['representante', 'andamento', 'delegar'] },
  { value: 'interface', label: 'Experimentar e avaliar interfaces', skills: ['criticar', 'prototipar'] },
];
export const roleDescriptions: Record<Role, string> = {
  representative: 'Decidir no lugar do usuário ausente, quando ele autorizar',
};
export const roleSkills: Record<Role, string[]> = {
  representative: ['representante', 'delegar'],
};
const available = new Set(payload.skills.map(skill => skill.name));
for (const name of [...scenarios.flatMap(s => s.skills), ...Object.values(roleSkills).flat()]) {
  if (!available.has(name)) throw new Error(`Recomendação aponta para skill ausente: ${name}`);
}
export function recommend(choices: string[]): string[] {
  return [...new Set(['propor', 'redigir',
    ...scenarios.filter(s => choices.includes(s.value)).flatMap(s => s.skills)])];
}
export function selectSkills(skills: string[], roles: Role[]): string[] {
  const selected = new Set([...skills, ...roles.flatMap(role => roleSkills[role])]);
  if (payload.skills.some(skill => selected.has(skill.name) && skill.knowledge.length)) selected.add('consultar');
  return [...selected].sort();
}
export function instructions(skills: string[]): string {
  const selected = new Set(skills);
  const lines = ['## Fluxo com as skills', ''];
  const rules: Record<string, string> = {
    propor: 'Quando eu pedir `propor`, apresente a abordagem e aguarde aprovação antes de alterar.',
    conceber: 'Para um produto ou funcionalidade substancial, use `conceber` e aguarde minha aprovação ao fim de cada etapa.',
    criticar: 'Use `criticar` para avaliar com nota e evidências; a crítica não corrige o produto.',
    delegar: 'Delegue apenas trabalho autorizado; configurar papéis não autoriza consultas.',
    representante: 'Consulte o `representante` só quando eu avisar que vou me ausentar e o autorizar.',
    redigir: 'Aplique `redigir` ao escrever ou revisar textos para leitores.',
    consultar: 'Use `consultar` para localizar os guias pertinentes na [biblioteca compartilhada](knowledge/harness/README.md), sem carregar todos de uma vez.',
  };
  for (const [name, rule] of Object.entries(rules)) if (selected.has(name)) lines.push(`- ${rule}`);
  lines.push('- Relate comandos e resultados observados; código lido não prova funcionamento.');
  lines.push('- Documente no projeto decisões, falhas, tentativas e pendências, para outra sessão retomar.');
  lines.push('- Preserve as instruções, convenções e permissões do projeto.');
  return lines.join('\n');
}
