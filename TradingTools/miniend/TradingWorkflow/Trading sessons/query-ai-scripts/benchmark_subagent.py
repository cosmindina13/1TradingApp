#!/usr/bin/env python3
"""Benchmark local subagent models on the actual session-orientation task."""
import json, time, urllib.request, sys, os

MODELS = {
    "qwen3.5-9b": {
        "url": "http://127.0.0.1:8081/v1/chat/completions",
        "port": 8081,
    },
    "gemma-4-12b-qat": {
        "url": "http://127.0.0.1:8082/v1/chat/completions",
        "port": 8082,
    },
}

# The actual orientation task — what the subagent needs to do
ORIENTATION_PROMPT = """You are a session-orientation subagent. Your job is to read the following files and return a compact summary so the main model can resume work with zero exploration.

Read these files and summarize:
1. E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/PLAN.md
2. E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/STATUS.md
3. E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/TOOL-ISSUES.md

Then query the DuckDB database at E:/1TradingApp/TradingTools/data/replaydata.duckdb for today's trading session data.

Return a structured summary with:
- Current task / goal
- What's been done so far
- What's pending
- Any known bugs or issues
- Key file locations
- Any critical rules or constraints

Be concise — the main model only needs the essentials to resume work."""

def benchmark_model(name, config):
    print(f"\n{'='*60}")
    print(f"  BENCHMARK: {name}")
    print(f"{'='*60}")
    
    payload = json.dumps({
        "model": name,
        "messages": [{"role": "user", "content": ORIENTATION_PROMPT}],
        "max_tokens": 512,
        "temperature": 0.3,
    }).encode()
    
    req = urllib.request.Request(
        config["url"], 
        data=payload, 
        headers={"Content-Type": "application/json"}
    )
    
    print("Sending request...")
    start = time.time()
    try:
        resp = urllib.request.urlopen(req, timeout=120)
        elapsed = time.time() - start
        data = json.loads(resp.read())
        
        content = data["choices"][0]["message"]["content"]
        usage = data["usage"]
        
        print(f"\n--- Response ({elapsed:.2f}s total) ---")
        print(content[:500] if content else "(EMPTY RESPONSE)")
        if content and len(content) > 500:
            print(f"... ({len(content)} chars total)")
        
        print(f"\n--- Metrics ---")
        print(f"  Prompt tokens:     {usage['prompt_tokens']}")
        print(f"  Completion tokens: {usage['completion_tokens']}")
        print(f"  Total tokens:      {usage['total_tokens']}")
        print(f"  Wall time:         {elapsed:.2f}s")
        print(f"  Generate tok/s:    {usage['completion_tokens']/elapsed:.1f}")
        print(f"  TTFT est:          {elapsed * 0.3:.1f}s (rough)")
        
        # Check for empty response bug
        if not content or len(content.strip()) < 10:
            print(f"\n  ⚠️  EMPTY/SHORT RESPONSE — chat template issue")
            return {"error": "empty_response", "tok_s": 0}
        
        return {
            "tok_s": usage["completion_tokens"] / elapsed,
            "total_time": elapsed,
            "tokens": usage["completion_tokens"],
            "chars": len(content),
        }
    except Exception as e:
        print(f"  ❌ ERROR: {e}")
        return {"error": str(e)}

def check_idle():
    """Check VRAM while both servers idle."""
    import subprocess
    result = subprocess.run(
        ["nvidia-smi", "--query-gpu=memory.used,memory.total,utilization.gpu", 
         "--format=csv,noheader,nounits"],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        parts = result.stdout.strip().split(", ")
        used, total, util = int(parts[0]), int(parts[1]), int(parts[2])
        print(f"\n  GPU idle: {used}/{total} MB ({used*100//total}%), util={util}%")
        return used, total
    return None, None

if __name__ == "__main__":
    print("=" * 60)
    print("  SUBAGENT MODEL BENCHMARK")
    print("  Task: Session Orientation")
    print("  GPU: RTX 3080 10GB")
    print("=" * 60)
    
    check_idle()
    
    results = {}
    for name, config in MODELS.items():
        results[name] = benchmark_model(name, config)
    
    print(f"\n{'='*60}")
    print("  SUMMARY")
    print(f"{'='*60}")
    for name, r in results.items():
        if "error" in r:
            print(f"  {name}: ❌ {r['error']}")
        else:
            print(f"  {name}: {r['tok_s']:.1f} tok/s, {r['total_time']:.1f}s, {r['tokens']} tokens, {r['chars']} chars")
    
    # Winner
    valid = {k: v for k, v in results.items() if "error" not in v}
    if valid:
        winner = max(valid, key=lambda k: valid[k]["tok_s"])
        print(f"\n  🏆 Winner: {winner} ({valid[winner]['tok_s']:.1f} tok/s)")
    
    # Save results
    out_path = "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/benchmark_results.json"
    with open(out_path, "w") as f:
        json.dump({"results": results, "idle_vram": check_idle()}, f, indent=2)
    print(f"\n  Results saved to: {out_path}")