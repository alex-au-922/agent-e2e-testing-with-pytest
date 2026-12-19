# 广州站本地运行结果

在项目根目录运行 `mise run test`。下面是 2026 年 12 月 19 日本地运行的输出节选，省略本机路径和依赖信息。

```text
tests/test_booking.py::test_one_confirmation_takes_one_seat PASSED
tests/test_booking.py::test_separate_confirmations_make_separate_bookings PASSED
tests/test_booking.py::test_sold_out_booking_leaves_no_record_or_receipt[0] PASSED
tests/test_concurrency.py::test_two_people_compete_for_last_seat[last-seat] PASSED
tests/test_concurrency.py::test_two_lambdas_submit_the_same_confirmation[two-lambdas] PASSED
tests/test_model.py::test_model_requests_tool_without_writing PASSED
tests/test_recovery.py::test_retry_reserves_one_seat[timeout-before-commit] PASSED
tests/test_recovery.py::test_retry_reserves_one_seat[timeout-after-commit] PASSED
tests/test_recovery.py::test_two_timeouts_stop_without_a_receipt PASSED
tests/test_recovery.py::test_fresh_lambda_recovers_booking_after_commit[two-lambdas] PASSED
tests/test_recovery.py::test_transaction_error_without_item_reasons_is_preserved PASSED
tests/test_stub.py::test_text_only_reply_cannot_complete_booking PASSED
tests/test_tickets.py::test_ticket_admits_one_person_once PASSED
tests/test_tickets.py::test_cancel_returns_one_seat_once PASSED
tests/test_tickets.py::test_check_in_and_cancellation_cannot_both_succeed[two-lambdas] PASSED
tests/test_validation.py::test_blank_confirmation_is_rejected_before_writing PASSED
tests/test_validation.py::test_event_cannot_redirect_the_database PASSED
tests/test_validation.py::test_invalid_stored_booking_id_leaves_capacity_unchanged PASSED
tests/test_validation.py::test_missing_capacity_does_not_mean_sold_out PASSED
tests/test_validation.py::test_failed_seat_return_keeps_the_ticket_valid PASSED

======================== 20 passed in 96.79s (0:01:36) =========================
Combined 23 files
Wrote HTML report to output/htmlcov/index.html
Wrote JSON report to output/coverage.json
Name              Stmts   Miss Branch BrPart    Cover   Missing
TOTAL               152      0     18      0  100.00%
```

[重试测试](../tests/test_recovery.py) 先确认 OpenResty 收到了第一次写入成功的响应，记录当时的票号，再延迟响应。测试会比对首次写入的票号、重试回执和数据库中的唯一报名记录，剩余名额必须为 9。

[纯文字测试](../tests/test_stub.py) 故意使用未接入 Qwen 的 Floci 默认响应。只有 Lambda 返回预期的 `BookingNotCompleted`，并且名单为空、10 个名额都在，这个测试才会通过。

在 `output/htmlcov/index.html` 中打开 `src/booking.py` 第 99 行，点击 `3 ctx`。报告列出的测试分别覆盖写入成功后超时、换一个 Lambda 重交，以及两个 Lambda 同时提交同一份申请。代码执行过的记录和业务结果的断言需要一起看。
