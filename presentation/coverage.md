# 后端不用 Python，怎么收集覆盖率？

[PowerPoint 第 46–47 页](agent-e2e-guangzhou.pptx) · [报名服务的测试结果](demo-output.md) · [项目首页](../README.md)

接口和数据格式不变，pytest 就可以继续提交申请、查询名单、比对票号。需要调整的是后端的启动方式和覆盖率收集工具。

以下是两个独立示例，只演示如何根据原票号决定返回值。它们不启动模型、Lambda 或数据库，也不属于报名服务的测试套件。第一个参数是已登记的票号，第二个是新生成的候选票号。

## Rust 在编译时插桩

在空目录中执行 `cargo new --bin booking`，进入 `booking` 目录，将 `src/main.rs` 替换为以下内容。

```rust
fn main() {
    let args: Vec<_> = std::env::args().collect();
    let original_id = &args[1];
    let new_id = &args[2];
    if original_id.is_empty() {
        println!("{new_id}");
    } else {
        println!("{original_id}");
    }
}
```

使用 [rustc 的覆盖率选项](https://doc.rust-lang.org/rustc/instrument-coverage.html) 编译。请先用 `rustup component add llvm-tools-preview` 安装与编译器匹配的 LLVM 工具。以下命令适用于 macOS 和 Linux。

```sh
host=$(rustc -vV | sed -n 's/^host: //p')
export PATH="$(rustc --print sysroot)/lib/rustlib/$host/bin:$PATH"
RUSTFLAGS="-C instrument-coverage" cargo build --release
```

首次报名时没有原票号，程序输出新票号 `3aea0ef1`。

```sh
LLVM_PROFILE_FILE=first.profraw ./target/release/booking "" 3aea0ef1
llvm-profdata merge -sparse first.profraw -o first.profdata
llvm-cov report ./target/release/booking -instr-profile=first.profdata
llvm-cov show ./target/release/booking -instr-profile=first.profdata
```

在报告中找到第 8 行。首次请求不会执行返回原票号的语句。重交同一份申请时，把刚才登记的票号作为第一个参数。即使候选票号变了，也应该输出原票号 `3aea0ef1`。

```sh
LLVM_PROFILE_FILE=retry.profraw ./target/release/booking 3aea0ef1 52a37719
llvm-profdata merge -sparse first.profraw retry.profraw -o both.profdata
llvm-cov report ./target/release/booking -instr-profile=both.profdata
llvm-cov show ./target/release/booking -instr-profile=both.profdata
```

编译一次即可多次运行。程序正常退出时会写出记录。这里用不同的文件名区分两次运行，第 8 行在合并后的报告中应该显示执行过一次。

## Go 在构建时加上 -cover

将下列程序保存到另一个空目录的 `main.go` 中。参考 [Go 集成测试覆盖率](https://go.dev/doc/build-cover)，构建一次，把两次运行记录写入不同目录。

```go
package main

import (
    "fmt"
    "os"
)

func main() {
    originalID, newID := os.Args[1], os.Args[2]
    if originalID == "" {
        fmt.Println(newID)
    } else {
        fmt.Println(originalID)
    }
}
```

```sh
go build -cover -o booking main.go
mkdir first retry
GOCOVERDIR="$PWD/first" ./booking "" 3aea0ef1
go tool covdata percent -i=first
GOCOVERDIR="$PWD/retry" ./booking 3aea0ef1 52a37719
go tool covdata percent -i=first,retry
```

上面用 Go 统计语句，用 Rust 查看行执行次数。本次演示的 Python 报告统计语句和分支结果。这些指标的统计口径不同。

## 常驻服务什么时候写出记录？

收到请求的响应时，容器可能还在运行。要在删除容器前获取记录，可以让进程主动写出文件，也可以把文件写入保留的挂载目录。

| 后端 | 正常退出 | 运行时收集 |
| --- | --- | --- |
| Go | 使用 `go build -cover`，运行时指定 `GOCOVERDIR` | 采用 `-covermode=atomic`，通过 [runtime/coverage](https://pkg.go.dev/runtime/coverage) 写出元数据与计数器 |
| JavaScript（Node.js） | 用 [NODE_V8_COVERAGE](https://nodejs.org/api/cli.html#node_v8_coveragedir) 指定目录，V8 写出 JSON | 使用 [v8.takeCoverage()](https://nodejs.org/api/v8.html#v8takecoverage) |
| Java | JVM 启动时加载 [JaCoCo agent](https://www.jacoco.org/jacoco/trunk/doc/agent.html)，默认写入 `jacoco.exec` | 使用 [IAgent.dump(false)](https://www.jacoco.org/jacoco/trunk/doc/api/org/jacoco/agent/rt/IAgent.html) |
| Rust | 编译时加 `-C instrument-coverage`，正常退出写出 `.profraw` | 测试构建可对接 [LLVM profiling runtime](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html) 的 `__llvm_profile_write_file`，先确认平台和链接方式 |

本次 Python 演示通过 coverage.py 配置 `SIGUSR1` 和测试上下文。其他运行时如何触发保存、怎样关联 pytest 测试名，需要分别配置。
