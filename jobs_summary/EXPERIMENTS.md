# Harbor RL Experiment Results

## Experiment setup

- Agent: terminus-2
- Model: gemini/gemini-3.5-flash-lite
- Trials: 6 total
- Baseline: 3 trials, default reasoning effort
- Ablation: 3 trials, high reasoning effort
- Maximum output tokens: 2048

## Results

| Group | Trial count | Mean reward |
|---|---:|---:|
| Baseline | 3 | 0.8500 |
| High reasoning effort | 3 | 0.8500 |

Overall mean reward: 0.8500

Population standard deviation: 0.0000

## Per-trial rewards

### Baseline

- `reconcile-bug__EpbaXVz`: 0.8500
- `reconcile-bug__GXaMxEU`: 0.8500
- `reconcile-bug__Lzpww9V`: 0.8500

### High Effort

- `reconcile-bug__RNjxpUA`: 0.8500
- `reconcile-bug__eiRiWVh`: 0.8500
- `reconcile-bug__meT3rRn`: 0.8500

## Reward and advantage analysis

All six trials received the same reward. Using reward-centered advantages:

- Baseline advantages: 0.0000, 0.0000, 0.0000
- High-effort advantages: 0.0000, 0.0000, 0.0000
- Overall advantages: 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000

The population standard deviation is 0.0000. Since it is zero, normalized advantages cannot be calculated by dividing by the standard deviation.

## Failure analysis

Every model trial passed 7 of 8 tests and received 0.8500 reward. The consistently failing test was `test_invalid_records_are_ignored`, due to accepting a non-finite Decimal value such as `Infinity`.

Increasing reasoning effort to high did not improve the observed reward in these six trials.

## Ablation limitation

The intended custom prompt-template file was not actually passed to the terminus-2 agent because that agent configuration did not support the attempted prompt-template option. Therefore, this experiment compares default reasoning effort with high reasoning effort; it is not a prompt-template ablation.

The unused prompt-template file was present in the task directory during the high-effort runs, so the task checksums differed. The benchmark source and tests were otherwise unchanged.

## Interpretation

These results show consistent performance on this small six-trial sample. They do not establish that higher reasoning effort never helps, nor do they demonstrate a policy update or successful RL training.
