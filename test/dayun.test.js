const assert = require('assert');

const {
  determineDaYunDirection,
  computeQiYun,
  generateDaYunSequence
} = require('../src/dayun');

function approxEqual(actual, expected, epsilon = 1e-6) {
  assert.ok(Math.abs(actual - expected) <= epsilon, `Expected ${actual} to be within ${epsilon} of ${expected}`);
}

function test(name, fn) {
  try {
    fn();
    console.log(`✓ ${name}`);
  } catch (error) {
    console.error(`✗ ${name}`);
    console.error(error);
    process.exit(1);
  }
}

test('determineDaYunDirection handles gender and heavenly stem yin/yang', () => {
  assert.strictEqual(determineDaYunDirection('甲', 'male'), 'forward');
  assert.strictEqual(determineDaYunDirection('乙', 'male'), 'reverse');
  assert.strictEqual(determineDaYunDirection('甲', 'female'), 'reverse');
  assert.strictEqual(determineDaYunDirection('辛', 'female'), 'forward');
});

test('computeQiYun utilises next solar term for forward DaYun', () => {
  const birthDate = new Date(Date.UTC(1990, 0, 10, 12, 0, 0));
  const nextSolarTerm = new Date(Date.UTC(1990, 0, 15, 12, 0, 0));
  const prevSolarTerm = new Date(Date.UTC(1989, 11, 25, 12, 0, 0));

  const result = computeQiYun({
    birthDate,
    gender: 'male',
    yearStem: '甲',
    nextSolarTerm,
    prevSolarTerm
  });

  assert.strictEqual(result.direction, 'forward');
  assert.strictEqual(result.referenceSolarTerm.toISOString(), nextSolarTerm.toISOString());
  approxEqual(result.startAge.totalYears, 5 / 3);
  assert.strictEqual(result.startAge.years, 1);
  assert.strictEqual(result.startAge.months, 8);
  assert.strictEqual(result.startAge.days, 0);
  assert.strictEqual(result.startDate.toISOString(), '1991-09-10T12:00:00.000Z');
});

test('computeQiYun utilises previous solar term for reverse DaYun', () => {
  const birthDate = new Date(Date.UTC(2000, 4, 20, 8, 0, 0));
  const prevSolarTerm = new Date(Date.UTC(2000, 4, 5, 8, 0, 0));
  const nextSolarTerm = new Date(Date.UTC(2000, 4, 25, 8, 0, 0));

  const result = computeQiYun({
    birthDate,
    gender: 'male',
    yearStem: '乙',
    nextSolarTerm,
    prevSolarTerm
  });

  assert.strictEqual(result.direction, 'reverse');
  assert.strictEqual(result.referenceSolarTerm.toISOString(), prevSolarTerm.toISOString());
  approxEqual(result.startAge.totalYears, 5);
  assert.strictEqual(result.startAge.years, 5);
  assert.strictEqual(result.startAge.months, 0);
  assert.strictEqual(result.startDate.toISOString(), '2005-05-20T08:00:00.000Z');
});

test('generateDaYunSequence creates ten contiguous cycles with correct ages and years', () => {
  const birthDate = new Date(Date.UTC(1990, 0, 10, 12, 0, 0));
  const nextSolarTerm = new Date(Date.UTC(1990, 0, 15, 12, 0, 0));
  const prevSolarTerm = new Date(Date.UTC(1989, 11, 25, 12, 0, 0));

  const result = generateDaYunSequence({
    birthDate,
    gender: 'male',
    yearStem: '甲',
    nextSolarTerm,
    prevSolarTerm
  });

  assert.strictEqual(result.sequence.length, 10);

  const firstCycle = result.sequence[0];
  assert.strictEqual(firstCycle.startYear, 1991);
  assert.strictEqual(firstCycle.endYear, 2001);
  approxEqual(firstCycle.startAgeYears, 5 / 3);
  approxEqual(firstCycle.endAgeYears, 35 / 3);
  assert.strictEqual(firstCycle.endDate.toISOString(), '2001-09-10T12:00:00.000Z');

  const secondCycle = result.sequence[1];
  assert.strictEqual(secondCycle.startDate.toISOString(), firstCycle.endDate.toISOString());
  approxEqual(secondCycle.startAgeYears, firstCycle.endAgeYears);
  assert.strictEqual(secondCycle.index, 2);
});

test('birth on solar term boundary produces zero start age', () => {
  const birthDate = new Date(Date.UTC(2020, 5, 1, 0, 0, 0));
  const solarTerm = new Date(Date.UTC(2020, 5, 1, 0, 0, 0));
  const prevSolarTerm = new Date(Date.UTC(2020, 4, 20, 0, 0, 0));

  const result = computeQiYun({
    birthDate,
    gender: 'female',
    yearStem: '乙',
    nextSolarTerm: solarTerm,
    prevSolarTerm
  });

  assert.strictEqual(result.startAge.totalYears, 0);
  assert.strictEqual(result.startAge.years, 0);
  assert.strictEqual(result.startDate.toISOString(), birthDate.toISOString());
});

test('missing required solar term input throws descriptive error', () => {
  const birthDate = new Date(Date.UTC(1995, 3, 12, 0, 0, 0));
  const prevSolarTerm = new Date(Date.UTC(1995, 2, 28, 0, 0, 0));

  assert.throws(() => {
    computeQiYun({
      birthDate,
      gender: 'female',
      yearStem: '辛',
      prevSolarTerm
    });
  }, /nextSolarTerm/);

  assert.throws(() => {
    computeQiYun({
      birthDate,
      gender: 'male',
      yearStem: '乙',
      nextSolarTerm: new Date(Date.UTC(1995, 3, 20, 0, 0, 0))
    });
  }, /prevSolarTerm/);
});

console.log('All DaYun tests passed.');
