import numpy as np

def simulate_single(strategy, initial_balance, base_bet, max_bet, num_rounds,
                    banker_win_prob=0.5068, ema_alpha=0.05, seed=None):
    """Run a single simulation for a given strategy.

    strategy: one of "마틴게일", "평배팅", "복리 마틴", "AI"
    Returns a dict with final statistics and the balance history.
    """
    rng = np.random.default_rng(seed)
    balance = int(initial_balance)
    local_base_bet = int(base_bet)
    bet = int(local_base_bet)
    balances = []
    loss_streak = 0
    max_loss_streak = 0
    p_est = 0.5

    for _ in range(int(num_rounds)):
        if balance <= 0:
            break

        outcome = 1 if rng.random() < banker_win_prob else 0

        # Determine bet sizing per strategy (use local copies only)
        if strategy == "AI":
            f = max(0.0, (p_est * 2 - 1))
            proposed = local_base_bet * (1 + f * 0.5)
            bet = int(np.clip(proposed, max(1, local_base_bet * 0.2), max_bet))
        elif strategy == "평배팅":
            bet = int(local_base_bet)
        # For 마틴게일 / 복리 마틴 we keep current bet (it will be doubled on loss below)

        # Sanity: bet must be at least 1 and cannot exceed current balance
        bet = max(1, int(bet))
        if bet > balance:
            bet = balance

        # Resolve outcome
        if outcome == 1:
            balance += bet
            loss_streak = 0
            if strategy == "마틴게일":
                bet = int(local_base_bet)
            if strategy == "복리 마틴":
                # compound the base bet slightly on wins (as in original intent)
                local_base_bet = min(int(local_base_bet * 1.01), int(max_bet))
        else:
            balance -= bet
            loss_streak += 1
            max_loss_streak = max(max_loss_streak, loss_streak)
            if strategy in ["마틴게일", "복리 마틴"]:
                bet = min(int(bet * 2), int(max_bet))

        if strategy == "AI":
            p_est = ema_alpha * outcome + (1 - ema_alpha) * p_est

        balances.append(balance)

    profit_rate = ((balance - initial_balance) / initial_balance) * 100
    return {
        "전략": strategy,
        "최종 자본": int(balance),
        "최종 수익률(%)": float(profit_rate),
        "최대 연속패배": int(max_loss_streak),
        "자본변화": balances,
    }

def run_simulations(strategies, num_simulations, initial_balance, base_bet, max_bet, num_rounds,
                    banker_win_prob=0.5068, ema_alpha=0.05, seed=None):
    """Run multiple simulations and return a pandas.DataFrame of results."""
    import pandas as pd

    results = []
    base_seed = None if seed is None else int(seed)
    for s in strategies:
        for i in range(int(num_simulations)):
            sim_seed = None if base_seed is None else base_seed + i
            r = simulate_single(s, initial_balance, base_bet, max_bet, num_rounds,
                                banker_win_prob=banker_win_prob, ema_alpha=ema_alpha, seed=sim_seed)
            results.append(r)

    return pd.DataFrame(results)