'use strict';

const HEAVENLY_STEMS = Object.freeze(['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']);
const EARTHLY_BRANCHES = Object.freeze(['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']);

const PILLAR_CYCLE = buildPillarCycle();
const PILLAR_BY_LABEL = new Map(PILLAR_CYCLE.map((pillar) => [pillar.label, pillar]));
const PILLAR_INDEX_BY_LABEL = new Map(PILLAR_CYCLE.map((pillar, index) => [pillar.label, index]));

function buildPillarCycle() {
  const cycle = [];
  const stemsLength = HEAVENLY_STEMS.length;
  const branchesLength = EARTHLY_BRANCHES.length;

  for (let i = 0; i < 60; i += 1) {
    const stem = HEAVENLY_STEMS[i % stemsLength];
    const branch = EARTHLY_BRANCHES[i % branchesLength];
    const label = `${stem}${branch}`;
    cycle.push({ stem, branch, label });
  }

  return cycle;
}

function toPillarLabel(pillar) {
  if (pillar === undefined || pillar === null) {
    throw new Error('Pillar input must be provided.');
  }

  if (typeof pillar === 'string') {
    const trimmed = pillar.trim();
    if (!PILLAR_BY_LABEL.has(trimmed)) {
      throw new Error(`Unknown pillar label: ${pillar}`);
    }
    return trimmed;
  }

  if (typeof pillar === 'object') {
    if (pillar.label && PILLAR_BY_LABEL.has(pillar.label.trim())) {
      return pillar.label.trim();
    }

    if (pillar.stem && pillar.branch) {
      const composed = `${pillar.stem}${pillar.branch}`;
      if (!PILLAR_BY_LABEL.has(composed)) {
        throw new Error(`Unknown pillar combination: ${pillar.stem}${pillar.branch}`);
      }
      return composed;
    }
  }

  throw new Error('Invalid pillar input. Expected a label or an object with stem and branch.');
}

function clonePillarByLabel(label) {
  const record = PILLAR_BY_LABEL.get(label);
  if (!record) {
    throw new Error(`Unknown pillar label: ${label}`);
  }
  return { stem: record.stem, branch: record.branch, label: record.label };
}

function pillarIndex(label) {
  const index = PILLAR_INDEX_BY_LABEL.get(label);
  if (index === undefined) {
    throw new Error(`Unknown pillar label: ${label}`);
  }
  return index;
}

function shiftPillar(pillar, offset) {
  const label = toPillarLabel(pillar);
  const baseIndex = pillarIndex(label);
  const length = PILLAR_CYCLE.length;
  const shiftedIndex = ((baseIndex + offset) % length + length) % length;
  const target = PILLAR_CYCLE[shiftedIndex];
  return { stem: target.stem, branch: target.branch, label: target.label };
}

function ensureInteger(value, name) {
  if (!Number.isInteger(value)) {
    throw new Error(`${name} must be an integer.`);
  }
}

function ensurePositiveInteger(value, name) {
  ensureInteger(value, name);
  if (value <= 0) {
    throw new Error(`${name} must be greater than zero.`);
  }
}

function resolveCycleYears(cycle) {
  if (Number.isInteger(cycle.length) && cycle.length > 0) {
    return cycle.length;
  }

  if (Number.isInteger(cycle.years) && cycle.years > 0) {
    return cycle.years;
  }

  if (Number.isInteger(cycle.endYear)) {
    const span = cycle.endYear - cycle.startYear + 1;
    if (span <= 0) {
      throw new Error('DaYun cycle endYear must be after startYear.');
    }
    return span;
  }

  throw new Error('DaYun cycle must specify a positive length, years, or endYear.');
}

function ensureChronologicalRange(from, to, unit) {
  if (from !== undefined && to !== undefined && from > to) {
    throw new Error(`Invalid ${unit} range: "from" cannot be greater than "to".`);
  }
}

function compareYearMonth(a, b) {
  if (a.year !== b.year) {
    return a.year - b.year;
  }
  return a.month - b.month;
}

function validateYearMonthPoint(point, name) {
  if (!point || typeof point !== 'object') {
    throw new Error(`${name} must be an object with year and month.`);
  }
  ensureInteger(point.year, `${name}.year`);
  ensureInteger(point.month, `${name}.month`);
  if (point.month < 1 || point.month > 12) {
    throw new Error(`${name}.month must be between 1 and 12.`);
  }
}

function isBeforeYearMonth(a, b) {
  return compareYearMonth(a, b) < 0;
}

function isAfterYearMonth(a, b) {
  return compareYearMonth(a, b) > 0;
}

function buildDaYunMeta(cycle, index, years) {
  const daYunId = cycle.id || cycle.identifier || `dayun-${index + 1}`;
  const name = cycle.name || cycle.label || `DaYun ${index + 1}`;
  const cycleIndex = cycle.index || index + 1;

  return {
    id: daYunId,
    name,
    index: cycleIndex,
    startYear: cycle.startYear,
    endYear: cycle.startYear + years - 1,
  };
}

function generateLiuNian(cycles, options = {}) {
  if (!Array.isArray(cycles) || cycles.length === 0) {
    throw new Error('At least one DaYun cycle is required to generate LiuNian pillars.');
  }

  const sortedCycles = [...cycles].sort((a, b) => a.startYear - b.startYear);
  const { fromYear, toYear } = options;

  if (fromYear !== undefined) {
    ensureInteger(fromYear, 'fromYear');
  }
  if (toYear !== undefined) {
    ensureInteger(toYear, 'toYear');
  }

  ensureChronologicalRange(fromYear, toYear, 'year');

  const results = [];

  sortedCycles.forEach((cycle, index) => {
    if (cycle.startYear === undefined) {
      throw new Error('DaYun cycle startYear is required.');
    }
    ensureInteger(cycle.startYear, 'DaYun cycle startYear');

    if (!cycle.startPillar) {
      throw new Error('DaYun cycle startPillar is required to generate LiuNian pillars.');
    }

    const years = resolveCycleYears(cycle);
    ensurePositiveInteger(years, 'DaYun cycle length');

    const startPillarLabel = toPillarLabel(cycle.startPillar);
    const daYunBaseMeta = buildDaYunMeta(cycle, index, years);

    for (let offset = 0; offset < years; offset += 1) {
      const year = cycle.startYear + offset;

      if (fromYear !== undefined && year < fromYear) {
        continue;
      }
      if (toYear !== undefined && year > toYear) {
        break;
      }

      const pillar = shiftPillar(startPillarLabel, offset);
      results.push({
        year,
        pillar,
        daYun: { ...daYunBaseMeta },
      });
    }
  });

  results.sort((a, b) => a.year - b.year);
  return results;
}

function generateLiuYue(cycles, options = {}) {
  if (!Array.isArray(cycles) || cycles.length === 0) {
    throw new Error('At least one DaYun cycle is required to generate LiuYue pillars.');
  }

  const sortedCycles = [...cycles].sort((a, b) => a.startYear - b.startYear);
  const { from, to } = options;

  if (from !== undefined) {
    validateYearMonthPoint(from, 'from');
  }
  if (to !== undefined) {
    validateYearMonthPoint(to, 'to');
  }

  if (from && to && compareYearMonth(from, to) > 0) {
    throw new Error('Invalid month range: "from" cannot be greater than "to".');
  }

  const results = [];

  sortedCycles.forEach((cycle, index) => {
    if (cycle.startYear === undefined) {
      throw new Error('DaYun cycle startYear is required.');
    }
    ensureInteger(cycle.startYear, 'DaYun cycle startYear');

    const years = resolveCycleYears(cycle);
    ensurePositiveInteger(years, 'DaYun cycle length');

    const monthSeed = cycle.startMonthPillar || cycle.startMonthlyPillar;
    if (!monthSeed) {
      throw new Error('DaYun cycle startMonthPillar is required to generate LiuYue pillars.');
    }

    const startMonthLabel = toPillarLabel(monthSeed);
    const daYunBaseMeta = buildDaYunMeta(cycle, index, years);

    const totalMonths = years * 12;

    for (let offset = 0; offset < totalMonths; offset += 1) {
      const absoluteYearOffset = Math.floor(offset / 12);
      const year = cycle.startYear + absoluteYearOffset;
      const month = (offset % 12) + 1;
      const point = { year, month };

      if (from && isBeforeYearMonth(point, from)) {
        continue;
      }
      if (to && isAfterYearMonth(point, to)) {
        break;
      }

      const pillar = shiftPillar(startMonthLabel, offset);
      results.push({
        year,
        month,
        pillar,
        daYun: { ...daYunBaseMeta },
      });
    }
  });

  results.sort((a, b) => {
    if (a.year !== b.year) {
      return a.year - b.year;
    }
    return a.month - b.month;
  });

  return results;
}

module.exports = {
  HEAVENLY_STEMS,
  EARTHLY_BRANCHES,
  generateLiuNian,
  generateLiuYue,
  shiftPillar,
};
