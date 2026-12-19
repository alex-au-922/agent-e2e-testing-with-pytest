# 本地演示

启动 Docker，进入已安装依赖的项目根目录。第一次运行会下载镜像和模型，建议提前完成。现场只运行一次。

```sh
mise run test
```

- 第 18 页查看 [floci.py](tests/fixtures/floci.py) 和 [lambdas.py](tests/fixtures/lambdas.py) 中的地址配置。
- 第 28 页启动全套测试。等待时对照 [lambdas.py](tests/fixtures/lambdas.py) 和 [pyproject.toml](pyproject.toml) 里的 `COVERAGE_CONTEXT`。
- 第 37 页在本轮结果中找到 `test_retry_reserves_one_seat[timeout-after-commit]`。测试验证同一份申请只占一个名额，回执与首次登记票号相同。
- 第 38 页查看本轮汇总和 `output/htmlcov/index.html`。如果现场还在运行，可展示[已验证的本机记录](presentation/demo-output.md)，并说明这是之前的结果。

第 34、36、41 页中的错误示例用于解释断言会发现什么。正常运行不改写源码，也不会切换到故意出错的版本。
