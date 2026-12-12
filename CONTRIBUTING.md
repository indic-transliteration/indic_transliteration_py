# Contributing

Thank you for your interest in contributing to **indic-transliteration**!

Contributions can include bug fixes, tests, documentation improvements, and support for additional transliteration use cases.

## Before making a change

- For a substantial change or a new feature, open an issue first so the approach can be discussed.
- Keep each pull request focused on one change.
- Include or update tests when changing behaviour.

## Development workflow

1. Fork this repository on GitHub.
2. Clone your fork and enter the project directory:

   ```bash
   git clone https://github.com/<your-github-username>/indic_transliteration_py.git
   cd indic_transliteration_py
   ```

3. Create a branch for your change:

   ```bash
   git checkout -b describe-your-change
   ```

4. Make your change and add or update tests where appropriate.
5. Run the test suite from the repository root:

   ```bash
   pytest
   ```

6. Commit your change and push the branch to your fork:

   ```bash
   git add .
   git commit -m "Describe your change"
   git push -u origin describe-your-change
   ```

7. Open a pull request from your branch to the upstream `master` branch. In the pull request description, explain the problem addressed and summarise the change.

## Building the documentation

The project documentation can be built locally with Sphinx:

```bash
cd docs
make html
```

The generated HTML documentation is placed in the Sphinx build output directory.

## Questions and discussion

For questions or to discuss a proposed change, use the project's [GitHub repository](https://github.com/indic-transliteration/indic_transliteration_py).
