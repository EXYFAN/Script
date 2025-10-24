'use strict';

const { generateLiuNian, generateLiuYue } = require('../src/pillars');

const daYunCycles = [
  {
    id: 'dy1',
    name: 'First Luck',
    startYear: 2000,
    length: 10,
    startPillar: '甲子',
    startMonthPillar: '甲子',
  },
  {
    id: 'dy2',
    name: 'Second Luck',
    startYear: 2010,
    length: 10,
    startPillar: '甲戌',
    startMonthPillar: '甲子',
  },
];

const annualRange = { fromYear: 2005, toYear: 2014 };
const monthlyRange = { from: { year: 2009, month: 10 }, to: { year: 2010, month: 3 } };

const annualPillars = generateLiuNian(daYunCycles, annualRange);
const monthlyPillars = generateLiuYue(daYunCycles, monthlyRange);

console.log('Annual pillars (2005-2014):');
annualPillars.forEach((entry) => {
  console.log(`${entry.year} ${entry.pillar.label} — ${entry.daYun.name}`);
});

console.log('\nMonthly pillars spanning late 2009 to early 2010:');
monthlyPillars.forEach((entry) => {
  const monthLabel = String(entry.month).padStart(2, '0');
  console.log(`${entry.year}-${monthLabel} ${entry.pillar.label} — ${entry.daYun.name}`);
});
