# DaYun Computation Module

This project implements DaYun (大运) sequencing with gender-based 顺逆 (forward/reverse) determination and solar-term aware 起运 age calculation.

## Running tests

```
npm test
```

The tests cover:

- 顺运/逆运 direction logic driven by the heavenly stem and gender.
- 起运 age calculation from adjacent solar terms, including boundary cases.
- Generation of the full ten-step DaYun timeline with contiguous start and end dates.
