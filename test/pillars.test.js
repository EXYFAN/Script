const test = require('node:test');
const assert = require('node:assert/strict');

const { generateLiuNian, generateLiuYue } = require('../src/pillars');

const sampleDaYunCycles = [
  {
    id: 'dy1',
    name: 'First Luck',
    index: 1,
    startYear: 2000,
    length: 10,
    startPillar: '甲子',
    startMonthPillar: '甲子',
  },
  {
    id: 'dy2',
    name: 'Second Luck',
    index: 2,
    startYear: 2010,
    length: 10,
    startPillar: '甲戌',
    startMonthPillar: '甲子',
  },
];

test('generateLiuNian produces chronological annual pillars within range', () => {
  const result = generateLiuNian(sampleDaYunCycles, { fromYear: 2003, toYear: 2012 });

  assert.equal(result[0].year, 2003);
  assert.equal(result[result.length - 1].year, 2012);
  assert.equal(result.length, 10);

  for (let i = 1; i < result.length; i += 1) {
    assert.ok(result[i].year > result[i - 1].year, 'Years must be in ascending order');
  }

  const year2003 = result.find((entry) => entry.year === 2003);
  assert.equal(year2003.pillar.label, '丁卯');
  assert.equal(year2003.daYun.id, 'dy1');

  const year2012 = result.find((entry) => entry.year === 2012);
  assert.equal(year2012.pillar.label, '丙子');
  assert.equal(year2012.daYun.id, 'dy2');
});

test('generateLiuYue produces monthly pillars over a filtered range', () => {
  const range = {
    from: { year: 2009, month: 10 },
    to: { year: 2010, month: 3 },
  };
  const result = generateLiuYue(sampleDaYunCycles, range);

  assert.equal(result.length, 6);
  assert.deepEqual(
    result.map((entry) => [entry.year, entry.month]),
    [
      [2009, 10],
      [2009, 11],
      [2009, 12],
      [2010, 1],
      [2010, 2],
      [2010, 3],
    ],
  );

  assert.equal(result[0].pillar.label, '辛酉');
  assert.equal(result[result.length - 1].pillar.label, '丙寅');

  const months2009 = result.filter((entry) => entry.year === 2009);
  months2009.forEach((entry) => assert.equal(entry.daYun.id, 'dy1'));

  const months2010 = result.filter((entry) => entry.year === 2010);
  months2010.forEach((entry) => assert.equal(entry.daYun.id, 'dy2'));
});

test('generateLiuNian rejects an inverted year range', () => {
  assert.throws(
    () => generateLiuNian(sampleDaYunCycles, { fromYear: 2015, toYear: 2010 }),
    /Invalid year range/,
  );
});

test('generateLiuYue rejects an inverted month range', () => {
  assert.throws(
    () =>
      generateLiuYue(sampleDaYunCycles, {
        from: { year: 2011, month: 5 },
        to: { year: 2010, month: 12 },
      }),
    /"from" cannot be greater than "to"/,
  );
});

test('generateLiuYue requires startMonthPillar information on each DaYun cycle', () => {
  const incompleteCycles = [
    {
      id: 'broken',
      startYear: 2000,
      length: 10,
      startPillar: '甲子',
    },
  ];

  assert.throws(
    () => generateLiuYue(incompleteCycles),
    /startMonthPillar is required to generate LiuYue pillars/,
  );
});
