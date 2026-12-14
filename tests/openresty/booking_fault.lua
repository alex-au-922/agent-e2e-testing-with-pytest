local mode = require("fault_mode")
local injected = false

return function()
    local target = ngx.req.get_headers()["X-Amz-Target"]
    if injected or target ~= "DynamoDB_20120810.TransactWriteItems" then
        return
    end
    injected = mode ~= "timeout-twice"

    if mode == "timeout-after-commit" then
        ngx.req.read_body()
        local response = ngx.location.capture("/floci-write", { method = ngx.HTTP_POST })
        if response.status ~= ngx.HTTP_OK then
            ngx.log(ngx.ERR, "Floci write returned HTTP ", response.status)
            return ngx.exit(ngx.HTTP_BAD_GATEWAY)
        end
        -- Record the test receipt only after Floci acknowledges the transaction.
        local request = require("cjson").decode(ngx.req.get_body_data())
        local receipt = request.TransactItems[1].Put.Item.booking_id.S
        ngx.log(ngx.NOTICE, "timeout-after-commit: saved ", receipt)
    else
        ngx.log(ngx.NOTICE, mode, ": first write held at OpenResty")
    end

    -- Keep the response pending past the SDK's two-second read timeout.
    ngx.sleep(4)
    return ngx.exit(ngx.HTTP_GATEWAY_TIMEOUT)
end
