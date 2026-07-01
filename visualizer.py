"""
PANTHEON v2 — Dashboard Visualizer
Works for ALL domains dynamically
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import numpy as np
import warnings
warnings.filterwarnings("ignore")

# ── Theme ──────────────────────────────────────
BG       = "#0A0A0F"
CARD     = "#12121A"
PANEL    = "#1A1A26"
GRID     = "#2A2A3A"
TEXT     = "#F0F0FF"
DIM      = "#8888AA"
AMD_RED  = "#ED1C24"
AMD_ORG  = "#FF6B35"
GOLD     = "#FFD700"

VERDICT_COLORS = {
    # Enterprise / General
    "APPROVE":            "#00D4AA",
    "CONDITIONAL":        "#F59E0B",
    "CONDITIONAL_APPROVE":"#F59E0B",
    "REJECT":             "#EF4444",
    # Healthcare
    "IMMEDIATE_ACTION":   "#EF4444",
    "MONITOR":            "#F59E0B",
    "ROUTINE_CARE":       "#00D4AA",
    # Legal
    "PROCEED":            "#00D4AA",
    "SETTLE":             "#F59E0B",
    "DROP":               "#EF4444",
    # Finance
    "BUY":                "#00D4AA",
    "HOLD":               "#F59E0B",
    "SELL":               "#EF4444",
    # Technology
    "BUILD":              "#00D4AA",
    "BUY_TECH":           "#3B82F6",
    "BUY":                "#3B82F6",
    "HYBRID":             "#F59E0B",
    # Career
    "GO_FOR_IT":          "#00D4AA",
    "WAIT":               "#F59E0B",
    "AVOID":              "#EF4444",
    # Startup
    "INVEST":             "#00D4AA",
    "PASS":               "#EF4444",
}

plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": CARD,
    "axes.edgecolor": GRID, "axes.labelcolor": TEXT,
    "xtick.color": DIM, "ytick.color": DIM,
    "grid.color": GRID, "grid.alpha": 0.4,
    "text.color": TEXT, "font.family": "monospace",
})


def _verdict_color(verdict: str) -> str:
    return VERDICT_COLORS.get(verdict, "#888888")


def plot_verdict_heatmap(agent_results: dict, zeus_result: dict,
                          domain_config: dict, ax=None):
    if ax is None:
        _, ax = plt.subplots(figsize=(14, 2.5))
    ax.set_facecolor(CARD)

    agents = list(agent_results.keys())
    for i, agent in enumerate(agents):
        result  = agent_results[agent]
        data    = result.get("data", {})
        verdict = data.get("verdict", "REJECT")
        conf    = data.get("confidence", 0)
        color   = _verdict_color(verdict)
        emoji   = domain_config["agents"][agent].get("emoji", "●")

        rect = mpatches.FancyBboxPatch(
            (i * 1.15, 0.05), 1.0, 0.9,
            boxstyle="round,pad=0.04",
            facecolor=color, alpha=0.88,
            edgecolor=TEXT, linewidth=1.2
        )
        ax.add_patch(rect)
        ax.text(i*1.15+0.5, 0.70, f"{emoji} {agent}", ha="center",
                fontsize=9, fontweight="bold", color=BG)
        ax.text(i*1.15+0.5, 0.42, verdict.replace("_"," "),
                ha="center", fontsize=7.5, color=BG)
        ax.text(i*1.15+0.5, 0.18, f"{conf}%",
                ha="center", fontsize=9, fontweight="bold", color=BG)

    # ZEUS box
    if zeus_result and zeus_result.get("success"):
        zd      = zeus_result.get("data", {})
        fverdict= zd.get("final_verdict", "N/A")
        zconf   = zd.get("overall_confidence", 0)
        zcolor  = _verdict_color(fverdict)
        x_zeus  = len(agents) * 1.15 + 0.3

        rect = mpatches.FancyBboxPatch(
            (x_zeus, 0.0), 1.2, 1.0,
            boxstyle="round,pad=0.04",
            facecolor=zcolor, alpha=0.95,
            edgecolor=GOLD, linewidth=2.5
        )
        ax.add_patch(rect)
        ax.text(x_zeus+0.6, 0.72, "⚡ ZEUS", ha="center",
                fontsize=11, fontweight="bold", color=BG)
        ax.text(x_zeus+0.6, 0.44, fverdict.replace("_"," "),
                ha="center", fontsize=8, color=BG)
        ax.text(x_zeus+0.6, 0.18, f"{zconf}%",
                ha="center", fontsize=10, fontweight="bold", color=BG)

    ax.set_xlim(-0.1, len(agents)*1.15 + 1.6)
    ax.set_ylim(-0.1, 1.2)
    ax.axis("off")
    ax.set_title(f"Agent Verdicts — {domain_config['emoji']} {domain_config['label']}",
                 color=TEXT, fontsize=13, pad=10)


def plot_confidence_radar(agent_results: dict, domain_config: dict, ax=None):
    agents = [k for k,v in agent_results.items() if v.get("success")]
    if not agents: return
    confs  = [agent_results[a]["data"].get("confidence",50) for a in agents]
    N      = len(agents)
    angles = np.linspace(0, 2*np.pi, N, endpoint=False).tolist()
    vals   = confs + [confs[0]]
    angs   = angles + angles[:1]

    if ax is None:
        _, ax = plt.subplots(subplot_kw=dict(polar=True))
    ax.set_facecolor(CARD)
    ax.plot(angs, vals, "o-", lw=2, color=AMD_ORG)
    ax.fill(angs, vals, alpha=0.25, color=AMD_ORG)
    ax.set_xticks(angles)
    ax.set_xticklabels(agents, size=9, color=TEXT)
    ax.set_ylim(0,100)
    ax.set_yticks([25,50,75,100])
    ax.set_yticklabels(["25","50","75","100"], size=7, color=DIM)
    ax.grid(color=GRID, alpha=0.5)
    ax.set_title("Confidence Radar", color=TEXT, size=12, pad=18)
    for sp in ax.spines.values(): sp.set_edgecolor(GRID)


def plot_latency(agent_results: dict, domain_config: dict, ax=None):
    if ax is None:
        _, ax = plt.subplots()
    agents    = list(agent_results.keys())
    latencies = [agent_results[a].get("latency_ms",0)/1000 for a in agents]
    colors    = [domain_config["agents"][a].get("color","#888") for a in agents]

    bars = ax.barh(agents, latencies, color=colors, alpha=0.85, edgecolor=BG)
    for bar, val in zip(bars, latencies):
        ax.text(val+0.05, bar.get_y()+bar.get_height()/2,
                f"{val:.2f}s", va="center", color=TEXT, fontsize=9)

    wall = max(latencies) if latencies else 0
    ax.axvline(wall, color=AMD_RED, ls="--", lw=1.5, alpha=0.7)
    ax.text(wall+0.05, len(agents)-0.8, f"Wall: {wall:.2f}s",
            color=AMD_RED, fontsize=9)
    ax.set_xlabel("Seconds", color=DIM, fontsize=9)
    ax.set_title("Agent Latency (Parallel)", color=TEXT, fontsize=13)
    ax.grid(True, axis="x", alpha=0.3)
    for sp in ax.spines.values(): sp.set_edgecolor(GRID)


def plot_gpu_timeline(gpu_history: dict, ax=None):
    if ax is None:
        _, ax = plt.subplots()

    ts   = gpu_history.get("ts", [])
    util = gpu_history.get("gpu_util", [])

    if not ts:
        ax.text(0.5, 0.5, "rocm-smi not available\n(check AMD environment)",
                ha="center", va="center", color=DIM, transform=ax.transAxes)
        ax.set_title("AMD GPU Utilization", color=TEXT, fontsize=13)
        for sp in ax.spines.values(): sp.set_edgecolor(GRID)
        return

    x = range(len(util))
    ax.fill_between(x, util, alpha=0.3, color=AMD_RED)
    ax.plot(x, util, color=AMD_RED, lw=2.5, label="GPU %")

    mu   = [u/t*100 if t>0 else 0 for u,t in
            zip(gpu_history.get("mem_used",[]),gpu_history.get("mem_total",[]))]
    if mu:
        ax.plot(range(len(mu)), mu, color=AMD_ORG, lw=2,
                ls="--", label="VRAM %")

    if util:
        pk = util.index(max(util))
        ax.annotate(f"Peak {max(util):.0f}%",
                    xy=(pk,max(util)), xytext=(pk+2,max(util)+5),
                    color=AMD_RED, fontsize=8,
                    arrowprops=dict(arrowstyle="->",color=AMD_RED))

    step = max(1, len(ts)//8)
    ax.set_xticks(list(x)[::step])
    ax.set_xticklabels(ts[::step], rotation=30, fontsize=7)
    ax.set_ylim(0,110)
    ax.set_ylabel("Utilization %", color=DIM, fontsize=9)
    ax.legend(loc="upper left", facecolor=PANEL, edgecolor=GRID,
              labelcolor=TEXT, fontsize=9)
    ax.set_title("AMD GPU Utilization Timeline", color=TEXT, fontsize=13)
    ax.grid(True, alpha=0.3)
    for sp in ax.spines.values(): sp.set_edgecolor(GRID)


def plot_dissent_map(zeus_data: dict, ax=None):
    if ax is None:
        _, ax = plt.subplots()

    alignment = zeus_data.get("agent_alignment", {})
    if not alignment:
        ax.text(0.5, 0.5, "No alignment data", ha="center",
                va="center", color=DIM, transform=ax.transAxes)
        return

    status_map    = {"ALIGNED":1.0,"NEUTRAL":0.5,"DISSENTING":0.0}
    status_colors = {"ALIGNED":"#00D4AA","NEUTRAL":"#F59E0B","DISSENTING":"#EF4444"}

    agents = list(alignment.keys())
    vals   = [status_map.get(alignment[a],0.5) for a in agents]
    colors = [status_colors.get(alignment[a],"#888") for a in agents]

    bars = ax.bar(agents, vals, color=colors, alpha=0.85,
                  width=0.5, edgecolor=BG, linewidth=1.5)
    for bar, a in zip(bars, agents):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.04,
                alignment[a], ha="center", fontsize=7, color=DIM)

    ax.set_ylim(0,1.4)
    ax.set_yticks([0,0.5,1.0])
    ax.set_yticklabels(["DISSENTING","NEUTRAL","ALIGNED"], color=DIM, fontsize=8)
    ax.set_title("ZEUS Dissent Map", color=TEXT, fontsize=13)
    ax.grid(True, axis="y", alpha=0.3)
    for sp in ax.spines.values(): sp.set_edgecolor(GRID)


def render_dashboard(run_result: dict, gpu_history: dict):
    """
    MASTER DASHBOARD — renders everything for judges.
    Dynamically adapts to whatever domain was detected.
    """
    query        = run_result["query"]
    domain_cfg   = run_result["domain_config"]
    domain       = run_result["domain"]
    agent_results= run_result["agent_results"]
    zeus_result  = run_result["zeus_result"]
    wall_time    = run_result["wall_time"]
    total_tokens = run_result["total_tokens"]
    agents_used  = run_result["agents_used"]

    zeus_data = zeus_result.get("data", {}) if zeus_result and zeus_result.get("success") else {}

    fig = plt.figure(figsize=(20, 24), facecolor=BG)

    # Header
    fig.text(0.5, 0.978,
             "⚡ PANTHEON v2 — Universal Parallel Decision Intelligence",
             ha="center", fontsize=20, fontweight="bold", color=TEXT)
    fig.text(0.5, 0.963,
             f"AMD ROCm + vLLM  |  Domain: {domain_cfg['emoji']} {domain_cfg['label']}  |"
             f"  {wall_time}s wall  |  {total_tokens} tokens  |  {len(agents_used)} agents parallel",
             ha="center", fontsize=11, color=AMD_ORG)
    qshort = query[:130] + ("..." if len(query)>130 else "")
    fig.text(0.5, 0.950, f'"{qshort}"',
             ha="center", fontsize=9, color=DIM, style="italic")

    gs = gridspec.GridSpec(4, 3, figure=fig,
                           top=0.940, bottom=0.04,
                           hspace=0.48, wspace=0.35,
                           left=0.06, right=0.97)

    # Row 0 — Verdict heatmap (full width)
    ax0 = fig.add_subplot(gs[0, :])
    plot_verdict_heatmap(agent_results, zeus_result, domain_cfg, ax=ax0)

    # Row 1 — Radar + Latency
    ax1 = fig.add_subplot(gs[1, 0], polar=True)
    plot_confidence_radar(agent_results, domain_cfg, ax=ax1)

    ax2 = fig.add_subplot(gs[1, 1:])
    plot_latency(agent_results, domain_cfg, ax=ax2)

    # Row 2 — GPU timeline (full width)
    ax3 = fig.add_subplot(gs[2, :])
    plot_gpu_timeline(gpu_history, ax=ax3)

    # Row 3 — Dissent map + ZEUS summary
    ax4 = fig.add_subplot(gs[3, :2])
    plot_dissent_map(zeus_data, ax=ax4)

    ax5 = fig.add_subplot(gs[3, 2])
    ax5.set_facecolor(PANEL)
    ax5.axis("off")
    for sp in ax5.spines.values(): sp.set_edgecolor(GRID)

    if zeus_data:
        fv   = zeus_data.get("final_verdict","N/A")
        conf = zeus_data.get("overall_confidence",0)
        cons = zeus_data.get("consensus_level","N/A")
        summ = zeus_data.get("executive_summary","")[:280]
        vc   = _verdict_color(fv)

        ax5.text(0.5, 0.94, "⚡ ZEUS — FINAL VERDICT",
                 ha="center", fontsize=11, fontweight="bold",
                 color=GOLD, transform=ax5.transAxes)
        ax5.text(0.5, 0.80, fv.replace("_"," "),
                 ha="center", fontsize=17, fontweight="bold",
                 color=vc, transform=ax5.transAxes)
        ax5.text(0.5, 0.68, f"Confidence: {conf}%   |   {cons.replace('_',' ')}",
                 ha="center", fontsize=8, color=DIM, transform=ax5.transAxes)
        ax5.text(0.5, 0.52, summ,
                 ha="center", fontsize=7.5, color=TEXT,
                 transform=ax5.transAxes, wrap=True, multialignment="center")

    plt.savefig("/tmp/pantheon_dashboard.png", dpi=130,
                bbox_inches="tight", facecolor=BG)
    plt.show()
    print("\n📊 Dashboard saved → /tmp/pantheon_dashboard.png")
