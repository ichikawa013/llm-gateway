LUA = """
local key = KEYS[1]
local capacity = tonumber(ARGV[1])
local refill_rate = tonumber(ARGV[2])
local refill_interval = tonumber(ARGV[3])
local now = tonumber(ARGV[4])

-- Get current state or initialize
local bucket = redis.call('HMGET', key, 'tokens', 'last_refill')
local tokens = tonumber(bucket[1])
local last_refill = tonumber(bucket[2])

-- Initialize if this is the first request
if tokens == nil then
    tokens = capacity
    last_refill = now
end

-- Calculate token refill
local time_passed = now - last_refill
local refills = math.floor(time_passed / refill_interval)

if refills > 0 then
    tokens = math.min(capacity, tokens + (refills * refill_rate))
    last_refill = last_refill + (refills * refill_interval)
end

-- Try to consume a token
local allowed = 0
if tokens >= 1 then
    tokens = tokens - 1
    allowed = 1
end

-- Update state
redis.call('HSET', key, 'tokens', tokens, 'last_refill', last_refill)
redis.call('EXPIRE', key, math.ceil(capacity / refill_rate * refill_interval) + 1)

local retry_after = 0
if allowed == 0 then
    retry_after = refill_interval - (now - last_refill)
end
return {allowed, tostring(retry_after)}
"""

import math, time, logging
import redis.asyncio as redis
from src.database import settings

r = redis.from_url(settings.REDIS_URL, decode_responses=True)
script = r.register_script(LUA)
logger = logging.getLogger(__name__)

async def check_rate_limit(key_id: int) -> tuple[bool, int]:
    limit = settings.RATE_LIMIT_PER_MINUTE
    window = f"{60/limit}"

    try:
        allowed, retry = await script(
            keys=[f"ratelimit:{key_id}"],
            args=[limit, 1, window, time.time()]
        )
        
    except redis.RedisError:
        logger.exception("rate limiter failed, failing open")
        return True, 0
    return bool(allowed), max(1, math.ceil(float(retry)))