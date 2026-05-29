# Pi Digit Lab

An extensible Streamlit app and Python package for loading pi digits, chaining preprocessing steps, running methods, and rendering compatible visualizations.

## Run locally

```bash
pip install -e .
streamlit run main.py
```

or after installation:

```bash
pi-digit-lab
```

## Use as a library

```python
from pi_digit_lab import PiDigitExplorer

explorer = PiDigitExplorer()
data = explorer.data.load_path("data/10000.txt") 
clean = explorer.preprocessing.apply(data, ["digits_only", "drop_leading_integer"])
result = explorer.methods.run("digit_frequency", clean)
print(result.metrics)
```

## Extend without modifying this package

Create subclasses of the appropriate base class and import the module, or expose them through entry points in another package:

```toml
[project.entry-points."pi_digit_lab.methods"]
my_methods = "my_package.pi_methods"
```

Available extension groups:

- `pi_digit_lab.data_loaders`
- `pi_digit_lab.preprocessors`
- `pi_digit_lab.methods`
- `pi_digit_lab.visualizers`

References:
- https://pi2e.ch/blog/2017/03/10/pi-digits-download/
- https://github.com/jaoga/pi_digit_lab
