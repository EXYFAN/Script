# LiuNian & LiuYue Generators

Utilities for producing LiuNian (annual) and LiuYue (monthly) Heavenly Stem/Earthly Branch pillars within user-defined ranges. Each generated entry keeps track of the DaYun (great luck) cycle it belongs to, making it easy to analyse transitions across multiple cycles.

## Installation

```bash
npm install
```

## Usage

```javascript
const { generateLiuNian, generateLiuYue } = require('./src/pillars');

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

const annualPillars = generateLiuNian(daYunCycles, { fromYear: 2005, toYear: 2014 });
const monthlyPillars = generateLiuYue(daYunCycles, { from: { year: 2009, month: 10 }, to: { year: 2010, month: 3 } });

console.log(annualPillars.map((entry) => `${entry.year} ${entry.pillar.label}`));
console.log(monthlyPillars.map((entry) => `${entry.year}-${entry.month} ${entry.pillar.label}`));
```

## Sample scenario

A runnable scenario is provided in `examples/sample-scenario.js`:

```bash
node examples/sample-scenario.js
```

The script prints the LiuNian pillars from 2005 to 2014 alongside a focused LiuYue slice that spans late 2009 to early 2010, illustrating how the DaYun association flows across cycles.

## Tests

```bash
npm test
```
