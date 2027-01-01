import test from 'node:test'
import assert from 'node:assert/strict'
import { ids, issues, isIssue } from '../src/features/issues.ts'

test('each manual API category has guidance', () => {
  assert.deepEqual(ids, [
    'pothole',
    'road_damage',
    'garbage',
    'drainage',
    'streetlight',
    'other',
  ])
  for (const id of ids) assert.ok(isIssue(id) && issues[id].hint.length > 20)
})
test('unrecognized URL parameters cannot index inherited properties', () => {
  for (const value of [undefined, 'constructor', '__proto__', 'bogus'])
    assert.equal(isIssue(value), false)
})
