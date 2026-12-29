# enum

```python
from enum import Enum, auto

class Color(Enum):
    RED = auto()
    GREEN = auto()

Color.RED.name, Color.RED.value   # 'RED', 1
```
