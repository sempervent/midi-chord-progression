# Theory Engine

## Overview

The suggestion engine provides deterministic chord suggestions based on music theory principles. Given the same inputs and seed, it will always produce the same suggestions.

## Algorithm

### Circle of Fifths Scoring

Chords are scored based on their relationship in the circle of fifths:

- **Distance 0**: Same root (score: 1.0)
- **Distance 1**: Perfect fifth relationship (score: 0.5)
- **Distance 2**: Second-degree relationship (score: 0.33)
- And so on...

This favors chords that are harmonically close to the current chord.

### Functional Harmony Scoring

Chords are scored based on their function in the key:

- **Tonic (I)**: Score 1.0
- **Subdominant (IV)**: Score 0.8
- **Dominant (V)**: Score 0.9
- **Other**: Score 0.5

### Combined Score

```
total_score = (circle_of_fifths_score * 0.6) + (functional_score * 0.4) + (random_factor * 0.2)
```

The random factor is deterministic based on the seed, allowing for variety while maintaining reproducibility.

## Determinism

The engine uses Python's `random` module with a fixed seed:

```python
if seed is not None:
    random.seed(seed)
else:
    random.seed(42)  # Default seed
```

This ensures:
- Same state + same seed = identical suggestions
- Same state + different seed = different ordering/variety
- Different state + same seed = different suggestions (as expected)

## Testing

See `backend/tests/test_suggestions.py` for tests verifying:
- Determinism with same seed
- Different results with different seeds
- Theory correctness (circle of fifths relationships)

