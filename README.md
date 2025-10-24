# 八字命理工具（BaZi）

一个基于 Python 3.11 的命令行原型，用于探索八字命理相关能力的最小实现。项目使用 Poetry 进行依赖管理，并内置代码质量与测试工具，方便持续迭代。

## 环境要求

- Python 3.11
- [Poetry](https://python-poetry.org/) 1.8 及以上版本

## 快速开始

```bash
# 安装依赖
poetry install

# 查看 CLI 版本
poetry run bazi-cli --version

# 运行测试
poetry run pytest
```

## 代码规范

项目已经配置以下工具来确保代码质量：

- **Black**：统一代码格式。
- **Ruff**：静态检查与 import 排序。
- **Mypy（strict）**：静态类型检查。
- **Pytest**：单元测试框架。

在提交代码前，可执行以下命令运行所有检查：

```bash
poetry run ruff check .
poetry run black --check .
poetry run mypy .
poetry run pytest
```

## 许可证

本项目基于 [MIT](LICENSE) 许可证开源。
