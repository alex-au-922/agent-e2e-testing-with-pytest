# 我平时唔係写 Python，今日学嗰套用唔用得着？

[PowerPoint 第 44–45 页](agent-e2e-guangzhou.pptx) · [Python 报名系统嘅预演](demo-output.md#gap) · [返去项目首页](../README.md)

小林报一次名，再交同一份表，应该攞返原本个编号。**后端用咩语言写，呢条要求都一样。** 如果报名同查名单嘅接口、资料格式照旧，pytest 可以照旧交表、查名单、对编号。打包、启动服务、拎返覆盖率档案嗰部分就要跟住改。

有时会问「Rust 编译完得返个执行档，仲睇唔睇到行过边几行？」睇到。编译嗰阵开记录，之后直接跑个执行档就得。用同一个档案试两次，唔使再编译，亦唔使跑 `cargo test`。

台上个报名系统用 Python 3.14。下面两个独立小程序只示范点拣编号同收记录，冇开模型、Lambda 或数据库，唔影响原本嘅 demo。第一个参数代表名单上嘅原编号，第二个係今次准备派嘅新编号。

## Rust 实试　同一个执行档，8 行变 10 行

喺独立嘅空目录用 `cargo new --bin booking`，入去 `cd booking`，将 `src/main.rs` 换成下面 10 行。呢个程序只会拣个编号印出来。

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

用 [rustc 嘅覆盖率选项](https://doc.rust-lang.org/rustc/instrument-coverage.html) 编译。下面用 macOS / Linux shell，预先准备同 rustc 用嘅 LLVM 版本相配嘅 `llvm-profdata` 同 `llvm-cov`。用 rustup 可以装 `rustup component add llvm-tools-preview`，再将工具加到今次 shell 嘅 PATH。

```sh
host=$(rustc -vV | sed -n 's/^host: //p')
export PATH="$(rustc --print sysroot)/lib/rustlib/$host/bin:$PATH"
RUSTFLAGS="-C instrument-coverage" cargo build --release
```

编译完仲未有任何一次报名嘅记录。先试第一次报名，名单上未有编号，所以印出 `3aea0ef1`。

```sh
LLVM_PROFILE_FILE=first.profraw ./target/release/booking "" 3aea0ef1
llvm-profdata merge -sparse first.profraw -o first.profdata
llvm-cov report ./target/release/booking -instr-profile=first.profdata
llvm-cov show ./target/release/booking -instr-profile=first.profdata
```

`show` 入面，第 8 行 `println!("{original_id}");` 左边嗰个执行次数係 0。模拟同一份表再交，喺第一个参数传返头先个编号 `3aea0ef1`。今次准备派嘅新编号係 `52a37719`，程序都应该印返 `3aea0ef1`。

```sh
LLVM_PROFILE_FILE=retry.profraw ./target/release/booking 3aea0ef1 52a37719
llvm-profdata merge -sparse first.profraw retry.profraw -o both.profdata
llvm-cov report ./target/release/booking -instr-profile=both.profdata
llvm-cov show ./target/release/booking -instr-profile=both.profdata
```

| 实跑记录 | 行过几多行 | 第 8 行执行次数 |
| --- | --- | --- |
| 只试首次报名 | 8 / 10，80% | 0 |
| 加埋重交同一份表 | 10 / 10，100% | 1 |

预演用 rustc 1.90.0 同 LLVM 20.1.8。睇 `Lines` 嗰栏。唔指定 `LLVM_PROFILE_FILE`，正常退出都可以喺可写目录产生默认嘅 `.profraw`。上面帮两个档案改名，方便逐个对。多进程时可以喺档名加 `%p` 分开存放。

## Go 实试　同一条规则，编译时加 -cover

喺另一个空目录将下面嘅程序存成 `main.go`。用 [Go 嘅整合测试覆盖率工具](https://go.dev/doc/build-cover) 编译一次，再将两次嘅记录分别放入两个新目录。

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

预演用 Go 1.27.3。净係试第一次报名，语句覆盖率 75%。加埋已登记嘅情况，语句覆盖率 100%。Go 呢度计语句，Rust 上面计行，台上 Python 计语句同分支结果，唔好拎三个百分比排高低。

## 如果个服务仲跑紧呢？

测试收到回复嗰阵，Lambda 个容器可以仲开紧。要分得出边个测试行过边段，就要为测试分开记录，喺删容器之前保存同攞返档案。等服务正常退出先收记录，就要写去容器删咗都仲读得到嘅地方。

| 后端 | 正常结束时点样出记录 | 仲跑紧嗰阵点攞 |
| --- | --- | --- |
| Go | 编译用 `go build -cover`，运行时指定 `GOCOVERDIR` | 用 `-covermode=atomic` 构建，配合 [runtime/coverage](https://pkg.go.dev/runtime/coverage) 写出 metadata 同 counters |
| JavaScript（Node.js） | 启动时将 [NODE_V8_COVERAGE](https://nodejs.org/api/cli.html#node_v8_coveragedir) 设为输出目录，V8 写 JSON | 用 [v8.takeCoverage()](https://nodejs.org/api/v8.html#v8takecoverage) 即时写档 |
| Java | JVM 启动时加载 [JaCoCo agent](https://www.jacoco.org/jacoco/trunk/doc/agent.html)，默认写 `jacoco.exec` | 用 [IAgent.dump(false)](https://www.jacoco.org/jacoco/trunk/doc/api/org/jacoco/agent/rt/IAgent.html) 输出当时嘅记录 |
| Rust | 编译加 `-C instrument-coverage`，正常退出写 `.profraw` | 如果要中途写档，测试构建可以另外接 [LLVM profiling runtime](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html) 嘅 `__llvm_profile_write_file`，要核对链接同平台支援 |

我另外用四个细程序试过喺退出之前攞记录。同一个 pytest 测试分别试首次报名同重交，4 种语言共 8 个情况全部通过。呢个实验只验证收到嘅编号同对应记录读唔读到。上面普通 Rust 执行档正常退出写记录，唔需要喺代码加任何收集指令。

第 20–24 页 Python 用嘅 `SIGUSR1` 同测试名，係今次 coverage.py 同 pytest 嘅配合。换咗后端，唔好假设发同一个信号就会出报告，亦唔好假设原始档案自动带埋 pytest 测试名。
