import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { readFileSync, readdirSync, realpathSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, relative, resolve } from 'node:path';

const require = createRequire(import.meta.url);
const { Parser, Language } = createRequire(new URL('../../Understanding/package.json', import.meta.url))('web-tree-sitter');
const { findPythonFunctions, measurePython } = require('../../complexity/dist/index.js');
const grammar = new URL('../../complexity/vendor/tree-sitter-python.wasm', import.meta.url);
const constructs = ['if_statement', 'elif_clause', 'conditional_expression', 'for_statement',
  'while_statement', 'except_clause', 'match_statement', 'case_clause', 'boolean_operator'];

function* pythonFiles(directory) {
  for (const entry of readdirSync(directory, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    const path = join(directory, entry.name);
    if (entry.isDirectory() && !entry.name.startsWith('.') && entry.name !== '__pycache__') {
      yield* pythonFiles(path);
    } else if (entry.isFile() && entry.name.endsWith('.py')) {
      yield path;
    }
  }
}

function readMetadata(launcher, packageFile) {
  const probe = spawnSync(launcher, ['-B', '-c',
    'import json, sys, tomllib; print(json.dumps(tomllib.load(open(sys.argv[1], "rb"))))',
    packageFile], { encoding: 'utf8', timeout: 15000 });
  if (probe.error || probe.status !== 0) throw new Error(probe.error?.message ?? probe.stderr);
  return JSON.parse(probe.stdout);
}

function inspect(parser, path, root) {
  const bytes = readFileSync(path);
  const tree = parser.parse(bytes.toString('utf8').replace(/^\uFEFF/, ''));
  try {
    if (tree.rootNode.hasError) throw new Error('Tree-sitter reported invalid syntax');
    const functions = findPythonFunctions(tree.rootNode);
    const measurements = measurePython(functions);
    return {
      path: relative(root, path).replaceAll('\\', '/'),
      sha256: createHash('sha256').update(bytes).digest('hex'),
      functions: functions.map(({ name, node }, index) => ({
        name, line: node.startPosition.row + 1, measures: measurements[index],
      })),
      constructSites: tree.rootNode.descendantsOfType(constructs).map(node => ({
        kind: node.type, line: node.startPosition.row + 1, column: node.startPosition.column + 1,
      })),
      parserRegistrationSites: tree.rootNode.descendantsOfType('call').flatMap(node => {
        const callee = node.childForFieldName('function');
        const argument = node.childForFieldName('arguments')?.namedChild(0);
        return callee?.childForFieldName('attribute')?.text === 'add_parser' &&
          argument?.type === 'string' ? [{ literal: argument.text, line: node.startPosition.row + 1 }] : [];
      }),
    };
  } finally {
    tree.delete();
  }
}

async function main() {
  const [packageDir, python, output] = process.argv.slice(2);
  if (!packageDir || !python || !output) throw new Error('Usage: node inspect-python.mjs <package> <python> <new-output>');
  const root = realpathSync(packageDir);
  const metadata = readMetadata(python, join(root, 'pyproject.toml'));
  await Parser.init();
  const parser = new Parser();
  parser.setLanguage(await Language.load(readFileSync(grammar)));
  const files = [];
  const unresolved = [];
  try {
    for (const path of pythonFiles(resolve(root, 'src'))) {
      try {
        files.push(inspect(parser, path, root));
      } catch (error) {
        unresolved.push({ path: relative(root, path), error: error.message });
      }
    }
  } finally {
    parser.delete();
  }
  const result = { scope: 'static Python src layout', entryPoints: metadata.project?.scripts ?? {},
    files, unresolved, stages: { structural: 'executed', paths: 'unresolved',
      behavioralAcquisition: 'unresolved', mission: 'unresolved', verification: 'unresolved' } };
  writeFileSync(output, JSON.stringify(result, null, 2) + '\n', { flag: 'wx' });
}

await main();

