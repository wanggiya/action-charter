import * as turf from '@turf/turf';
import { readFileSync } from 'node:fs';

const catalog = JSON.parse(readFileSync(new URL('./turf-exports.json', import.meta.url)));
const installed = JSON.parse(readFileSync(new URL('../node_modules/@turf/turf/package.json', import.meta.url)));
if (installed.version !== catalog.version) throw new Error('Turf dependency version mismatch.');
const request = JSON.parse(readFileSync(0, 'utf8'));
const mode = Object.hasOwn(catalog.exports, request.operation) && catalog.exports[request.operation];
if (!['operation', 'seeded', 'adapted'].includes(mode) || typeof turf[request.operation] !== 'function') {
  throw new Error('Unknown or internal Turf operation.');
}
if (mode === 'seeded') {
  if (!Number.isInteger(request.seed) || request.seed < 0 || request.seed > 4294967295) {
    throw new Error('Supply a uint32 seed for a random operation.');
  }
  let state = request.seed >>> 0;
  Math.random = () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 4294967296;
  };
}

function runDataAdapter(name, parameters) {
  const [input, option, extra] = parameters;
  if (name === 'geojsonRbush') {
    if (parameters.length !== 2) throw new Error('Supply a feature collection and a bounding box.');
    return turf.geojsonRbush().load(input).search(option);
  }
  if (name.endsWith('Each') || name.endsWith('Reduce')) {
    const reduce = name.endsWith('Reduce');
    const cluster = name.startsWith('cluster');
    const prefix = cluster ? [input, option] : [input];
    const mode = cluster ? extra : option;
    const excludeClosingCoordinate = name.startsWith('coord') && (reduce ? extra : option);
    if (reduce) {
      if (mode !== 'count') throw new Error('Specify the count reducer.');
      return turf[name](...prefix, count => count + 1, 0, ...(excludeClosingCoordinate ? [true] : []));
    }
    const entries = [];
    turf[name](...prefix, (...values) => {
      if (entries.length === 2048) throw new Error('Iteration result exceeds 2048 entries.');
      entries.push(values);
    }, ...(excludeClosingCoordinate ? [true] : []));
    return entries;
  }
  turf[name](...parameters);
  return {valid: true};
}

const computed = mode === 'adapted'
  ? runDataAdapter(request.operation, request.parameters)
  : turf[request.operation](...request.parameters);
const result = request.operation === 'removeBbox' ? request.parameters[0] : computed;
if (result === undefined) {
  process.stdout.write('{"result":null,"empty":true}');
} else {
  const payload = JSON.stringify({result, empty: result === null}, (_key, value) => {
    if (typeof value === 'number' && !Number.isFinite(value)) {
      throw new Error('Non-finite measurement.');
    }
    return value;
  });
  if (Buffer.byteLength(payload) > 120_000) throw new Error('Result exceeds the Turf output limit.');
  process.stdout.write(payload);
}
