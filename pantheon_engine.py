"""
PANTHEON v2 — Core Engine
Navigator + Parallel Dispatch + Zeus Synthesis
"""

import asyncio
import aiohttp
import json
import time
from typing import Optional

VLLM_BASE_URL = "http://localhost:8000/v1"
DEFAULT_MODEL  = "Qwen/Qwen2.5-7B-Instruct-AWQ"


# ─────────────────────────────────────────────────────
# LOW-LEVEL vLLM CLIENT
# ─────────────────────────────────────────────────────

class VLLMClient:
    def __init__(self, base_url: str = VLLM_BASE_URL, model: str = DEFAULT_MODEL):
        self.base_url = base_url
        self.model    = model
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, *args):
        if self.session:
            await self.session.close()

    async def chat(
        self,
        system_prompt: str,
        user_message:  str,
        agent_name:    str,
        temperature:   float = 0.3,
        max_tokens:    int   = 1200,
    ) -> dict:
        start = time.time()
        payload = {
            "model":    self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_message},
            ],
            "temperature":     temperature,
            "max_tokens":      max_tokens,
            "response_format": {"type": "json_object"},
        }

        try:
            async with self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=120),
            ) as resp:
                result  = await resp.json()
                elapsed = time.time() - start
                raw     = result["choices"][0]["message"]["content"]

                # Strip markdown fences if model adds them
                raw = raw.strip()
                if raw.startswith("```"):
                    raw = raw.split("```")[1]
                    if raw.startswith("json"):
                        raw = raw[4:]
                parsed = json.loads(raw.strip())

                return {
                    "agent":      agent_name,
                    "success":    True,
                    "data":       parsed,
                    "latency_ms": round(elapsed * 1000),
                    "tokens":     result.get("usage", {}).get("total_tokens", 0),
                }
        except Exception as e:
            return {
                "agent":      agent_name,
                "success":    False,
                "error":      str(e),
                "latency_ms": round((time.time() - start) * 1000),
                "tokens":     0,
            }


# ─────────────────────────────────────────────────────
# STEP 1 — NAVIGATOR: detects domain from query
# ─────────────────────────────────────────────────────

async def run_navigator(query: str, navigator_prompt: str) -> dict:
    """
    Lightweight fast call — detects which domain the query belongs to.
    Runs BEFORE the 5 parallel agents.
    """
    print("🧭 NAVIGATOR: Analyzing query domain...")

    async with VLLMClient() as client:
        result = await client.chat(
            system_prompt=navigator_prompt,
            user_message=f"Classify this query:\n\n{query}",
            agent_name="NAVIGATOR",
            temperature=0.1,
            max_tokens=300,
        )

    if result["success"]:
        domain    = result["data"].get("domain", "ENTERPRISE")
        confidence= result["data"].get("confidence", 0)
        reasoning = result["data"].get("reasoning", "")
        tension   = result["data"].get("expected_tension", "")
        print(f"  ✅ Domain detected: {domain} ({confidence}% confidence)")
        print(f"  💡 Reasoning: {reasoning}")
        print(f"  ⚡ Expected tension: {tension}")
    else:
        domain = "ENTERPRISE"
        print(f"  ⚠️  Navigator failed ({result.get('error')}), defaulting to ENTERPRISE")

    return {"domain": domain, "navigator_result": result}


# ─────────────────────────────────────────────────────
# STEP 2 — PARALLEL AGENTS: all 5 fire simultaneously
# ─────────────────────────────────────────────────────

async def run_parallel_agents(query: str, agents: dict) -> dict:
    """
    THE CORE FUNCTION — fires all 5 domain agents simultaneously.
    This is what makes the AMD GPU sweat.
    """
    print(f"\n🔥 Dispatching {len(agents)} specialist agents in PARALLEL...\n")

    async with VLLMClient() as client:
        tasks       = []
        agent_keys  = []

        for key, persona in agents.items():
            user_msg = f"""You are analyzing this query as your specialist role.

QUERY: {query}

Provide your complete expert analysis as JSON."""

            tasks.append(client.chat(
                system_prompt=persona["system_prompt"],
                user_message=user_msg,
                agent_name=key,
            ))
            agent_keys.append(key)
            print(f"  ⚡ {persona['emoji']} {persona['name']} — DISPATCHED")

        wall_start = time.time()
        # asyncio.gather = true parallel — all 5 hit GPU simultaneously
        results    = await asyncio.gather(*tasks, return_exceptions=True)
        wall_time  = round(time.time() - wall_start, 2)

        print(f"\n✅ All agents returned — wall clock: {wall_time}s\n")

        agent_results = {}
        total_tokens  = 0

        for key, result in zip(agent_keys, results):
            if isinstance(result, Exception):
                agent_results[key] = {"agent": key, "success": False, "error": str(result)}
            else:
                agent_results[key] = result
                total_tokens += result.get("tokens", 0)
                status = "✅" if result["success"] else "❌"
                print(f"  {status} {key}: {result['latency_ms']}ms | {result.get('tokens', 0)} tokens")
                if result["success"]:
                    verdict = result["data"].get("verdict", "N/A")
                    conf    = result["data"].get("confidence", 0)
                    oneliner= result["data"].get("one_line_verdict", "")[:70]
                    print(f"     → {verdict} ({conf}%) — {oneliner}")

        return {
            "agent_results": agent_results,
            "wall_time":     wall_time,
            "total_tokens":  total_tokens,
        }


# ─────────────────────────────────────────────────────
# STEP 3 — ZEUS: synthesizes all 5 into final verdict
# ─────────────────────────────────────────────────────

async def run_zeus(query: str, agent_results: dict, zeus_prompt: str) -> dict:
    """
    ZEUS reads all 5 agent reports and delivers the final verdict.
    Runs AFTER all parallel agents complete.
    """
    print("\n⚡ ZEUS awakening — synthesizing all agent reports...")

    reports = {
        key: result["data"]
        for key, result in agent_results.items()
        if result.get("success") and result.get("data")
    }

    synthesis_input = f"""QUERY: {query}

AGENT REPORTS:
{json.dumps(reports, indent=2)}

Synthesize into the final verdict."""

    async with VLLMClient() as client:
        result = await client.chat(
            system_prompt=zeus_prompt,
            user_message=synthesis_input,
            agent_name="ZEUS",
            temperature=0.1,
            max_tokens=1500,
        )

    if result["success"]:
        print(f"  ✅ ZEUS verdict delivered in {result['latency_ms']}ms")
        zd = result["data"]
        print(f"\n  ⚡ FINAL VERDICT : {zd.get('final_verdict', 'N/A')}")
        print(f"     CONFIDENCE    : {zd.get('overall_confidence', 0)}%")
        print(f"     CONSENSUS     : {zd.get('consensus_level', 'N/A')}")
    else:
        print(f"  ❌ ZEUS failed: {result.get('error')}")

    return result


# ─────────────────────────────────────────────────────
# MASTER RUNNER — one call to run everything
# ─────────────────────────────────────────────────────

async def pantheon_run(query: str, domain_registry: dict,
                       navigator_prompt: str, zeus_prompt: str) -> dict:
    """
    Full PANTHEON pipeline:
    NAVIGATOR → detect domain
    PARALLEL AGENTS → 5 specialists fire simultaneously
    ZEUS → synthesize final verdict
    """
    total_start = time.time()

    print("=" * 60)
    print("       ⚡ P A N T H E O N  A C T I V A T E D")
    print("=" * 60)
    print(f"\n📝 Query: {query[:100]}{'...' if len(query)>100 else ''}\n")

    # Step 1 — Navigator
    nav = await run_navigator(query, navigator_prompt)
    domain     = nav["domain"]
    domain_cfg = domain_registry.get(domain, domain_registry["ENTERPRISE"])
    agents     = domain_cfg["agents"]

    print(f"\n🎯 Domain: {domain_cfg['emoji']} {domain_cfg['label']}")
    print(f"   Assembling: {', '.join(agents.keys())}")

    # Step 2 — Parallel agents
    parallel = await run_parallel_agents(query, agents)

    # Step 3 — Zeus
    zeus = await run_zeus(query, parallel["agent_results"], zeus_prompt)

    total_time = round(time.time() - total_start, 2)

    print(f"\n🏁 Total pipeline time: {total_time}s")
    print("=" * 60)

    return {
        "query":         query,
        "domain":        domain,
        "domain_config": domain_cfg,
        "agents_used":   list(agents.keys()),
        "agent_results": parallel["agent_results"],
        "zeus_result":   zeus,
        "wall_time":     parallel["wall_time"],
        "total_time":    total_time,
        "total_tokens":  parallel["total_tokens"],
    }
