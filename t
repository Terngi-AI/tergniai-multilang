[1mdiff --git a/services/azure_translator.py b/services/azure_translator.py[m
[1mindex 80e5c46..c41eb4c 100644[m
[1m--- a/services/azure_translator.py[m
[1m+++ b/services/azure_translator.py[m
[36m@@ -14,6 +14,7 @@[m [mimport metrics[m
 from services import deadline, usage[m
 from services import glossary as glossary_service[m
 from services.glossary import Glossary[m
[32m+[m[32mfrom services.http import get_http_client[m
 from services.keypool import key_pool, mask[m
 from services.retry import RETRY_STATUS_CODES[m
 from services.retry import error_summary as _error_summary[m
[36m@@ -69,61 +70,61 @@[m [masync def _call_azure(path: str, params: Dict[str, str], texts: List[str]) -> An[m
     body = [{"text": text} for text in texts][m
 [m
     # Make the request to Azure Translator without blocking the event loop[m
[31m-    async with httpx.AsyncClient(timeout=config.REQUEST_TIMEOUT) as client:[m
[31m-        attempt = 0[m
[31m-        while True:[m
[31m-            deadline.consume_attempt()[m
[31m-            key = keys[0][m
[31m-            response: Optional[httpx.Response] = None[m
[31m-            try:[m
[31m-                response = await client.post([m
[31m-                    url,[m
[31m-                    params={"api-version": "3.0", **params},[m
[31m-                    headers=_headers(key),[m
[31m-                    json=body,[m
[31m-                    timeout=deadline.timeout(config.REQUEST_TIMEOUT),[m
[31m-                )[m
[31m-            except httpx.HTTPError as e:[m
[31m-                retryable = isinstance(e, httpx.TransportError)[m
[31m-                delay = _retry_delay(attempt, None) if retryable else None[m
[31m-                if delay is None or attempt >= config.UPSTREAM_MAX_RETRIES:[m
[31m-                    logger.exception("Error connecting to Azure Translator")[m
[31m-                    raise HTTPException([m
[31m-                        status_code=502, detail="Error connecting to translation service"[m
[31m-                    ) from e[m
[31m-                reason = type(e).__name__[m
[31m-            else:[m
[31m-                status = response.status_code[m
[31m-                if status in (401, 403):[m
[31m-                    logger.warning("Azure key %s was rejected; skipping it for a while", mask(key))[m
[31m-                    key_pool.cool_down(key, config.INVALID_KEY_COOLDOWN_SECONDS)[m
[31m-                    keys.pop(0)[m
[31m-                    if keys:[m
[31m-                        continue[m
[31m-                    break[m
[31m-                if status == 429 and len(keys) > 1:[m
[31m-                    logger.warning("Azure key %s is rate-limited; trying the next key", mask(key))[m
[31m-                    key_pool.cool_down(key, _cooldown(response))[m
[31m-                    keys.pop(0)[m
[31m-                    continue[m
[31m-                if status not in RETRY_STATUS_CODES:[m
[31m-                    break[m
[31m-                delay = _retry_delay(attempt, response)[m
[31m-                if delay is None or attempt >= config.UPSTREAM_MAX_RETRIES:[m
[31m-                    if status == 429:[m
[31m-                        key_pool.cool_down(key, _cooldown(response))[m
[31m-                    break[m
[31m-                reason = str(status)[m
[31m-[m
[31m-            attempt += 1[m
[31m-            logger.warning([m
[31m-                "Azure Translator %s, retrying in %.2fs (retry %d/%d)",[m
[31m-                reason,[m
[31m-                delay,[m
[31m-                attempt,[m
[31m-                config.UPSTREAM_MAX_RETRIES,[m
[32m+[m[32m    client = await get_http_client()[m
[32m+[m[32m    attempt = 0[m
[32m+[m[32m    while True:[m
[32m+[m[32m        deadline.consume_attempt()[m
[32m+[m[32m        key = keys[0][m
[32m+[m[32m        response: Optional[httpx.Response] = None[m
[32m+[m[32m        try:[m
[32m+[m[32m            response = await client.post([m
[32m+[m[32m                url,[m
[32m+[m[32m                params={"api-version": "3.0", **params},[m
[32m+[m[32m                headers=_headers(key),[m
[32m+[m[32m                json=body,[m
[32m+[m[32m                timeout=deadline.timeout(config.REQUEST_TIMEOUT),[m
             )[m
[31m-            await deadline.sleep(delay)[m
[32m+[m[32m        except httpx.HTTPError as e:[m
[32m+[m[32m            retryable = isinstance(e, httpx.TransportError)[m
[32m+[m[32m            delay = _retry_delay(attempt, None) if retryable else None[m
[32m+[m[32m            if delay is None or attempt >= config.UPSTREAM_MAX_RETRIES:[m
[32m+[m[32m                logger.exception("Error connecting to Azure Translator")[m
[32m+[m[32m                raise HTTPException([m
[32m+[m[32m                    status_code=502, detail="Error connecting to translation service"[m
[32m+[m[32m                ) from e[m
[32m+[m[32m            reason = type(e).__name__[m
[32m+[m[32m        else:[m
[32m+[m[32m            status = response.status_code[m
[32m+[m[32m            if status in (401, 403):[m
[32m+[m[32m                logger.warning("Azure key %s was rejected; skipping it for a while", mask(key))[m
[32m+[m[32m                key_pool.cool_down(key, config.INVALID_KEY_COOLDOWN_SECONDS)[m
[32m+[m[32m                keys.pop(0)[m
[32m+[m[32m                if keys:[m
[32m+[m[32m                    continue[m
[32m+[m[32m                break[m
[32m+[m[32m            if status == 429 and len(keys) > 1:[m
[32m+[m[32m                logger.warning("Azure key %s is rate-limited; trying the next key", mask(key))[m
[32m+[m[32m                key_pool.cool_down(key, _cooldown(response))[m
[32m+[m[32m                keys.pop(0)[m
[32m+[m[32m                continue[m
[32m+[m[32m            if status not in RETRY_STATUS_CODES:[m
[32m+[m[32m                break[m
[32m+[m[32m            delay = _retry_delay(attempt, response)[m
[32m+[m[32m            if delay is None or attempt >= config.UPSTREAM_MAX_RETRIES:[m
[32m+[m[32m                if status == 429:[m
[32m+[m[32m                    key_pool.cool_down(key, _cooldown(response))[m
[32m+[m[32m                break[m
[32m+[m[32m            reason = str(status)[m
[32m+[m
[32m+[m[32m        attempt += 1[m
[32m+[m[32m        logger.warning([m
[32m+[m[32m            "Azure Translator %s, retrying in %.2fs (retry %d/%d)",[m
[32m+[m[32m            reason,[m
[32m+[m[32m            delay,[m
[32m+[m[32m            attempt,[m
[32m+[m[32m            config.UPSTREAM_MAX_RETRIES,[m
[32m+[m[32m        )[m
[32m+[m[32m        await deadline.sleep(delay)[m
 [m
     # Upstream errors are logged but not leaked to the client; the provider's error[m
     # *message* can quote the user's text, so above DEBUG we log only the status,[m
