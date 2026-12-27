#!/usr/bin/env node
// Grava um roteiro de passos num navegador e entrega um vídeo MP4.
// Usa o Playwright instalado no projeto em que roda (1.59 ou mais recente) e, quando
// presentes no PATH, ffmpeg e ffprobe. Não acessa a rede além das páginas do roteiro.

import { spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const ACTIONS = ['goto', 'click', 'fill', 'select', 'check', 'uncheck', 'hover', 'press', 'scroll', 'highlight', 'wait'];
const TARGET_KEYS = ['role', 'label', 'text', 'placeholder', 'testId', 'css'];
const NEEDS_TARGET = ['click', 'fill', 'select', 'check', 'uncheck', 'hover', 'scroll', 'highlight'];
const NEEDS_VALUE = ['goto', 'fill', 'select', 'press'];
const STEP_KEYS = ['chapter', 'description', 'tag', 'items', 'action', 'target', 'value', 'url', 'caption', 'narration',
  'pause', 'badge', 'tone'];
const TONES = { neutral: '#2563eb', before: '#b45309', after: '#15803d' };
const ROOT_KEYS = ['title', 'description', 'baseUrl', 'viewport', 'locale', 'storageState', 'timeout',
  'narration', 'setup', 'steps'];
const ATTACH_LIMIT = 10 * 1024 * 1024;
const ENV = /\$\{([A-Z_][A-Z0-9_]*)\}/g;

const CAPTION = text => `<div style="position:fixed;left:0;right:0;bottom:6%;display:flex;justify-content:center;padding:0 8%">
<span style="background:rgba(17,17,17,.88);color:#fff;padding:10px 20px;border-radius:8px;font:500 22px/1.35 system-ui,sans-serif;text-align:center;box-shadow:0 4px 16px rgba(0,0,0,.25)">${escapeHtml(text)}</span></div>`;

const CARD = step => `<div style="position:fixed;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.5);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);font-family:system-ui,sans-serif">
<div style="background:#111827;color:#fff;border-radius:16px;padding:36px 48px;max-width:68%;box-shadow:0 24px 64px rgba(0,0,0,.45)">
${step.tag ? `<div style="display:inline-block;background:${TONES[step.tone ?? 'neutral']};border-radius:999px;padding:4px 14px;margin-bottom:14px;font:600 16px/1.4 system-ui,sans-serif;letter-spacing:.04em;text-transform:uppercase">${escapeHtml(step.tag)}</div>` : ''}
<div style="font:600 34px/1.2 system-ui,sans-serif">${escapeHtml(step.chapter)}</div>
${step.description ? `<div style="margin-top:10px;color:#cbd5e1;font:400 20px/1.4 system-ui,sans-serif">${escapeHtml(step.description)}</div>` : ''}
${step.items ? `<ul style="margin:18px 0 0;padding-left:24px;color:#e2e8f0;font:400 21px/1.6 system-ui,sans-serif">${step.items.map(item => `<li>${escapeHtml(item)}</li>`).join('')}</ul>` : ''}
</div></div>`;

const BADGE = (text, tone) => `<div style="position:fixed;top:14px;left:0;right:0;display:flex;justify-content:center"><div style="background:${TONES[tone ?? 'neutral']};color:#fff;border-radius:8px;padding:6px 16px;font:700 18px/1.4 system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;box-shadow:0 4px 14px rgba(0,0,0,.3)">${escapeHtml(text)}</div></div>`;

const RING = box => `<div style="position:fixed;left:${box.x - 8}px;top:${box.y - 8}px;width:${box.width + 16}px;height:${box.height + 16}px;box-sizing:border-box;border:3px solid #f59e0b;border-radius:10px;box-shadow:0 0 0 9999px rgba(15,23,42,.45)"></div>`;

function escapeHtml(text) {
  return text.replace(/[&<>"]/g, character => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[character]);
}

function fail(message) {
  console.error(message);
  process.exit(1);
}

export function validate(script) {
  const errors = [];
  const isText = value => typeof value === 'string' && value.trim() !== '';
  if (!script || typeof script !== 'object' || Array.isArray(script)) return ['o roteiro deve ser um objeto JSON'];
  for (const key of Object.keys(script)) {
    if (!ROOT_KEYS.includes(key)) errors.push(`${key}: campo desconhecido`);
  }
  if (!isText(script.title)) errors.push('title: informe o título do vídeo');
  if (script.viewport !== undefined) {
    const { width, height } = script.viewport ?? {};
    if (!Number.isInteger(width) || !Number.isInteger(height) || width < 320 || height < 240) {
      errors.push('viewport: informe width e height inteiros, a partir de 320x240');
    } else if (width % 2 || height % 2) errors.push('viewport: width e height devem ser pares');
  }
  if (script.narration !== undefined && !(isText(script.narration?.command) && script.narration.command.includes('{out}'))) {
    errors.push('narration.command: informe o comando que lê o texto da entrada padrão e grava o áudio em {out}');
  }
  if (!Array.isArray(script.steps) || script.steps.length === 0) errors.push('steps: informe ao menos um passo');
  for (const [list, recorded] of [['setup', false], ['steps', true]]) {
    if (script[list] === undefined) continue;
    if (!Array.isArray(script[list])) { errors.push(`${list}: deve ser uma lista`); continue; }
    script[list].forEach((step, index) => {
      const at = `${list}[${index}]`;
      if (!step || typeof step !== 'object' || Array.isArray(step)) { errors.push(`${at}: deve ser um objeto`); return; }
      for (const key of Object.keys(step)) if (!STEP_KEYS.includes(key)) errors.push(`${at}.${key}: campo desconhecido`);
      if (step.chapter !== undefined) {
        if (!recorded) errors.push(`${at}: a preparação não mostra capítulos`);
        if (!isText(step.chapter)) errors.push(`${at}.chapter: informe o título do capítulo`);
        if (step.action !== undefined || step.target !== undefined) errors.push(`${at}: um capítulo não executa ação`);
        if (step.tag !== undefined && !isText(step.tag)) errors.push(`${at}.tag: informe o texto da etiqueta`);
        if (step.items !== undefined && !(Array.isArray(step.items) && step.items.length && step.items.every(isText))) {
          errors.push(`${at}.items: informe uma lista de textos`);
        }
        if (step.badge !== undefined) errors.push(`${at}: um capítulo não muda o selo; use um passo de ação`);
        if (step.tone !== undefined && !TONES[step.tone]) errors.push(`${at}.tone: use um de ${Object.keys(TONES).join(', ')}`);
        return;
      }
      if (step.tag !== undefined || step.items !== undefined) errors.push(`${at}: tag e items pertencem a um capítulo`);
      if (step.badge !== undefined && typeof step.badge !== 'string') errors.push(`${at}.badge: informe o texto do selo, ou "" para retirá-lo`);
      if (step.tone !== undefined && !TONES[step.tone]) errors.push(`${at}.tone: use um de ${Object.keys(TONES).join(', ')}`);
      if (step.action === undefined) {
        if (!recorded || !(isText(step.caption) || isText(step.narration) || step.badge !== undefined)) {
          errors.push(`${at}: informe action, chapter ou, na gravação, caption, narration ou badge`);
        }
      } else if (!ACTIONS.includes(step.action)) {
        errors.push(`${at}.action: use uma de ${ACTIONS.join(', ')}`);
        return;
      }
      if (step.target !== undefined) {
        const kinds = TARGET_KEYS.filter(key => step.target?.[key] !== undefined);
        if (kinds.length !== 1 || !isText(step.target[kinds[0]])) {
          errors.push(`${at}.target: informe exatamente um de ${TARGET_KEYS.join(', ')}`);
        }
      }
      if (NEEDS_TARGET.includes(step.action) && step.target === undefined) errors.push(`${at}: ${step.action} exige target`);
      if (NEEDS_VALUE.includes(step.action) && typeof step.value !== 'string') errors.push(`${at}: ${step.action} exige value em texto`);
      if (step.action === 'wait') {
        const forms = [typeof step.value === 'number', step.target !== undefined, isText(step.url)].filter(Boolean);
        if (forms.length !== 1) errors.push(`${at}: wait exige só um de value em milissegundos, target ou url`);
      }
      if (step.pause !== undefined && !(Number.isFinite(step.pause) && step.pause >= 0)) errors.push(`${at}.pause: informe milissegundos`);
      if (!recorded && (step.caption !== undefined || step.narration !== undefined || step.badge !== undefined
        || step.action === 'highlight')) {
        errors.push(`${at}: a preparação não é gravada; retire caption, narration, badge e highlight`);
      }
    });
  }
  return errors;
}

export function variables(script) {
  return [...new Set([...JSON.stringify(script).matchAll(ENV)].map(match => match[1]))].sort();
}

function expand(value) {
  if (typeof value !== 'string') return value;
  return value.replace(ENV, (_, name) => process.env[name] ?? fail(`Defina a variável de ambiente ${name}.`));
}

function load(file) {
  if (!file) fail('Informe o arquivo do roteiro.');
  let script;
  try {
    script = JSON.parse(readFileSync(file, 'utf8'));
  } catch (error) {
    fail(`Não foi possível ler ${file}: ${error.message}`);
  }
  const errors = validate(script);
  if (errors.length) fail(`Roteiro inválido:\n${errors.map(error => `- ${error}`).join('\n')}`);
  return script;
}

function has(command) {
  return spawnSync(command, ['-version'], { stdio: 'ignore' }).status === 0;
}

function run(command, args) {
  const result = spawnSync(command, args, { encoding: 'utf8' });
  if (result.status !== 0) throw new Error(`${command} falhou: ${(result.stderr || '').trim().split('\n').slice(-3).join(' ')}`);
  return result.stdout;
}

function duration(file) {
  return Number(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file]).trim());
}

function locate(page, target) {
  if (target.role) return page.getByRole(target.role, target.name ? { name: target.name, exact: target.exact } : {});
  if (target.label) return page.getByLabel(target.label, { exact: target.exact });
  if (target.text) return page.getByText(target.text, { exact: target.exact });
  if (target.placeholder) return page.getByPlaceholder(target.placeholder, { exact: target.exact });
  if (target.testId) return page.getByTestId(target.testId);
  return page.locator(target.css);
}

async function act(page, step, base, recorded) {
  const target = step.target && locate(page, step.target);
  const value = expand(step.value);
  switch (step.action) {
    case 'goto': return page.goto(base ? new URL(value, base).href : value);
    case 'click': return target.click();
    case 'fill':
      if (!recorded) return target.fill(value);
      await target.fill('');
      return target.pressSequentially(value, { delay: value.length > 60 ? 15 : 45 });
    case 'select': return target.selectOption({ label: value });
    case 'check': return target.check();
    case 'uncheck': return target.uncheck();
    case 'hover': return target.hover();
    case 'press': return target ? target.press(value) : page.keyboard.press(value);
    case 'scroll': return target.scrollIntoViewIfNeeded();
    case 'highlight': {
      await target.scrollIntoViewIfNeeded();
      await target.waitFor({ state: 'visible' });
      return page.screencast.showOverlay(RING(await target.boundingBox()));
    }
    case 'wait':
      if (target) return target.waitFor({ state: 'visible' });
      if (step.url) return page.waitForURL(expand(step.url));
      return page.waitForTimeout(step.value);
    default: return undefined;
  }
}

function speak(command, text, out) {
  return new Promise((resolve, reject) => {
    const child = spawn(command.replaceAll('{out}', `"${out}"`), {
      shell: true,
      stdio: ['pipe', 'ignore', 'pipe'],
      env: { ...process.env, PYTHONUTF8: '1' },
    });
    let stderr = '';
    child.stderr.on('data', chunk => { stderr += chunk; });
    child.on('error', reject);
    child.on('close', code => (code === 0 && existsSync(out)
      ? resolve()
      : reject(new Error(`o comando de narração falhou (código ${code}): ${stderr.trim().split('\n').slice(-2).join(' ')}`))));
    child.stdin.end(text);
  });
}

function playwright() {
  const require = createRequire(path.join(process.cwd(), 'package.json'));
  for (const name of ['playwright', '@playwright/test']) {
    try {
      return require(name);
    } catch (error) {
      if (error.code !== 'MODULE_NOT_FOUND') throw error;
    }
  }
  return fail('Playwright não encontrado neste projeto. Instale com `npm install --save-dev playwright` '
    + 'e `npx playwright install chromium`.');
}

async function record(file, options) {
  const script = load(file);
  const out = path.resolve(options.out ?? fail('Informe --out <video.mp4>.'));
  if (path.extname(out).toLowerCase() !== '.mp4') fail('--out deve terminar em .mp4.');
  const missing = variables(script).filter(name => process.env[name] === undefined);
  if (missing.length) fail(`Defina as variáveis de ambiente: ${missing.join(', ')}.`);
  const converts = has('ffmpeg') && has('ffprobe');
  const { chromium } = playwright();
  mkdirSync(path.dirname(out), { recursive: true });
  const work = mkdtempSync(path.join(tmpdir(), 'demonstrar-'));
  const raw = path.join(work, 'raw.webm');
  const warnings = [];

  const spoken = script.steps.map(() => null);
  const wantsVoice = script.steps.some(step => step.narration);
  if (wantsVoice && !options.silent && script.narration && converts) {
    for (const [index, step] of script.steps.entries()) {
      if (!step.narration) continue;
      const audio = path.join(work, `voice-${index}.wav`);
      await speak(script.narration.command, step.narration, audio);
      spoken[index] = { file: audio, length: duration(audio) * 1000 };
    }
  } else if (wantsVoice && !options.silent) {
    warnings.push(script.narration ? 'Narração omitida: ffmpeg e ffprobe não estão no PATH.'
      : 'Narração omitida: o roteiro não define narration.command.');
  }

  const viewport = script.viewport ?? { width: 1280, height: 720 };
  const base = script.baseUrl && expand(script.baseUrl);
  const browser = await chromium.launch({ headless: !options.headed });
  const context = await browser.newContext({
    viewport,
    locale: script.locale ?? 'pt-BR',
    storageState: script.storageState ? path.resolve(path.dirname(file), script.storageState) : undefined,
  });
  context.setDefaultTimeout(script.timeout ?? 15000);
  const page = await context.newPage();
  if (!page.screencast?.showActions) {
    await browser.close();
    fail('Este Playwright não tem a gravação com anotações. Atualize para a versão 1.59 ou mais recente.');
  }

  const timeline = [];
  let failure = null;
  let started = 0;
  let recording = false;
  let badge = null;
  try {
    for (const [index, step] of (script.setup ?? []).entries()) {
      try {
        await act(page, step, base, false);
      } catch (error) {
        throw new Error(`setup[${index}]: ${error.message.split('\n')[0]}`);
      }
    }
    await page.screencast.start({ path: raw, size: viewport });
    started = Date.now();
    recording = true;
    await page.screencast.showActions({ duration: 700, style: { title: 'display: none' } });
    for (const [index, step] of script.steps.entries()) {
      const begin = Date.now();
      const voice = spoken[index];
      try {
        if (step.chapter) {
          const reading = 1500 + 45 * (step.description?.length ?? 0) + 800 * (step.items?.length ?? 0);
          const card = await page.screencast.showOverlay(CARD(step));
          await page.waitForTimeout(Math.max(reading, voice ? voice.length + 300 : 0));
          await card.dispose();
        } else {
          if (step.badge !== undefined) {
            await badge?.overlay.dispose();
            badge = step.badge ? { html: BADGE(step.badge, step.tone) } : null;
            if (badge) badge.overlay = await page.screencast.showOverlay(badge.html);
          }
          const caption = step.caption ? await page.screencast.showOverlay(CAPTION(step.caption)) : null;
          if (caption || voice) await page.waitForTimeout(500);
          const ring = await act(page, step, base, true);
          if (step.action === 'goto' && badge) {
            await badge.overlay.dispose();
            badge.overlay = await page.screencast.showOverlay(badge.html);
          }
          const reading = step.caption ? Math.max(1400, step.caption.length * 55) : 0;
          const hold = Math.max(reading, voice ? voice.length + 250 : 0) - (Date.now() - begin);
          await page.waitForTimeout(Math.max(step.pause ?? 700, hold));
          if (step.action === 'highlight') await ring.dispose();
          if (caption) await caption.dispose();
        }
      } catch (error) {
        failure = { step: index + 1, message: error.message.split('\n')[0] };
      }
      timeline.push({
        step: index + 1,
        kind: step.chapter ? 'chapter' : step.action ?? 'hold',
        text: step.chapter ?? step.caption ?? null,
        start: (begin - started) / 1000,
        end: (Date.now() - started) / 1000,
      });
      if (failure) break;
    }
  } catch (error) {
    failure = { step: null, message: error.message.split('\n')[0] };
  } finally {
    if (recording) await page.screencast.stop();
    await browser.close();
  }

  const report = { title: script.title, output: null, failure, warnings, steps: timeline };
  const reportFile = out.replace(/\.mp4$/i, '.report.json');
  const finish = () => {
    writeFileSync(reportFile, JSON.stringify(report, null, 2) + '\n');
    if (!options.keepWork) rmSync(work, { recursive: true, force: true });
    console.log(JSON.stringify({ ...report, steps: timeline.length, report: reportFile }, null, 2));
    process.exit(failure ? 1 : 0);
  };
  if (!recording) finish();
  if (!converts) {
    report.output = out.replace(/\.mp4$/i, '.webm');
    renameSync(raw, report.output);
    warnings.push('ffmpeg e ffprobe não estão no PATH: o vídeo ficou em WebM, sem narração e sem quadros de conferência.');
    finish();
  }

  const voices = failure ? [] : spoken.map((voice, index) => voice && { ...voice, at: timeline[index].start + 0.4 }).filter(Boolean);
  const args = ['-v', 'error', '-y', '-i', raw];
  for (const voice of voices) args.push('-i', voice.file);
  if (voices.length) {
    const delayed = voices.map((voice, index) => `[${index + 1}:a]adelay=${Math.round(voice.at * 1000)}:all=1[a${index}]`);
    const mix = `${voices.map((_, index) => `[a${index}]`).join('')}amix=inputs=${voices.length}:normalize=0[voice]`;
    args.push('-filter_complex', [...delayed, mix].join(';'), '-map', '0:v', '-map', '[voice]', '-c:a', 'aac', '-b:a', '128k');
  }
  args.push('-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-pix_fmt', 'yuv420p', '-r', '25',
    '-movflags', '+faststart', failure ? out.replace(/\.mp4$/i, '.failed.mp4') : out);
  run('ffmpeg', args);
  report.output = args.at(-1);
  report.duration = duration(report.output);
  report.bytes = statSync(report.output).size;
  report.narrated = voices.length > 0;
  if (report.bytes > ATTACH_LIMIT) {
    warnings.push('O vídeo passa de 10 MB, limite de anexo de vídeo do GitHub nos planos gratuitos. Encurte o roteiro ou reduza o viewport.');
  }

  const frames = out.replace(/\.mp4$/i, '.frames');
  rmSync(frames, { recursive: true, force: true });
  mkdirSync(frames, { recursive: true });
  for (const entry of timeline) {
    const at = Math.max(0, Math.min(entry.end - 0.2, report.duration - 0.1));
    const frame = path.join(frames, `step-${String(entry.step).padStart(2, '0')}.png`);
    spawnSync('ffmpeg', ['-v', 'error', '-y', '-ss', at.toFixed(2), '-i', report.output, '-frames:v', '1', frame]);
  }
  report.frames = frames;
  finish();
}

function main() {
  const [command, file, ...rest] = process.argv.slice(2);
  const options = {};
  for (let index = 0; index < rest.length; index += 1) {
    if (rest[index] === '--out') options.out = rest[++index];
    else if (rest[index] === '--headed') options.headed = true;
    else if (rest[index] === '--silent') options.silent = true;
    else if (rest[index] === '--keep-work') options.keepWork = true;
    else fail(`Opção desconhecida: ${rest[index]}`);
  }
  if (command === 'check') {
    const script = load(file);
    console.log(JSON.stringify({
      title: script.title,
      setup: script.setup?.length ?? 0,
      steps: script.steps.length,
      narrated: script.steps.filter(step => step.narration).length,
      variables: variables(script).map(name => ({ name, defined: process.env[name] !== undefined })),
    }, null, 2));
  } else if (command === 'record') {
    record(file, options).catch(error => fail(error.message));
  } else {
    fail('Uso:\n  node record.mjs check <roteiro.json>\n'
      + '  node record.mjs record <roteiro.json> --out <video.mp4> [--headed] [--silent] [--keep-work]');
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) main();
