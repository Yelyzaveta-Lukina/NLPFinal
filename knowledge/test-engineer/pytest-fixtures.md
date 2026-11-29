# pytest fixtures

Source: https://docs.pytest.org/en/stable/how-to/fixtures.html

```python
import pytest

@pytest.fixture
def fruit_bowl():
    return [Fruit("apple"), Fruit("banana")]

def test_fruit_salad(fruit_bowl):
    fruit_salad = FruitSalad(*fruit_bowl)
    assert all(fruit.cubed for fruit in fruit_salad.fruit)
```

- Request a fixture by naming it as a parameter.
- Scopes: `function` (default), `class`, `module`, `package`, `session`.
  Expensive setup → broader scope: `@pytest.fixture(scope="session")`.
- Put shared fixtures in `conftest.py`.
- Yield fixtures: code after `yield` is teardown.

```python
@pytest.fixture
def sending_user(mail_admin):
    user = mail_admin.create_user()
    yield user
    mail_admin.delete_user(user)
```

Project: `spacy.load("en_core_web_sm")` takes seconds → a **session-scoped**
`nlp` fixture in `tests/conftest.py`; small fixture postings in `tests/fixtures/`.
